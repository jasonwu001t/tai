"""
tai.trade.orders - Order submission logic

Handles order submission across different brokers.
"""

from typing import Optional, Dict, List, Any


class OrderHandler:
    """
    Handles order operations routing to appropriate brokers.
    
    IMPORTANT: Broker is REQUIRED for all operations - no defaults.
    """
    
    _broker_classes: Dict[str, type] = {}
    _broker_instances: Dict[str, Any] = {}
    _initialized = False
    
    @classmethod
    def _ensure_initialized(cls):
        """Lazy initialize broker registry."""
        if cls._initialized:
            return
        
        # Only register brokers that support trading (TradingBroker)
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
        
        # Note: Polygon is NOT registered - it's data-only
        
        cls._initialized = True
    
    @classmethod
    def _get_broker(cls, broker: str):
        """Get or create broker instance. broker is REQUIRED."""
        if not broker:
            cls._ensure_initialized()
            raise ValueError(
                f"broker parameter is REQUIRED for order operations. "
                f"Available brokers: {list(cls._broker_classes.keys())}"
            )
        
        cls._ensure_initialized()
        
        if broker not in cls._broker_instances:
            if broker not in cls._broker_classes:
                available = list(cls._broker_classes.keys())
                raise ValueError(f"Unknown broker: {broker}. Available: {available}")
            cls._broker_instances[broker] = cls._broker_classes[broker]()
        
        return cls._broker_instances[broker]
    
    @classmethod
    def submit_order(
        cls,
        broker: str,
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
            broker: Broker name (REQUIRED) - 'alpaca', 'robinhood', 'ib'
            symbol: Stock symbol
            qty: Quantity
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit'
            limit_price: Limit price (for limit orders)
            stop_price: Stop price (for stop orders)
            time_in_force: 'day', 'gtc', 'ioc', 'fok'
            **kwargs: Additional broker-specific parameters
        
        Returns:
            Order dict with id, status, etc.
        """
        trading_broker = cls._get_broker(broker)
        return trading_broker.submit_order(
            symbol=symbol,
            qty=qty,
            side=side,
            order_type=order_type,
            limit_price=limit_price,
            stop_price=stop_price,
            time_in_force=time_in_force,
            **kwargs
        )
    
    @classmethod
    def cancel_order(cls, order_id: str, broker: str) -> bool:
        """
        Cancel an order.
        
        Args:
            order_id: Order ID to cancel
            broker: Broker name (REQUIRED)
        
        Returns:
            True if cancelled successfully
        """
        trading_broker = cls._get_broker(broker)
        return trading_broker.cancel_order(order_id)
    
    @classmethod
    def get_orders(
        cls,
        broker: str,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get orders.
        
        Args:
            broker: Broker name (REQUIRED)
            status: Filter by status ('open', 'closed', 'all')
            limit: Maximum number of orders to return
        
        Returns:
            List of order dicts
        """
        trading_broker = cls._get_broker(broker)
        return trading_broker.get_orders(status=status, limit=limit)
    
    @classmethod
    def get_order(cls, order_id: str, broker: str) -> Dict:
        """
        Get a specific order by ID.
        
        Args:
            order_id: Order ID
            broker: Broker name (REQUIRED)
        
        Returns:
            Order dict
        """
        trading_broker = cls._get_broker(broker)
        return trading_broker.get_order(order_id)
    
    @classmethod
    def list_brokers(cls) -> List[str]:
        """List available trading brokers."""
        cls._ensure_initialized()
        return list(cls._broker_classes.keys())
