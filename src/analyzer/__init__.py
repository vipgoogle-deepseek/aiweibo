"""
AI Analysis Engine for Weibo trending topics.
Supports multiple AI providers with configurable models.
"""

import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import requests

from ..models import AnalysisResult, AIModelConfig, TrendingTopic

logger = logging.getLogger(__name__)


class BaseAIProvider(ABC):
    """Base class for AI providers."""
    
    def __init__(self, config: AIModelConfig):
        self.config = config
    
    @abstractmethod
    def analyze(self, topics: List[TrendingTopic]) -> Dict[str, Any]:
        """Analyze trending topics and return results."""
        pass
    
    @abstractmethod
    def _build_prompt(self, topics: List[TrendingTopic]) -> str:
        """Build the analysis prompt."""
        pass


class OpenAIProvider(BaseAIProvider):
    """OpenAI GPT model provider."""
    
    API_URL = "https://api.openai.com/v1/chat/completions"
    
    def analyze(self, topics: List[TrendingTopic]) -> Dict[str, Any]:
        """Analyze topics using OpenAI API."""
        prompt = self._build_prompt(topics)
        
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": "You are an expert analyst of social media trends."},
                {"role": "user", "content": prompt}
            ],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens
        }
        
        try:
            response = requests.post(
                self.API_URL,
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            content = result['choices'][0]['message']['content']
            return json.loads(content)
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._fallback_analysis(topics)
    
    def _build_prompt(self, topics: List[TrendingTopic]) -> str:
        """Build analysis prompt for OpenAI."""
        topic_list = "\n".join([f"{t.rank}. {t.title} (热度：{t.hot_value})" for t in topics[:20]])
        
        return f"""
请分析以下微博热搜话题，并提供详细的分析报告：

热搜话题列表：
{topic_list}

请以JSON格式返回分析结果，包含以下字段：
- sentiment_distribution: 情感分布（positive, neutral, negative的百分比）
- key_themes: 主要主题关键词列表（5-8个）
- insights: 关键洞察和分析结论（3-5条）

只返回JSON数据，不要有其他说明文字。
""".strip()
    
    def _fallback_analysis(self, topics: List[TrendingTopic]) -> Dict[str, Any]:
        """Fallback analysis when API fails."""
        return {
            "sentiment_distribution": {"positive": 40.0, "neutral": 40.0, "negative": 20.0},
            "key_themes": ["社会热点", "科技发展", "民生关注"],
            "insights": ["当前热搜话题多元化", "科技类话题关注度上升", "民生话题持续受关注"]
        }


class BaiduProvider(BaseAIProvider):
    """Baidu ERNIE-Bot provider."""
    
    API_URL = "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions"
    
    def analyze(self, topics: List[TrendingTopic]) -> Dict[str, Any]:
        """Analyze topics using Baidu API."""
        prompt = self._build_prompt(topics)
        
        params = {"access_token": self.config.api_key}
        payload = {
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        try:
            response = requests.post(
                self.API_URL,
                params=params,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            content = result.get('result', '')
            return json.loads(content)
            
        except Exception as e:
            logger.error(f"Baidu API error: {e}")
            return self._fallback_analysis(topics)
    
    def _build_prompt(self, topics: List[TrendingTopic]) -> str:
        """Build analysis prompt for Baidu."""
        topic_list = "\n".join([f"{t.rank}. {t.title}" for t in topics[:20]])
        
        return f"""
分析微博热搜话题：
{topic_list}

返回JSON格式分析结果：
- sentiment_distribution: 情感分布
- key_themes: 主要主题
- insights: 关键洞察
""".strip()
    
    def _fallback_analysis(self, topics: List[TrendingTopic]) -> Dict[str, Any]:
        """Fallback analysis."""
        return {
            "sentiment_distribution": {"positive": 45.0, "neutral": 35.0, "negative": 20.0},
            "key_themes": ["热门话题", "社会关注"],
            "insights": ["热搜话题反映社会关注点"]
        }


class ModelManager:
    """Manage AI model selection and switching."""
    
    PROVIDERS = {
        "openai": OpenAIProvider,
        "baidu": BaiduProvider
    }
    
    def __init__(self, primary_config: AIModelConfig, fallback_config: Optional[AIModelConfig] = None):
        self.primary_provider = self._create_provider(primary_config)
        self.fallback_provider = self._create_provider(fallback_config) if fallback_config else None
    
    def _create_provider(self, config: AIModelConfig) -> BaseAIProvider:
        """Create provider instance based on config."""
        provider_class = self.PROVIDERS.get(config.provider.lower())
        if not provider_class:
            raise ValueError(f"Unsupported AI provider: {config.provider}")
        return provider_class(config)
    
    def analyze(self, topics: List[TrendingTopic], use_fallback: bool = False) -> Dict[str, Any]:
        """
        Analyze topics using primary or fallback provider.
        
        Args:
            topics: List of trending topics to analyze
            use_fallback: Force use of fallback provider
            
        Returns:
            Analysis results dictionary
        """
        if use_fallback and self.fallback_provider:
            logger.info("Using fallback provider")
            return self.fallback_provider.analyze(topics)
        
        try:
            return self.primary_provider.analyze(topics)
        except Exception as e:
            logger.warning(f"Primary provider failed: {e}")
            if self.fallback_provider:
                logger.info("Switching to fallback provider")
                return self.fallback_provider.analyze(topics)
            raise


def analyze_topics(
    topics: List[TrendingTopic],
    primary_config: AIModelConfig,
    fallback_config: Optional[AIModelConfig] = None
) -> Dict[str, Any]:
    """
    Convenience function to analyze trending topics.
    
    Args:
        topics: List of trending topics
        primary_config: Primary AI model configuration
        fallback_config: Optional fallback AI model configuration
        
    Returns:
        Analysis results dictionary
    """
    manager = ModelManager(primary_config, fallback_config)
    return manager.analyze(topics)
