"""
tai.core.config - Configuration management

Handles loading configuration from:
1. Environment variables (highest priority)
2. auth.ini config file (fallback)
"""

import configparser
import os
from typing import Optional


class ConfigLoader:
    """
    Configuration loader with environment variable support.
    
    Priority:
    1. Environment variables (e.g., ALPACA_API_KEY)
    2. Config file (auth.ini)
    
    Usage:
        config = ConfigLoader()
        api_key = config.get_config('Alpaca', 'api_key')
        # Checks ALPACA_API_KEY env var first, then auth.ini
    """
    
    def __init__(self, config_file: str = 'auth.ini'):
        """
        Initialize ConfigLoader.
        
        Args:
            config_file: Name of config file (default: auth.ini)
        """
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file if it exists."""
        config_path = self.get_config_path()
        if os.path.exists(config_path):
            self.config.read(config_path)
    
    def get_config_path(self) -> str:
        """
        Get the path to the config file.
        
        Looks in the tai/core directory for auth.ini.
        """
        package_dir = os.path.dirname(__file__)
        return os.path.join(package_dir, self.config_file)
    
    def get_config(self, section: str, key: str) -> Optional[str]:
        """
        Get configuration value.
        
        Checks environment variable first (SECTION_KEY format),
        then falls back to config file.
        
        Args:
            section: Config section (e.g., 'Alpaca')
            key: Config key (e.g., 'api_key')
        
        Returns:
            Configuration value or None if not found
        
        Example:
            # For section='Alpaca', key='api_key'
            # Checks ALPACA_API_KEY env var first
            value = config.get_config('Alpaca', 'api_key')
        """
        # Check environment variable first (SECTION_KEY format)
        env_key = f"{section.upper()}_{key.upper()}"
        env_value = os.getenv(env_key)
        if env_value:
            return env_value
        
        # Fall back to config file
        return self.config.get(section, key, fallback=None)
    
    def get_section(self, section: str) -> dict:
        """
        Get all keys from a config section.
        
        Args:
            section: Config section name
        
        Returns:
            Dict of all key-value pairs in the section
        """
        if not self.config.has_section(section):
            return {}
        return dict(self.config.items(section))
    
    def has_config(self, section: str, key: str) -> bool:
        """
        Check if a configuration value exists.
        
        Args:
            section: Config section
            key: Config key
        
        Returns:
            True if the config value exists
        """
        return self.get_config(section, key) is not None
