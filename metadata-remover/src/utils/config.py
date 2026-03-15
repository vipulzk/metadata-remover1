"""
Configuration management for the metadata remover
"""
import json
import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Application configuration manager"""
    
    DEFAULT_CONFIG = {
        'backup_enabled': True,
        'backup_directory': '',
        'output_directory': '',
        'theme': 'dark',
        'generate_reports': True,
        'report_format': 'html',  # json or html
        'auto_verify': True,
        'window_width': 1200,
        'window_height': 800
    }
    
    def __init__(self, config_file: str = None):
        """Initialize configuration"""
        if config_file is None:
            # Use default config location
            config_dir = Path.home() / '.metadata-remover'
            config_dir.mkdir(exist_ok=True)
            config_file = config_dir / 'config.json'
        
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults
                    config = self.DEFAULT_CONFIG.copy()
                    config.update(loaded_config)
                    return config
            except Exception:
                return self.DEFAULT_CONFIG.copy()
        
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self) -> bool:
        """Save configuration to file"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception:
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value"""
        self.config[key] = value
    
    def reset_to_defaults(self) -> None:
        """Reset configuration to defaults"""
        self.config = self.DEFAULT_CONFIG.copy()
        self.save_config()
