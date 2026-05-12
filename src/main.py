"""
Main entry point for AIWeibo system.
Orchestrates data extraction, AI analysis, and report generation.
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import load_config
from src.extractor import extract_weibo_topics
from src.analyzer import ModelManager, analyze_topics
from src.models import AIModelConfig
from src.utils import ReportGenerator, create_analysis_result


def setup_logging(log_level: str = "INFO", log_file: str = None):
    """Configure logging."""
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    handlers = [logging.StreamHandler()]
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AIWeibo - AI Analysis of Sina Weibo Trending Topics"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/ai_config.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--max-topics",
        type=int,
        default=50,
        help="Maximum number of topics to analyze"
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["json", "text", "html", "all"],
        default="all",
        help="Output format for reports"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./reports",
        help="Directory for output reports"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        help="Logging level"
    )
    parser.add_argument(
        "--use-fallback",
        action="store_true",
        help="Use fallback AI provider"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("=" * 60)
        logger.info("AIWeibo - Starting analysis")
        logger.info("=" * 60)
        
        # Load configuration
        logger.info(f"Loading configuration from {args.config}")
        config = load_config(args.config)
        
        # Extract trending topics
        logger.info(f"Extracting top {args.max_topics} trending topics from Weibo")
        max_topics = min(args.max_topics, config.get('weibo.max_topics', 50))
        topics = extract_weibo_topics(max_topics=max_topics)
        logger.info(f"Extracted {len(topics)} topics")
        
        if not topics:
            logger.error("No topics extracted. Exiting.")
            return 1
        
        # Prepare AI model configurations
        primary_cfg = config['ai_models']['primary']
        primary_config = AIModelConfig(
            provider=primary_cfg['provider'],
            model=primary_cfg['model'],
            api_key=primary_cfg.get('api_key', '')
        )
        
        fallback_cfg = config.get('ai_models', {}).get('fallback')
        fallback_config = None
        if fallback_cfg:
            fallback_config = AIModelConfig(
                provider=fallback_cfg['provider'],
                model=fallback_cfg['model'],
                api_key=fallback_cfg.get('api_key', '')
            )
        
        # Analyze topics
        logger.info("Analyzing topics with AI")
        analysis_data = analyze_topics(
            topics=topics,
            primary_config=primary_config,
            fallback_config=fallback_config
        )
        
        # Create analysis result
        analysis_result = create_analysis_result(
            topics=topics,
            analysis_data=analysis_data,
            date=datetime.now().strftime("%Y-%m-%d")
        )
        
        # Generate reports
        logger.info(f"Generating reports in {args.format} format")
        generator = ReportGenerator(output_dir=args.output_dir)
        
        if args.format == "all":
            paths = generator.generate_all_formats(analysis_result)
            for fmt, path in paths.items():
                logger.info(f"Generated {fmt} report: {path}")
        elif args.format == "json":
            path = generator.generate_json_report(analysis_result)
            logger.info(f"Generated JSON report: {path}")
        elif args.format == "text":
            path = generator.generate_text_report(analysis_result)
            logger.info(f"Generated text report: {path}")
        elif args.format == "html":
            path = generator.generate_html_report(analysis_result)
            logger.info(f"Generated HTML report: {path}")
        
        # Print summary
        logger.info("=" * 60)
        logger.info("Analysis Summary")
        logger.info("=" * 60)
        logger.info(f"Total topics analyzed: {analysis_result.total_topics}")
        logger.info(f"Key themes: {', '.join(analysis_result.key_themes[:5])}")
        logger.info(f"Sentiment: Positive={analysis_result.sentiment_distribution.get('positive', 0):.1f}%, "
                   f"Neutral={analysis_result.sentiment_distribution.get('neutral', 0):.1f}%, "
                   f"Negative={analysis_result.sentiment_distribution.get('negative', 0):.1f}%")
        logger.info("=" * 60)
        logger.info("AIWeibo - Analysis completed successfully")
        logger.info("=" * 60)
        
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"Configuration error: {e}")
        return 1
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
