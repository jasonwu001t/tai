"""
tai.core.auth - Base authentication utilities

Provides base authentication handler that other providers can extend.
"""

from abc import ABC, abstractmethod
from typing import Optional, Any
from tai.core.config import ConfigLoader
from tai.core.exceptions import AuthenticationError


class BaseAuth(ABC):
    """
    Base authentication handler.
    
    All provider-specific auth classes should inherit from this.
    
    Usage:
        class AlpacaAuth(BaseAuth):
            @property
            def provider_name(self) -> str:
                return 'alpaca'
            
            def _load_credentials(self):
                self.api_key = self.config.get_config('Alpaca', 'api_key')
                self.secret_key = self.config.get_config('Alpaca', 'secret_key')
            
            def authenticate(self) -> Any:
                # Return authenticated client
                return TradingClient(self.api_key, self.secret_key)
    """
    
    def __init__(self, config_file: str = 'auth.ini'):
        """
        Initialize auth handler.
        
        Args:
            config_file: Path to config file
        """
        self.config = ConfigLoader(config_file)
        self._client = None
        self._authenticated = False
        self._load_credentials()
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Name of the provider (e.g., 'alpaca', 'fred')."""
        pass
    
    @abstractmethod
    def _load_credentials(self):
        """Load credentials from config. Subclasses must implement."""
        pass
    
    @abstractmethod
    def authenticate(self) -> Any:
        """
        Authenticate and return a client.
        
        Returns:
            Authenticated client object
        
        Raises:
            AuthenticationError: If authentication fails
        """
        pass
    
    def get_client(self) -> Any:
        """
        Get authenticated client, authenticating if necessary.
        
        Returns:
            Authenticated client object
        """
        if not self._authenticated or self._client is None:
            self._client = self.authenticate()
            self._authenticated = True
        return self._client
    
    @property
    def is_authenticated(self) -> bool:
        """Check if currently authenticated."""
        return self._authenticated
    
    def reset(self):
        """Reset authentication state."""
        self._client = None
        self._authenticated = False
