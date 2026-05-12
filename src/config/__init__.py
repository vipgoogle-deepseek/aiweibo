"""
Configuration management for AIWeibo system.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class ConfigLoader:
    """Load and manage configuration from YAML files."""
    
    def __init__(self, config_path: str = "config/ai_config.yaml"):
        self.config_path = Path(config_path)
        self._config: Optional[Dict[str, Any]] = None
    
    def load(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            raw_config = yaml.safe_load(f)
        
        # Expand environment variables
        self._config = self._expand_env_vars(raw_config)
        return self._config
    
    def _expand_env_vars(self, config: Any) -> Any:
        """Expand environment variables in configuration values."""
        if isinstance(config, str):
            # Match ${VAR_NAME} pattern
            pattern = r'\$\{([^}]+)\}'
            matches = re.findall(pattern, config)
            for var_name in matches:
                env_value = os.environ.get(var_name, "")
                config = config.replace(f"${{{var_name}}}", env_value)
            return config
        elif isinstance(config, dict):
            return {key: self._expand_env_vars(value) for key, value in config.items()}
        elif isinstance(config, list):
            return [self._expand_env_vars(item) for item in config]
        else:
            return config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by dot-notation key."""
        if self._config is None:
            self.load()
        
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def validate(self) -> bool:
        """Validate the configuration."""
        if self._config is None:
            self.load()
        
        required_keys = [
            'ai_models.primary.provider',
            'ai_models.primary.model',
            'weibo.update_interval',
            'report.format'
        ]
        
        for key in required_keys:
            if self.get(key) is None:
                raise ValueError(f"Missing required configuration: {key}")
        
        return True


def load_config(config_path: str = "config/ai_config.yaml") -> Dict[str, Any]:
    """Convenience function to load configuration."""
    loader = ConfigLoader(config_path)
    loader.validate()
    return loader.load()
