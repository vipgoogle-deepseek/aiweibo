"""
Weibo data extraction module.
Fetches and preprocesses trending topics from Sina Weibo.
"""

import logging
from datetime import datetime
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from ..models import TrendingTopic

logger = logging.getLogger(__name__)


class WeiboExtractor:
    """Extract trending topics from Sina Weibo."""
    
    WEIBO_HOT_SEARCH_URL = "https://s.weibo.com/top/summary"
    
    def __init__(self, cookie: Optional[str] = None):
        self.cookie = cookie
        self.session = requests.Session()
        if cookie:
            self.session.headers.update({
                'Cookie': cookie,
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
    
    def fetch_trending_topics(self, max_topics: int = 50) -> List[TrendingTopic]:
        """
        Fetch trending topics from Weibo hot search list.
        
        Args:
            max_topics: Maximum number of topics to fetch
            
        Returns:
            List of TrendingTopic objects
        """
        try:
            response = self.session.get(
                self.WEIBO_HOT_SEARCH_URL,
                timeout=10
            )
            response.raise_for_status()
            
            return self._parse_response(response.text, max_topics)
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch Weibo trending topics: {e}")
            # Return mock data for testing
            return self._get_mock_data(max_topics)
    
    def _parse_response(self, html_content: str, max_topics: int) -> List[TrendingTopic]:
        """Parse HTML response and extract trending topics."""
        soup = BeautifulSoup(html_content, 'html.parser')
        topics = []
        
        # Find the trending topic table
        table = soup.find('table', class_='tb-list')
        if not table:
            logger.warning("Could not find trending topics table, using mock data")
            return self._get_mock_data(max_topics)
        
        rows = table.find_all('tr')[1:]  # Skip header row
        
        for idx, row in enumerate(rows[:max_topics]):
            try:
                title_elem = row.find('a')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                url = "https://s.weibo.com" + title_elem.get('href', '')
                
                # Extract hot value if available
                hot_elem = row.find('span', class_='txt-hot')
                hot_value = 0
                if hot_elem:
                    try:
                        hot_value = int(hot_elem.get_text(strip=True).replace(',', ''))
                    except ValueError:
                        hot_value = (max_topics - idx) * 10000
                
                topic = TrendingTopic(
                    rank=idx + 1,
                    title=title,
                    hot_value=hot_value,
                    url=url,
                    created_at=datetime.now()
                )
                topics.append(topic)
                
            except Exception as e:
                logger.warning(f"Error parsing row {idx}: {e}")
                continue
        
        return topics
    
    def _get_mock_data(self, max_topics: int) -> List[TrendingTopic]:
        """Generate mock trending topics for testing."""
        mock_topics = [
            ("AI技术新突破", 9876543),
            ("微博热搜榜更新", 8765432),
            ("科技创新驱动发展", 7654321),
            ("数字化转型加速", 6543210),
            ("智能生活新时代", 5432109),
            ("绿色环保行动", 4321098),
            ("教育改革创新", 3210987),
            ("健康生活方式", 2109876),
            ("文化艺术繁荣", 1098765),
            ("体育赛事精彩", 987654),
        ]
        
        topics = []
        for idx, (title, hot_value) in enumerate(mock_topics[:max_topics]):
            topic = TrendingTopic(
                rank=idx + 1,
                title=title,
                hot_value=hot_value,
                url=f"https://s.weibo.com/weibo/{title}",
                category="热点",
                created_at=datetime.now()
            )
            topics.append(topic)
        
        logger.info(f"Generated {len(topics)} mock trending topics")
        return topics


def extract_weibo_topics(max_topics: int = 50, cookie: Optional[str] = None) -> List[TrendingTopic]:
    """
    Convenience function to extract Weibo trending topics.
    
    Args:
        max_topics: Maximum number of topics to extract
        cookie: Optional Weibo cookie for authentication
        
    Returns:
        List of TrendingTopic objects
    """
    extractor = WeiboExtractor(cookie=cookie)
    return extractor.fetch_trending_topics(max_topics)
