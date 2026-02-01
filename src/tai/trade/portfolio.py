"""
tai.trade.portfolio - Portfolio and account logic

Handles positions and account information across different brokers.
"""

from typing import Optional, Dict, List, Any


class PortfolioHandler:
    """
    Handles portfolio/account operations routing to appropriate brokers.
    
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
                f"broker parameter is REQUIRED for portfolio operations. "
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
    def get_account(cls, broker: str) -> Dict:
        """
        Get account information.
        
        Args:
            broker: Broker name (REQUIRED) - 'alpaca', 'robinhood', 'ib'
        
        Returns:
            Dict with account info:
                - equity: float
                - cash: float
                - buying_power: float
                - portfolio_value: float
        """
        trading_broker = cls._get_broker(broker)
        return trading_broker.get_account()
    
    @classmethod
    def get_positions(cls, broker: str) -> List[Dict]:
        """
        Get current positions.
        
        Args:
            broker: Broker name (REQUIRED) - 'alpaca', 'robinhood', 'ib'
        
        Returns:
            List of position dicts:
                - symbol: str
                - qty: float
                - avg_entry_price: float
                - market_value: float
                - unrealized_pl: float
        """
        trading_broker = cls._get_broker(broker)
        return trading_broker.get_positions()
    
    @classmethod
    def get_position(cls, symbol: str, broker: str) -> Optional[Dict]:
        """
        Get position for a specific symbol.
        
        Args:
            symbol: Stock symbol
            broker: Broker name (REQUIRED)
        
        Returns:
            Position dict or None if no position
        """
        positions = cls.get_positions(broker)
        for pos in positions:
            if pos.get('symbol', '').upper() == symbol.upper():
                return pos
        return None
    
    @classmethod
    def get_portfolio_value(cls, broker: str) -> float:
        """
        Get total portfolio value.
        
        Args:
            broker: Broker name (REQUIRED)
        
        Returns:
            Total portfolio value
        """
        account = cls.get_account(broker)
        return account.get('portfolio_value', 0.0)
    
    @classmethod
    def get_buying_power(cls, broker: str) -> float:
        """
        Get available buying power.
        
        Args:
            broker: Broker name (REQUIRED)
        
        Returns:
            Available buying power
        """
        account = cls.get_account(broker)
        return account.get('buying_power', 0.0)
    
    @classmethod
    def get_cash(cls, broker: str) -> float:
        """
        Get available cash.
        
        Args:
            broker: Broker name (REQUIRED)
        
        Returns:
            Available cash
        """
        account = cls.get_account(broker)
        return account.get('cash', 0.0)
    
    @classmethod
    def list_brokers(cls) -> List[str]:
        """List available trading brokers."""
        cls._ensure_initialized()
        return list(cls._broker_classes.keys())
