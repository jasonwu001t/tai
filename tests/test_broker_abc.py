"""
Tests for tai.broker.abc module - Abstract base classes for brokers.
"""

import pytest
from unittest.mock import Mock, patch
import pandas as pd


class TestBrokerABC:
    """Tests for Broker abstract base class."""
    
    def test_broker_import(self):
        """Test Broker can be imported."""
        from tai.broker.abc import Broker
        
        assert Broker is not None
    
    def test_broker_is_abstract(self):
        """Test that Broker cannot be instantiated directly."""
        from tai.broker.abc import Broker
        
        with pytest.raises(TypeError):
            Broker()
    
    def test_broker_implementation(self, mock_historical_data, mock_quote_data, mock_option_chain_data):
        """Test that Broker can be subclassed."""
        from tai.broker.abc import Broker
        
        class TestBroker(Broker):
            @property
            def name(self) -> str:
                return 'test_broker'
            
            def is_authenticated(self) -> bool:
                return True
            
            def get_historical(self, symbol, start, end, timeframe='1D'):
                return mock_historical_data
            
            def get_quote(self, symbol):
                return mock_quote_data
            
            def get_option_chain(self, symbol, expiration=None):
                return mock_option_chain_data
        
        broker = TestBroker()
        
        assert broker.name == 'test_broker'
        assert broker.is_authenticated() is True
        
        hist = broker.get_historical('AAPL', '2024-01-01', '2024-01-31')
        assert len(hist) == 30
        
        quote = broker.get_quote('AAPL')
        assert quote['symbol'] == 'AAPL'
        
        chain = broker.get_option_chain('AAPL')
        assert len(chain) == 4
    
    def test_broker_get_bars_default(self, mock_historical_data):
        """Test Broker default get_bars implementation."""
        from tai.broker.abc import Broker
        
        class TestBroker(Broker):
            @property
            def name(self) -> str:
                return 'test'
            
            def is_authenticated(self) -> bool:
                return True
            
            def get_historical(self, symbol, start, end, timeframe='1D'):
                df = mock_historical_data.copy()
                df['symbol'] = symbol
                return df
            
            def get_quote(self, symbol):
                return {}
            
            def get_option_chain(self, symbol, expiration=None):
                return pd.DataFrame()
        
        broker = TestBroker()
        
        result = broker.get_bars(['AAPL', 'GOOGL'], '2024-01-01', '2024-01-31')
        
        assert 'AAPL' in result
        assert 'GOOGL' in result
        assert len(result) == 2


class TestTradingBrokerABC:
    """Tests for TradingBroker abstract base class."""
    
    def test_trading_broker_import(self):
        """Test TradingBroker can be imported."""
        from tai.broker.abc import TradingBroker
        
        assert TradingBroker is not None
    
    def test_trading_broker_is_abstract(self):
        """Test that TradingBroker cannot be instantiated directly."""
        from tai.broker.abc import TradingBroker
        
        with pytest.raises(TypeError):
            TradingBroker()
    
    def test_trading_broker_inherits_broker(self):
        """Test TradingBroker inherits from Broker."""
        from tai.broker.abc import Broker, TradingBroker
        
        assert issubclass(TradingBroker, Broker)
    
    def test_trading_broker_implementation(self, mock_historical_data, mock_quote_data, 
                                           mock_option_chain_data, mock_account_data, 
                                           mock_position_data):
        """Test that TradingBroker can be subclassed."""
        from tai.broker.abc import TradingBroker
        
        class TestTradingBroker(TradingBroker):
            @property
            def name(self) -> str:
                return 'test_trading'
            
            def is_authenticated(self) -> bool:
                return True
            
            def get_historical(self, symbol, start, end, timeframe='1D'):
                return mock_historical_data
            
            def get_quote(self, symbol):
                return mock_quote_data
            
            def get_option_chain(self, symbol, expiration=None):
                return mock_option_chain_data
            
            def get_account(self):
                return mock_account_data
            
            def get_positions(self):
                return mock_position_data
            
            def submit_order(self, symbol, qty, side, order_type='market', 
                           limit_price=None, stop_price=None, time_in_force='day', **kwargs):
                return {'id': 'test-order'}
            
            def cancel_order(self, order_id):
                return True
        
        broker = TestTradingBroker()
        
        # Test inherited methods
        assert broker.name == 'test_trading'
        hist = broker.get_historical('AAPL', '2024-01-01', '2024-01-31')
        assert len(hist) == 30
        
        # Test trading-specific methods
        account = broker.get_account()
        assert account['equity'] == 100000.00
        
        positions = broker.get_positions()
        assert len(positions) == 2
    
    def test_trading_broker_get_orders_not_implemented(self, mock_historical_data):
        """Test TradingBroker get_orders raises NotImplementedError by default."""
        from tai.broker.abc import TradingBroker
        
        class MinimalTradingBroker(TradingBroker):
            @property
            def name(self):
                return 'minimal'
            
            def is_authenticated(self):
                return True
            
            def get_historical(self, symbol, start, end, timeframe='1D'):
                return mock_historical_data
            
            def get_quote(self, symbol):
                return {}
            
            def get_option_chain(self, symbol, expiration=None):
                return pd.DataFrame()
            
            def get_account(self):
                return {}
            
            def get_positions(self):
                return []
            
            def submit_order(self, symbol, qty, side, **kwargs):
                return {}
            
            def cancel_order(self, order_id):
                return True
        
        broker = MinimalTradingBroker()
        
        with pytest.raises(NotImplementedError):
            broker.get_orders()
    
    def test_trading_broker_get_order_not_implemented(self, mock_historical_data):
        """Test TradingBroker get_order raises NotImplementedError by default."""
        from tai.broker.abc import TradingBroker
        
        class MinimalTradingBroker(TradingBroker):
            @property
            def name(self):
                return 'minimal'
            
            def is_authenticated(self):
                return True
            
            def get_historical(self, symbol, start, end, timeframe='1D'):
                return mock_historical_data
            
            def get_quote(self, symbol):
                return {}
            
            def get_option_chain(self, symbol, expiration=None):
                return pd.DataFrame()
            
            def get_account(self):
                return {}
            
            def get_positions(self):
                return []
            
            def submit_order(self, symbol, qty, side, **kwargs):
                return {}
            
            def cancel_order(self, order_id):
                return True
        
        broker = MinimalTradingBroker()
        
        with pytest.raises(NotImplementedError):
            broker.get_order('order-123')


class TestBrokerModuleExports:
    """Tests for broker module exports."""
    
    def test_broker_module_exports_broker(self):
        """Test broker module exports Broker class."""
        from tai.broker import Broker
        
        assert Broker is not None
    
    def test_broker_module_exports_trading_broker(self):
        """Test broker module exports TradingBroker class."""
        from tai.broker import TradingBroker
        
        assert TradingBroker is not None
    
    def test_broker_module_exports_alpaca(self):
        """Test broker module exports Alpaca class."""
        from tai.broker import Alpaca
        
        assert Alpaca is not None
    
    def test_broker_module_exports_robinhood(self):
        """Test broker module exports Robinhood class."""
        from tai.broker import Robinhood
        
        assert Robinhood is not None
    
    def test_broker_module_exports_ib(self):
        """Test broker module exports IB class."""
        from tai.broker import IB
        
        assert IB is not None
    
    def test_broker_module_exports_polygon(self):
        """Test broker module exports Polygon class."""
        from tai.broker import Polygon
        
        assert Polygon is not None
