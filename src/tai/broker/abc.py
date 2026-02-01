"""
tai.broker.abc - Abstract base classes for brokers

Broker: Base class for market data brokers (Polygon extends this)
TradingBroker: Base class for brokers with trading capabilities (Alpaca, IB, Robinhood)
"""

from abc import abstractmethod
from typing import Dict, List, Optional, Any
import pandas as pd

from tai.core.base import BaseProvider


class Broker(BaseProvider):
    """
    Base class for market data brokers.
    
    All brokers that provide market data should extend this class.
    Data-only brokers (like Polygon) extend this class directly.
    Trading brokers extend TradingBroker which inherits from this.
    
    Required methods:
        - get_historical: Get historical OHLCV data
        - get_quote: Get latest quote
        - get_option_chain: Get option chain
    """
    
    @abstractmethod
    def get_historical(
        self,
        symbol: str,
        start: str,
        end: str,
        timeframe: str = '1D'
    ) -> pd.DataFrame:
        """
        Get historical OHLCV data.
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            start: Start date 'YYYY-MM-DD'
            end: End date 'YYYY-MM-DD'
            timeframe: Data timeframe ('1D', '1H', '5Min', etc.)
        
        Returns:
            DataFrame with columns:
                - timestamp: datetime
                - open: float
                - high: float
                - low: float
                - close: float
                - volume: int
                - vwap: float (optional)
        """
        pass
    
    @abstractmethod
    def get_quote(self, symbol: str) -> Dict:
        """
        Get latest quote for a symbol.
        
        Args:
            symbol: Stock symbol
        
        Returns:
            Dict with keys:
                - symbol: str
                - bid: float
                - ask: float
                - bid_size: int
                - ask_size: int
                - timestamp: datetime
        """
        pass
    
    @abstractmethod
    def get_option_chain(
        self,
        symbol: str,
        expiration: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Get option chain for a symbol.
        
        Args:
            symbol: Underlying symbol
            expiration: Expiration date 'YYYY-MM-DD' (optional)
        
        Returns:
            DataFrame with option chain data
        """
        pass
    
    def get_bars(
        self,
        symbols: List[str],
        start: str,
        end: str,
        timeframe: str = '1D'
    ) -> Dict[str, pd.DataFrame]:
        """
        Get historical bars for multiple symbols.
        
        Default implementation calls get_historical for each symbol.
        Subclasses can override for more efficient batch fetching.
        
        Args:
            symbols: List of stock symbols
            start: Start date
            end: End date
            timeframe: Data timeframe
        
        Returns:
            Dict mapping symbol to DataFrame
        """
        result = {}
        for symbol in symbols:
            result[symbol] = self.get_historical(symbol, start, end, timeframe)
        return result


class TradingBroker(Broker):
    """
    Base class for brokers with trading capabilities.
    
    Extends Broker with trading methods for:
        - Account information
        - Position management
        - Order submission and management
    
    Brokers like Alpaca, Interactive Brokers, and Robinhood extend this class.
    """
    
    @abstractmethod
    def get_account(self) -> Dict:
        """
        Get account information.
        
        Returns:
            Dict with keys:
                - equity: float
                - cash: float
                - buying_power: float
                - portfolio_value: float
        """
        pass
    
    @abstractmethod
    def get_positions(self) -> List[Dict]:
        """
        Get current positions.
        
        Returns:
            List of position dicts with keys:
                - symbol: str
                - qty: float
                - avg_entry_price: float
                - market_value: float
                - unrealized_pl: float
                - unrealized_pl_pct: float
        """
        pass
    
    @abstractmethod
    def submit_order(
        self,
        symbol: str,
        qty: float,
        side: str,
        order_type: str = 'market',
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = 'day',
        **kwargs
    ) -> Dict:
        """
        Submit an order.
        
        Args:
            symbol: Stock symbol
            qty: Quantity
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit'
            limit_price: Limit price (for limit orders)
            stop_price: Stop price (for stop orders)
            time_in_force: 'day', 'gtc', 'ioc', 'fok'
            **kwargs: Additional broker-specific parameters
        
        Returns:
            Dict with keys:
                - id: str
                - symbol: str
                - side: str
                - qty: float
                - type: str
                - status: str
                - submitted_at: datetime
        """
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an order.
        
        Args:
            order_id: Order ID to cancel
        
        Returns:
            True if cancelled successfully
        """
        pass
    
    def get_orders(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get orders.
        
        Default implementation raises NotImplementedError.
        Subclasses should override if they support order listing.
        
        Args:
            status: Filter by status ('open', 'closed', 'all')
            limit: Maximum number of orders to return
        
        Returns:
            List of order dicts
        """
        raise NotImplementedError("get_orders not implemented for this broker")
    
    def get_order(self, order_id: str) -> Dict:
        """
        Get a specific order by ID.
        
        Default implementation raises NotImplementedError.
        Subclasses should override if they support this.
        
        Args:
            order_id: Order ID
        
        Returns:
            Order dict
        """
        raise NotImplementedError("get_order not implemented for this broker")
