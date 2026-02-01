"""
tai.core.base - Base provider class

All providers (brokers, economic, fundamental, social) inherit from BaseProvider.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseProvider(ABC):
    """
    Root base class for all providers.
    
    All brokers and data providers inherit from this class.
    Provides common interface for authentication and health checks.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Provider identifier.
        
        Returns:
            str: Unique name for this provider (e.g., 'alpaca', 'fred', 'sec')
        """
        pass
    
    @abstractmethod
    def is_authenticated(self) -> bool:
        """
        Check if the provider is authenticated.
        
        Returns:
            bool: True if authenticated and ready to use
        """
        pass
    
    def health_check(self) -> Dict[str, Any]:
        """
        Return provider health status.
        
        Returns:
            Dict with provider status information
        """
        return {
            "provider": self.name,
            "authenticated": self.is_authenticated()
        }
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}')>"
