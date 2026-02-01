"""
tai.atom.market - Market data logic

Handles stock, options, and quote data from various brokers.
"""

from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
import pandas as pd


class MarketDataHandler:
    """
    Handles market data requests routing to appropriate brokers.
    """
    
    _broker_classes: Dict[str, type] = {}
    _broker_instances: Dict[str, Any] = {}
    _initialized = False
    
    DEFAULT_BROKER = 'alpaca'
    
    @classmethod
    def _ensure_initialized(cls):
        """Lazy initialize broker registry."""
        if cls._initialized:
            return
        
        # Register brokers
        try:
            from tai.broker.alpaca import Alpaca
            cls._broker_classes['alpaca'] = Alpaca
        except ImportError:
            pass
        
        try:
            from tai.broker.robinhood import Robinhood
            cls._broker_classes['robinhood'] = Robinhood
        except ImportError:
            pass
        
        try:
            from tai.broker.ib import IB
            cls._broker_classes['ib'] = IB
        except ImportError:
            pass
        
        try:
            from tai.broker.polygon import Polygon
            cls._broker_classes['polygon'] = Polygon
        except ImportError:
            pass
        
        cls._initialized = True
    
    @classmethod
    def _get_broker(cls, vendor: Optional[str] = None):
        """Get or create broker instance."""
        cls._ensure_initialized()
        vendor = vendor or cls.DEFAULT_BROKER
        
        if vendor not in cls._broker_instances:
            if vendor not in cls._broker_classes:
                available = list(cls._broker_classes.keys())
                raise ValueError(f"Unknown broker: {vendor}. Available: {available}")
            cls._broker_instances[vendor] = cls._broker_classes[vendor]()
        
        return cls._broker_instances[vendor]
    
    @classmethod
    def get_historical(
        cls,
        symbol: str,
        start: Optional[str] = None,
        end: Optional[str] = None,
        days: Optional[int] = None,
        timeframe: str = '1D',
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Get historical OHLCV data.
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            start: Start date 'YYYY-MM-DD'
            end: End date 'YYYY-MM-DD'
            days: Lookback days (alternative to start/end)
            timeframe: '1D', '1H', '5Min', etc.
            vendor: 'alpaca', 'robinhood', 'polygon', 'ib' (default: alpaca)
        
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        """
        broker = cls._get_broker(vendor)
        
        # Handle days parameter
        if days and not start:
            end = end or datetime.now().strftime('%Y-%m-%d')
            start = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        return broker.get_historical(symbol, start, end, timeframe)
    
    @classmethod
    def get_quote(cls, symbol: str, vendor: Optional[str] = None) -> Dict:
        """
        Get latest quote.
        
        Args:
            symbol: Stock symbol
            vendor: Broker to use (default: alpaca)
        
        Returns:
            Dict with bid, ask, bid_size, ask_size, timestamp
        """
        broker = cls._get_broker(vendor)
        return broker.get_quote(symbol)
    
    @classmethod
    def get_option_chain(
        cls,
        symbol: str,
        expiration: Optional[str] = None,
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Get option chain for a symbol.
        
        Args:
            symbol: Underlying symbol
            expiration: Expiration date 'YYYY-MM-DD'
            vendor: Broker to use (default: alpaca)
        
        Returns:
            DataFrame with option chain data
        """
        broker = cls._get_broker(vendor)
        return broker.get_option_chain(symbol, expiration)
    
    @classmethod
    def get_bars(
        cls,
        symbols: List[str],
        start: str,
        end: str,
        timeframe: str = '1D',
        vendor: Optional[str] = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Get historical bars for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            start: Start date
            end: End date
            timeframe: Data timeframe
            vendor: Broker to use
        
        Returns:
            Dict mapping symbol to DataFrame
        """
        broker = cls._get_broker(vendor)
        return broker.get_bars(symbols, start, end, timeframe)
    
    @classmethod
    def list_brokers(cls) -> List[str]:
        """List available brokers."""
        cls._ensure_initialized()
        return list(cls._broker_classes.keys())
