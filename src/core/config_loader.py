"""Configuration loader for documentation sources"""
import json
import os
from pathlib import Path


class DocConfig:
    """Manages configuration for different documentation sources"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            # Default to config/docs-config.json relative to project root
            project_root = Path(__file__).parent.parent.parent
            config_path = project_root / "config" / "docs-config.json"
        
        self.config_path = Path(config_path)
        self.configs = self._load_config()
    
    def _load_config(self):
        """Load configuration from JSON file"""
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}\n"
                "Please ensure config/docs-config.json exists."
            )
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_config(self, doc_key):
        """Get configuration for a specific documentation source"""
        config = self.configs.get(doc_key)
        if config is None:
            available = ', '.join(self.list_available_docs())
            raise ValueError(
                f"Documentation source '{doc_key}' not found.\n"
                f"Available sources: {available}"
            )
        return config
    
    def list_available_docs(self):
        """List all available documentation sources"""
        return list(self.configs.keys())
    
    def get_doc_name(self, doc_key):
        """Get the display name for a documentation source"""
        config = self.get_config(doc_key)
        return config.get('name', doc_key)

