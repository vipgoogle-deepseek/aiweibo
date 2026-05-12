"""
Test suite for AIWeibo system.
"""

import pytest
from datetime import datetime

from src.models import TrendingTopic, AnalysisResult, AIModelConfig
from src.extractor import WeiboExtractor, extract_weibo_topics
from src.config import ConfigLoader, load_config
from src.utils import ReportGenerator, create_analysis_result


class TestTrendingTopic:
    """Tests for TrendingTopic model."""
    
    def test_create_topic(self):
        topic = TrendingTopic(
            rank=1,
            title="Test Topic",
            hot_value=1000000,
            url="https://example.com"
        )
        assert topic.rank == 1
        assert topic.title == "Test Topic"
        assert topic.hot_value == 1000000
    
    def test_topic_to_dict(self):
        topic = TrendingTopic(
            rank=1,
            title="Test Topic",
            hot_value=1000000,
            url="https://example.com"
        )
        data = topic.to_dict()
        assert data["rank"] == 1
        assert data["title"] == "Test Topic"
        assert "created_at" in data


class TestWeiboExtractor:
    """Tests for WeiboExtractor."""
    
    def test_extractor_initialization(self):
        extractor = WeiboExtractor()
        assert extractor is not None
    
    def test_extract_with_mock_data(self):
        extractor = WeiboExtractor()
        topics = extractor.fetch_trending_topics(max_topics=5)
        assert len(topics) > 0
        assert all(isinstance(t, TrendingTopic) for t in topics)
    
    def test_extract_custom_max_topics(self):
        extractor = WeiboExtractor()
        topics = extractor.fetch_trending_topics(max_topics=3)
        assert len(topics) <= 3


class TestConfigLoader:
    """Tests for ConfigLoader."""
    
    def test_load_config(self, tmp_path):
        config_file = tmp_path / "test_config.yaml"
        config_file.write_text("""
ai_models:
  primary:
    provider: "openai"
    model: "gpt-4"
    api_key: "test-key"
weibo:
  update_interval: 3600
  max_topics: 50
report:
  format: "json"
""")
        
        loader = ConfigLoader(str(config_file))
        config = loader.load()
        
        assert config["ai_models"]["primary"]["provider"] == "openai"
        assert config["weibo"]["update_interval"] == 3600
    
    def test_env_variable_expansion(self, tmp_path, monkeypatch):
        monkeypatch.setenv("TEST_API_KEY", "secret-key")
        
        config_file = tmp_path / "test_config.yaml"
        config_file.write_text("""
ai_models:
  primary:
    provider: "openai"
    model: "gpt-4"
    api_key: "${TEST_API_KEY}"
weibo:
  update_interval: 3600
report:
  format: "json"
""")
        
        loader = ConfigLoader(str(config_file))
        config = loader.load()
        
        assert config["ai_models"]["primary"]["api_key"] == "secret-key"


class TestReportGenerator:
    """Tests for ReportGenerator."""
    
    def test_generator_initialization(self, tmp_path):
        generator = ReportGenerator(output_dir=str(tmp_path))
        assert generator.output_dir.exists()
    
    def test_generate_json_report(self, tmp_path):
        generator = ReportGenerator(output_dir=str(tmp_path))
        
        topics = [
            TrendingTopic(rank=1, title="Test", hot_value=1000, url="http://test.com")
        ]
        result = AnalysisResult(
            date="2026-05-12",
            total_topics=1,
            sentiment_distribution={"positive": 50.0, "neutral": 30.0, "negative": 20.0},
            key_themes=["Test Theme"],
            insights=["Test Insight"],
            topics=topics
        )
        
        path = generator.generate_json_report(result)
        assert path.exists()
    
    def test_generate_text_report(self, tmp_path):
        generator = ReportGenerator(output_dir=str(tmp_path))
        
        topics = [
            TrendingTopic(rank=1, title="Test", hot_value=1000, url="http://test.com")
        ]
        result = AnalysisResult(
            date="2026-05-12",
            total_topics=1,
            sentiment_distribution={"positive": 50.0, "neutral": 30.0, "negative": 20.0},
            key_themes=["Test Theme"],
            insights=["Test Insight"],
            topics=topics
        )
        
        path = generator.generate_text_report(result)
        assert path.exists()


class TestAnalysisResult:
    """Tests for AnalysisResult creation."""
    
    def test_create_analysis_result(self):
        topics = [
            TrendingTopic(rank=1, title="Test", hot_value=1000, url="http://test.com")
        ]
        analysis_data = {
            "sentiment_distribution": {"positive": 50.0, "neutral": 30.0, "negative": 20.0},
            "key_themes": ["Theme 1"],
            "insights": ["Insight 1"]
        }
        
        result = create_analysis_result(topics, analysis_data, date="2026-05-12")
        
        assert result.date == "2026-05-12"
        assert result.total_topics == 1
        assert len(result.key_themes) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
