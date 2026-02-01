"""
tai.atom.social - Social media data logic

Handles social media data from X (Twitter), Reddit, and other providers.
"""

from typing import Optional, Dict, List, Any
import pandas as pd


class SocialDataHandler:
    """
    Handles social media data requests routing to appropriate providers.
    """
    
    _provider_classes: Dict[str, type] = {}
    _provider_instances: Dict[str, Any] = {}
    _initialized = False
    
    DEFAULT_PROVIDER = 'x'
    
    @classmethod
    def _ensure_initialized(cls):
        """Lazy initialize provider registry."""
        if cls._initialized:
            return
        
        try:
            from tai.social.x import X
            cls._provider_classes['x'] = X
        except ImportError:
            pass
        
        try:
            from tai.social.reddit import Reddit
            cls._provider_classes['reddit'] = Reddit
        except ImportError:
            pass
        
        cls._initialized = True
    
    @classmethod
    def _get_provider(cls, vendor: Optional[str] = None):
        """Get or create provider instance."""
        cls._ensure_initialized()
        vendor = vendor or cls.DEFAULT_PROVIDER
        
        if vendor not in cls._provider_instances:
            if vendor not in cls._provider_classes:
                available = list(cls._provider_classes.keys())
                raise ValueError(f"Unknown social provider: {vendor}. Available: {available}")
            cls._provider_instances[vendor] = cls._provider_classes[vendor]()
        
        return cls._provider_instances[vendor]
    
    @classmethod
    def get_mentions(
        cls,
        symbol: str,
        limit: int = 100,
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Get social media mentions.
        
        Args:
            symbol: Stock symbol
            limit: Number of mentions to retrieve
            vendor: 'x', 'reddit' (default: x)
        
        Returns:
            DataFrame with social mentions
        """
        provider = cls._get_provider(vendor)
        return provider.get_mentions(symbol, limit)
    
    @classmethod
    def get_sentiment(cls, symbol: str, vendor: Optional[str] = None) -> Dict:
        """
        Get sentiment analysis for a symbol.
        
        Args:
            symbol: Stock symbol
            vendor: 'x', 'reddit' (default: x)
        
        Returns:
            Dict with sentiment data
        """
        provider = cls._get_provider(vendor)
        return provider.get_sentiment(symbol)
    
    @classmethod
    def get_trending(cls, limit: int = 10, vendor: Optional[str] = None) -> pd.DataFrame:
        """
        Get trending symbols/topics.
        
        Args:
            limit: Maximum number of trending items
            vendor: Provider to use
        
        Returns:
            DataFrame with trending data
        """
        provider = cls._get_provider(vendor)
        return provider.get_trending(limit)
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """List available social providers."""
        cls._ensure_initialized()
        return list(cls._provider_classes.keys())
