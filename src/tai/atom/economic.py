"""
tai.atom.economic - Economic data logic

Handles economic data from FRED, BLS, FOMC, Treasury.
"""

from typing import Optional, Dict, List, Any
import pandas as pd


class EconomicDataHandler:
    """
    Handles economic data requests routing to appropriate providers.
    """
    
    _provider_classes: Dict[str, type] = {}
    _provider_instances: Dict[str, Any] = {}
    _initialized = False
    
    DEFAULT_PROVIDER = 'fred'
    
    @classmethod
    def _ensure_initialized(cls):
        """Lazy initialize provider registry."""
        if cls._initialized:
            return
        
        try:
            from tai.economic.fred import Fred
            cls._provider_classes['fred'] = Fred
        except ImportError:
            pass
        
        try:
            from tai.economic.bls import BLS
            cls._provider_classes['bls'] = BLS
        except ImportError:
            pass
        
        try:
            from tai.economic.fomc import FOMC
            cls._provider_classes['fomc'] = FOMC
        except ImportError:
            pass
        
        try:
            from tai.economic.treasury import Treasury
            cls._provider_classes['treasury'] = Treasury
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
                raise ValueError(f"Unknown economic provider: {vendor}. Available: {available}")
            cls._provider_instances[vendor] = cls._provider_classes[vendor]()
        
        return cls._provider_instances[vendor]
    
    @classmethod
    def get_series(
        cls,
        series: str,
        start: Optional[str] = None,
        end: Optional[str] = None,
        vendor: Optional[str] = None
    ) -> pd.Series:
        """
        Get economic data series.
        
        Args:
            series: Series name ('gdp', 'cpi', 'unemployment_rate', etc.)
            start: Start date
            end: End date
            vendor: 'fred', 'bls', 'fomc', 'treasury' (default: fred)
        
        Returns:
            pandas Series with economic data
        """
        provider = cls._get_provider(vendor)
        return provider.get_series(series, start, end)
    
    @classmethod
    def get_latest(cls, series: str, vendor: Optional[str] = None) -> Any:
        """
        Get latest value for a series.
        
        Args:
            series: Series name
            vendor: Provider to use
        
        Returns:
            Latest value
        """
        provider = cls._get_provider(vendor)
        return provider.get_latest(series)
    
    @classmethod
    def search(cls, query: str, vendor: Optional[str] = None) -> pd.DataFrame:
        """
        Search for available series.
        
        Args:
            query: Search query
            vendor: Provider to use (default: fred)
        
        Returns:
            DataFrame with matching series
        """
        provider = cls._get_provider(vendor)
        return provider.search(query)
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """List available economic providers."""
        cls._ensure_initialized()
        return list(cls._provider_classes.keys())
