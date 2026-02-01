"""
tai.trade - Unified Trading Entry Point

Provides a single interface for trading operations:
- Account management (balance, buying power)
- Position management (view, close positions)
- Order management (submit, cancel, modify orders)
- Order types (market, limit, stop, trailing stop, bracket, OCO)
- Trading utilities (calendar, clock, assets, watchlists)
- Portfolio history

IMPORTANT: broker parameter is REQUIRED for all trading operations
to prevent accidental trades on the wrong account.

Usage:
    from tai import trade
    
    # Account (broker required)
    account = trade.get_account(broker='alpaca')
    positions = trade.get_positions(broker='alpaca')
    
    # Orders (broker required)
    order = trade.submit_order(broker='alpaca', symbol='AAPL', qty=10, side='buy')
    orders = trade.get_orders(broker='alpaca')
    
    # Advanced orders
    bracket = trade.submit_bracket_order(
        broker='alpaca', symbol='AAPL', qty=10, side='buy',
        take_profit_price=160, stop_loss_price=145
    )
    
    # Utilities
    calendar = trade.get_calendar(broker='alpaca')
    clock = trade.get_clock(broker='alpaca')
"""

from typing import Optional, Dict, List, Any, Union
from datetime import datetime, date
import pandas as pd


class Trade:
    """
    Unified trading entry point.
    Routes requests to appropriate broker based on broker parameter.
    
    NOTE: broker parameter is REQUIRED to prevent accidental trades.
    """
    
    _broker_classes: Dict[str, type] = {}
    
    def __init__(self):
        self._broker_instances: Dict[str, Any] = {}
        self._initialized = False
    
    def _ensure_initialized(self):
        if self._initialized:
            return
        
        import importlib
        
        # Only register brokers that support trading (TradingBroker)
        # Note: Polygon is NOT registered - it's data-only
        broker_configs = [
            ('alpaca', 'tai.broker.alpaca', 'Alpaca'),
            ('robinhood', 'tai.broker.robinhood', 'Robinhood'),
            ('ib', 'tai.broker.ib', 'IB'),
        ]
        for name, module_path, class_name in broker_configs:
            try:
                module = importlib.import_module(module_path)
                self._broker_classes[name] = getattr(module, class_name)
            except (ImportError, AttributeError):
                pass
        
        self._initialized = True
    
    def _get_broker(self, broker: str) -> tuple:
        """Get broker instance. Broker parameter is REQUIRED."""
        if not broker:
            raise ValueError(
                "broker parameter is required for trading operations. "
                f"Available brokers: {self.list_brokers()}"
            )
        
        self._ensure_initialized()
        broker = broker.lower()
        
        if broker not in self._broker_instances:
            if broker not in self._broker_classes:
                raise ValueError(f"Unknown broker: {broker}. Available: {list(self._broker_classes.keys())}")
            self._broker_instances[broker] = self._broker_classes[broker]()
        
        return self._broker_instances[broker], broker
    
    def list_brokers(self) -> List[str]:
        """List available trading brokers."""
        self._ensure_initialized()
        return list(self._broker_classes.keys())
    
    # ========== ACCOUNT ==========
    
    def get_account(self, broker: str) -> Dict:
        """Get account information. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.get_account()
        result['broker'] = broker_name
        return result
    
    # ========== POSITIONS ==========
    
    def get_positions(self, broker: str) -> List[Dict]:
        """Get all positions. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        positions = b.get_positions()
        for pos in positions:
            pos['broker'] = broker_name
        return positions
    
    def get_position(self, broker: str, symbol: str) -> Dict:
        """Get position for a specific symbol. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.get_position(symbol)
        result['broker'] = broker_name
        return result
    
    def close_position(
        self, 
        broker: str, 
        symbol: str, 
        qty: Optional[float] = None
    ) -> Dict:
        """Close position for a symbol (all or partial). Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.close_position(symbol, qty)
        result['broker'] = broker_name
        return result
    
    def close_all_positions(
        self, 
        broker: str, 
        cancel_orders: bool = True
    ) -> List[Dict]:
        """Close all positions. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        results = b.close_all_positions(cancel_orders)
        for r in results:
            r['broker'] = broker_name
        return results
    
    # ========== ORDERS ==========
    
    def submit_order(
        self,
        broker: str,
        symbol: str,
        qty: float,
        side: str,
        order_type: str = 'market',
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        trail_percent: Optional[float] = None,
        trail_price: Optional[float] = None,
        time_in_force: str = 'day',
        extended_hours: bool = False,
        client_order_id: Optional[str] = None,
        **kwargs
    ) -> Dict:
        """
        Submit an order. Broker is REQUIRED.
        
        Args:
            broker: Broker to use ('alpaca', 'robinhood', 'ib')
            symbol: Stock/crypto symbol
            qty: Quantity to trade
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit', 'trailing_stop'
            limit_price: Limit price (for limit/stop_limit orders)
            stop_price: Stop price (for stop/stop_limit orders)
            trail_percent: Trailing percent (for trailing_stop)
            trail_price: Trailing dollar amount (for trailing_stop)
            time_in_force: 'day', 'gtc', 'ioc', 'fok'
            extended_hours: Allow extended hours trading
            client_order_id: Custom order ID
        """
        b, broker_name = self._get_broker(broker)
        result = b.submit_order(
            symbol=symbol,
            qty=qty,
            side=side,
            order_type=order_type,
            limit_price=limit_price,
            stop_price=stop_price,
            trail_percent=trail_percent,
            trail_price=trail_price,
            time_in_force=time_in_force,
            extended_hours=extended_hours,
            client_order_id=client_order_id,
            **kwargs
        )
        result['broker'] = broker_name
        return result
    
    def submit_bracket_order(
        self,
        broker: str,
        symbol: str,
        qty: float,
        side: str,
        take_profit_price: float,
        stop_loss_price: float,
        limit_price: Optional[float] = None,
        time_in_force: str = 'day'
    ) -> Dict:
        """
        Submit a bracket order (entry + take profit + stop loss).
        Broker is REQUIRED.
        """
        b, broker_name = self._get_broker(broker)
        result = b.submit_bracket_order(
            symbol=symbol,
            qty=qty,
            side=side,
            take_profit_price=take_profit_price,
            stop_loss_price=stop_loss_price,
            limit_price=limit_price,
            time_in_force=time_in_force
        )
        result['broker'] = broker_name
        return result
    
    def submit_oco_order(
        self,
        broker: str,
        symbol: str,
        qty: float,
        side: str,
        take_profit_price: float,
        stop_loss_price: float,
        time_in_force: str = 'day'
    ) -> Dict:
        """
        Submit an OCO (One-Cancels-Other) order.
        Broker is REQUIRED.
        """
        b, broker_name = self._get_broker(broker)
        result = b.submit_oco_order(
            symbol=symbol,
            qty=qty,
            side=side,
            take_profit_price=take_profit_price,
            stop_loss_price=stop_loss_price,
            time_in_force=time_in_force
        )
        result['broker'] = broker_name
        return result
    
    def get_order(self, broker: str, order_id: str) -> Dict:
        """Get a specific order by ID. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.get_order(order_id)
        result['broker'] = broker_name
        return result
    
    def get_orders(
        self, 
        broker: str, 
        status: Optional[str] = None, 
        limit: int = 100
    ) -> List[Dict]:
        """Get orders. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        orders = b.get_orders(status, limit)
        for order in orders:
            order['broker'] = broker_name
        return orders
    
    def cancel_order(self, broker: str, order_id: str) -> bool:
        """Cancel an order. Broker is REQUIRED."""
        b, _ = self._get_broker(broker)
        return b.cancel_order(order_id)
    
    def cancel_all_orders(self, broker: str) -> List[Dict]:
        """Cancel all open orders. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        results = b.cancel_all_orders()
        for r in results:
            r['broker'] = broker_name
        return results
    
    def replace_order(
        self,
        broker: str,
        order_id: str,
        qty: Optional[float] = None,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        trail: Optional[float] = None,
        time_in_force: Optional[str] = None
    ) -> Dict:
        """Replace/modify an existing order. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.replace_order(
            order_id=order_id,
            qty=qty,
            limit_price=limit_price,
            stop_price=stop_price,
            trail=trail,
            time_in_force=time_in_force
        )
        result['broker'] = broker_name
        return result
    
    # ========== TRADING UTILITIES ==========
    
    def get_assets(
        self, 
        broker: str,
        status: str = 'active', 
        asset_class: Optional[str] = None
    ) -> pd.DataFrame:
        """Get available assets. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        df = b.get_assets(status, asset_class)
        df['broker'] = broker_name
        return df
    
    def get_asset(self, broker: str, symbol: str) -> Dict:
        """Get asset info for a symbol. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.get_asset(symbol)
        result['broker'] = broker_name
        return result
    
    def get_calendar(
        self, 
        broker: str,
        start: Optional[str] = None, 
        end: Optional[str] = None
    ) -> pd.DataFrame:
        """Get market calendar. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        df = b.get_calendar(start, end)
        df['broker'] = broker_name
        return df
    
    def get_clock(self, broker: str) -> Dict:
        """Get market clock (current time, open/close status). Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.get_clock()
        result['broker'] = broker_name
        return result
    
    def get_portfolio_history(
        self,
        broker: str,
        period: str = '1M',
        timeframe: str = '1D',
        extended_hours: bool = False
    ) -> pd.DataFrame:
        """
        Get portfolio history. Broker is REQUIRED.
        
        Args:
            broker: Broker to use
            period: '1D', '1W', '1M', '3M', '6M', '1A', 'all'
            timeframe: '1Min', '5Min', '15Min', '1H', '1D'
        """
        b, broker_name = self._get_broker(broker)
        df = b.get_portfolio_history(period, timeframe, extended_hours)
        df['broker'] = broker_name
        return df
    
    # ========== WATCHLISTS ==========
    
    def get_watchlists(self, broker: str) -> List[Dict]:
        """Get all watchlists. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        watchlists = b.get_watchlists()
        for w in watchlists:
            w['broker'] = broker_name
        return watchlists
    
    def get_watchlist(self, broker: str, watchlist_id: str) -> Dict:
        """Get a specific watchlist. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.get_watchlist(watchlist_id)
        result['broker'] = broker_name
        return result
    
    def create_watchlist(
        self, 
        broker: str, 
        name: str, 
        symbols: List[str]
    ) -> Dict:
        """Create a new watchlist. Broker is REQUIRED."""
        b, broker_name = self._get_broker(broker)
        result = b.create_watchlist(name, symbols)
        result['broker'] = broker_name
        return result
    
    def delete_watchlist(self, broker: str, watchlist_id: str) -> bool:
        """Delete a watchlist. Broker is REQUIRED."""
        b, _ = self._get_broker(broker)
        return b.delete_watchlist(watchlist_id)
    
    # ========== STREAMING ==========
    
    def get_trading_stream(self, broker: str):
        """
        Get trading stream for real-time order updates.
        Broker is REQUIRED.
        
        Usage:
            stream = trade.get_trading_stream(broker='alpaca')
            
            async def handle_update(data):
                print(data)
            
            stream.subscribe_trade_updates(handle_update)
            stream.run()
        """
        b, _ = self._get_broker(broker)
        return b.get_trading_stream()


# Singleton instance
trade = Trade()

__all__ = ["Trade", "trade"]
