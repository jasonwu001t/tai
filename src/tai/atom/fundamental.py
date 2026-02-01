"""
tai.atom.fundamental - Fundamental data logic

Handles fundamental data from SEC and other providers.
"""

from typing import Optional, Dict, List, Any


class FundamentalDataHandler:
    """
    Handles fundamental data requests routing to appropriate providers.
    """
    
    _provider_classes: Dict[str, type] = {}
    _provider_instances: Dict[str, Any] = {}
    _initialized = False
    
    DEFAULT_PROVIDER = 'sec'
    
    @classmethod
    def _ensure_initialized(cls):
        """Lazy initialize provider registry."""
        if cls._initialized:
            return
        
        try:
            from tai.fundamental.sec import SEC
            cls._provider_classes['sec'] = SEC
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
                raise ValueError(f"Unknown fundamental provider: {vendor}. Available: {available}")
            cls._provider_instances[vendor] = cls._provider_classes[vendor]()
        
        return cls._provider_instances[vendor]
    
    @classmethod
    def get_fundamentals(cls, symbol: str, vendor: Optional[str] = None) -> Dict:
        """
        Get company fundamentals.
        
        Args:
            symbol: Stock symbol
            vendor: Provider to use (default: sec)
        
        Returns:
            Dict with fundamental data
        """
        provider = cls._get_provider(vendor)
        return provider.get_fundamentals(symbol)
    
    @classmethod
    def get_filings(
        cls,
        symbol: str,
        filing_type: Optional[str] = None,
        vendor: Optional[str] = None
    ) -> List[Dict]:
        """
        Get company filings.
        
        Args:
            symbol: Stock symbol
            filing_type: '10-K', '10-Q', '8-K', etc.
            vendor: Provider to use (default: sec)
        
        Returns:
            List of filing dicts
        """
        provider = cls._get_provider(vendor)
        return provider.get_filings(symbol, filing_type)
    
    @classmethod
    def get_financial_statements(
        cls,
        symbol: str,
        statement_type: str = 'income',
        vendor: Optional[str] = None
    ) -> Dict:
        """
        Get financial statements.
        
        Args:
            symbol: Stock symbol
            statement_type: 'income', 'balance', 'cashflow'
            vendor: Provider to use (default: sec)
        
        Returns:
            Dict with financial statement data
        """
        provider = cls._get_provider(vendor)
        return provider.get_financial_statements(symbol, statement_type)
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """List available fundamental providers."""
        cls._ensure_initialized()
        return list(cls._provider_classes.keys())
