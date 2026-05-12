"""
Report generation module for AIWeibo analysis results.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from ..models import AnalysisResult, TrendingTopic

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate analysis reports in various formats."""
    
    def __init__(self, output_dir: str = "./reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_json_report(
        self,
        analysis_result: AnalysisResult,
        filename: Optional[str] = None
    ) -> Path:
        """Generate JSON format report."""
        if filename is None:
            filename = f"weibo_analysis_{analysis_result.date}.json"
        
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analysis_result.to_dict(), f, ensure_ascii=False, indent=2)
        
        logger.info(f"JSON report generated: {output_path}")
        return output_path
    
    def generate_text_report(
        self,
        analysis_result: AnalysisResult,
        filename: Optional[str] = None
    ) -> Path:
        """Generate human-readable text report."""
        if filename is None:
            filename = f"weibo_analysis_{analysis_result.date}.txt"
        
        output_path = self.output_dir / filename
        
        lines = [
            "=" * 60,
            "微博热搜榜分析报告",
            "=" * 60,
            f"分析日期：{analysis_result.date}",
            f"生成时间：{analysis_result.generated_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"话题总数：{analysis_result.total_topics}",
            "",
            "-" * 60,
            "情感分布",
            "-" * 60,
        ]
        
        sentiment = analysis_result.sentiment_distribution
        lines.append(f"正面: {sentiment.get('positive', 0):.1f}%")
        lines.append(f"中性: {sentiment.get('neutral', 0):.1f}%")
        lines.append(f"负面: {sentiment.get('negative', 0):.1f}%")
        
        lines.extend([
            "",
            "-" * 60,
            "主要主题",
            "-" * 60,
        ])
        for idx, theme in enumerate(analysis_result.key_themes, 1):
            lines.append(f"{idx}. {theme}")
        
        lines.extend([
            "",
            "-" * 60,
            "关键洞察",
            "-" * 60,
        ])
        for idx, insight in enumerate(analysis_result.insights, 1):
            lines.append(f"{idx}. {insight}")
        
        lines.extend([
            "",
            "-" * 60,
            "热搜话题 TOP 10",
            "-" * 60,
        ])
        for topic in analysis_result.topics[:10]:
            lines.append(f"{topic.rank}. {topic.title} (热度：{topic.hot_value})")
        
        lines.extend([
            "",
            "=" * 60,
            "报告结束",
            "=" * 60,
        ])
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        logger.info(f"Text report generated: {output_path}")
        return output_path
    
    def generate_html_report(
        self,
        analysis_result: AnalysisResult,
        filename: Optional[str] = None
    ) -> Path:
        """Generate HTML format report."""
        if filename is None:
            filename = f"weibo_analysis_{analysis_result.date}.html"
        
        output_path = self.output_dir / filename
        
        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>微博热搜榜分析报告 - {analysis_result.date}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #e74c3c; }}
        h2 {{ color: #3498db; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        .summary {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .sentiment {{ display: flex; gap: 20px; margin: 20px 0; }}
        .sentiment-item {{ flex: 1; padding: 15px; border-radius: 8px; text-align: center; }}
        .positive {{ background: #d4edda; color: #155724; }}
        .neutral {{ background: #fff3cd; color: #856404; }}
        .negative {{ background: #f8d7da; color: #721c24; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f8f9fa; }}
        tr:hover {{ background: #f5f5f5; }}
        .insight {{ background: #e7f3ff; padding: 15px; margin: 10px 0; border-left: 4px solid #3498db; }}
    </style>
</head>
<body>
    <h1>📊 微博热搜榜分析报告</h1>
    
    <div class="summary">
        <p><strong>分析日期：</strong> {analysis_result.date}</p>
        <p><strong>生成时间：</strong> {analysis_result.generated_at.strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p><strong>话题总数：</strong> {analysis_result.total_topics}</p>
    </div>
    
    <h2>💭 情感分布</h2>
    <div class="sentiment">
        <div class="sentiment-item positive">
            <h3>正面</h3>
            <p style="font-size: 24px;">{analysis_result.sentiment_distribution.get('positive', 0):.1f}%</p>
        </div>
        <div class="sentiment-item neutral">
            <h3>中性</h3>
            <p style="font-size: 24px;">{analysis_result.sentiment_distribution.get('neutral', 0):.1f}%</p>
        </div>
        <div class="sentiment-item negative">
            <h3>负面</h3>
            <p style="font-size: 24px;">{analysis_result.sentiment_distribution.get('negative', 0):.1f}%</p>
        </div>
    </div>
    
    <h2>🏷️ 主要主题</h2>
    <ul>
        {''.join(f'<li>{theme}</li>' for theme in analysis_result.key_themes)}
    </ul>
    
    <h2>💡 关键洞察</h2>
    {''.join(f'<div class="insight">{insight}</div>' for insight in analysis_result.insights)}
    
    <h2>🔥 热搜话题 TOP 10</h2>
    <table>
        <tr>
            <th>排名</th>
            <th>话题</th>
            <th>热度值</th>
        </tr>
        {''.join(f"<tr><td>{t.rank}</td><td>{t.title}</td><td>{t.hot_value:,}</td></tr>" for t in analysis_result.topics[:10])}
    </table>
    
    <footer style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666;">
        <p>Generated by AIWeibo - AI Analysis of Sina Weibo Trending Topics</p>
    </footer>
</body>
</html>"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {output_path}")
        return output_path
    
    def generate_all_formats(self, analysis_result: AnalysisResult) -> Dict[str, Path]:
        """Generate reports in all available formats."""
        return {
            "json": self.generate_json_report(analysis_result),
            "text": self.generate_text_report(analysis_result),
            "html": self.generate_html_report(analysis_result)
        }


def create_analysis_result(
    topics: list[TrendingTopic],
    analysis_data: Dict[str, Any],
    date: Optional[str] = None
) -> AnalysisResult:
    """
    Create an AnalysisResult object from topics and analysis data.
    
    Args:
        topics: List of trending topics
        analysis_data: Dictionary containing analysis results
        date: Date string (defaults to today)
        
    Returns:
        AnalysisResult object
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    return AnalysisResult(
        date=date,
        total_topics=len(topics),
        sentiment_distribution=analysis_data.get("sentiment_distribution", {}),
        key_themes=analysis_data.get("key_themes", []),
        insights=analysis_data.get("insights", []),
        topics=topics
    )
