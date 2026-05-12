"""
Data models for AIWeibo system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any


@dataclass
class TrendingTopic:
    """Represents a single trending topic from Weibo."""
    
    rank: int
    title: str
    hot_value: int
    url: str
    category: str = ""
    sentiment: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "rank": self.rank,
            "title": self.title,
            "hot_value": self.hot_value,
            "url": self.url,
            "category": self.category,
            "sentiment": self.sentiment,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "metadata": self.metadata
        }


@dataclass
class AnalysisResult:
    """Represents the analysis result for trending topics."""
    
    date: str
    total_topics: int
    sentiment_distribution: Dict[str, float]
    key_themes: List[str]
    insights: List[str]
    topics: List[TrendingTopic]
    generated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "date": self.date,
            "total_topics": self.total_topics,
            "analysis": {
                "sentiment": self.sentiment_distribution,
                "key_themes": self.key_themes,
                "insights": self.insights
            },
            "topics": [topic.to_dict() for topic in self.topics],
            "generated_at": self.generated_at.isoformat()
        }


@dataclass
class AIModelConfig:
    """Configuration for AI model."""
    
    provider: str
    model: str
    api_key: str
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2000
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "provider": self.provider,
            "model": self.model,
            "api_key": self.api_key,
            "base_url": self.base_url,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
