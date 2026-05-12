# AIWeibo - AI分析微博热搜榜

AI-powered analysis platform for Sina Weibo trending topics.

## 📋 Project Overview

AIWeibo is an intelligent system designed to:
- **Extract** trending topics from Sina Weibo's hot search list in real-time
- **Analyze** content using configurable AI models
- **Generate** comprehensive analysis reports

## 🎯 Key Features

- 🔄 **Real-time Data Extraction** - Automatically fetch Weibo trending topics
- 🤖 **Flexible AI Integration** - Support multiple AI models and APIs
- ⚙️ **Backend Configuration** - Easily configure AI models and API settings
- 📊 **Analysis Reports** - Generate detailed insights and analysis
- 🔌 **Modular Architecture** - Clean, extensible codebase

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AIWeibo System                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐      ┌──────────────┐                │
│  │ Data Extract │ ───▶ │ Data Storage │                │
│  │ (Weibo API)  │      │  (Database)  │                │
│  └──────────────┘      └──────────────┘                │
│         │                      │                        │
│         └──────────┬───────────┘                        │
│                    ▼                                    │
│         ┌──────────────────────┐                       │
│         │  AI Analysis Engine  │                       │
│         │ (Configurable Models)│                       │
│         └──────────────────────┘                       │
│                    │                                    │
│                    ▼                                    │
│         ┌──────────────────────┐                       │
│         │ Report Generation    │                       │
│         └──────────────────────┘                       │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## 📦 Project Structure

```
aiweibo/
├── src/
│   ├── extractor/          # Weibo data extraction module
│   ├── analyzer/           # AI analysis engine
│   ├── config/             # Configuration management
│   ├── models/             # Data models
│   └── utils/              # Utility functions
├── tests/                  # Test suite
├── docs/                   # Documentation
├── config/                 # Configuration files
│   └── ai_config.yaml      # AI models configuration
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip or conda
- API access to Weibo (or mock data for testing)
- AI service credentials (OpenAI, Baidu, or others)

### Installation

```bash
# Clone the repository
git clone https://github.com/vipgoogle-deepseek/aiweibo.git
cd aiweibo

# Install dependencies
pip install -r requirements.txt

# Configure AI models
cp config/ai_config.yaml.example config/ai_config.yaml
# Edit config/ai_config.yaml with your AI service credentials
```

### Configuration

Edit `config/ai_config.yaml` to configure:

```yaml
ai_models:
  primary:
    provider: "openai"  # or "baidu", "aliyun", etc.
    model: "gpt-4"
    api_key: "your-api-key"
  
  fallback:
    provider: "baidu"
    model: "ERNIE-Bot"
    api_key: "your-api-key"

weibo:
  update_interval: 3600  # seconds
  max_topics: 50

report:
  format: "json"         # or "html", "pdf"
  output_dir: "./reports"
```

### Usage

```bash
# Extract and analyze trending topics
python -m aiweibo.main

# Generate analysis report
python -m aiweibo.report --date 2026-05-12

# Run tests
pytest tests/

# Check logs
tail -f logs/aiweibo.log
```

## 📚 Core Modules

### 1. Data Extraction Module (`src/extractor/`)
Fetches and preprocesses Weibo trending topics.

- `weibo_crawler.py` - Main crawler for Weibo data
- `data_cleaner.py` - Data preprocessing and validation

### 2. AI Analysis Engine (`src/analyzer/`)
Performs analysis using configurable AI models.

- `analyzer.py` - Core analysis logic
- `model_manager.py` - AI model configuration and management
- `prompts.py` - Analysis prompts for different AI providers

### 3. Configuration Management (`src/config/`)
Handles configuration loading and validation.

- `config_loader.py` - YAML configuration parser
- `validators.py` - Configuration validation

### 4. Report Generation
Creates comprehensive analysis reports.

- Trend analysis
- Sentiment analysis
- Topic clustering
- Key insights

## 🔧 Configuration Guide

### AI Model Setup

Supported AI providers:
- **OpenAI** - GPT-3.5, GPT-4
- **Baidu** - ERNIE-Bot
- **Alibaba** - Qwen
- **DeepSeek** - DeepSeek models

### Environment Variables

```bash
export WEIBO_COOKIE="your-weibo-cookie"
export AI_PROVIDER="openai"
export AI_API_KEY="your-api-key"
export LOG_LEVEL="INFO"
```

## 📊 Output Examples

### Analysis Report
```json
{
  "date": "2026-05-12",
  "total_topics": 50,
  "analysis": {
    "trending_topics": [...],
    "sentiment": {
      "positive": 45.2,
      "neutral": 30.1,
      "negative": 24.7
    },
    "key_themes": [...],
    "insights": [...]
  }
}
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_extractor.py
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Development Guidelines

- Follow PEP 8 style guidelines
- Add tests for new features
- Update documentation for API changes
- Use meaningful commit messages

## 🐛 Known Issues

- None currently documented

## 📋 Roadmap

- [ ] Phase 1: Core data extraction
- [ ] Phase 2: AI analysis integration
- [ ] Phase 3: Report generation
- [ ] Phase 4: Web UI dashboard
- [ ] Phase 5: Real-time streaming
- [ ] Phase 6: Mobile app

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **vipgoogle-deepseek** - Project owner

## 💬 Support

For issues, questions, or suggestions:
- Open an [issue](https://github.com/vipgoogle-deepseek/aiweibo/issues)
- Check existing [discussions](https://github.com/vipgoogle-deepseek/aiweibo/discussions)
- Contact: (add contact info here)

## 🔗 Related Resources

- [Sina Weibo API Documentation](https://open.weibo.com/)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Baidu AI Documentation](https://ai.baidu.com/)

---

**Last Updated:** 2026-05-12  
**Status:** Under Development
