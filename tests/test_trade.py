"""
Tests for tai.trade module - Unified trading entry point.

Note: Order submission and cancellation tests are excluded
to avoid accidental real money transactions. Only read-only
operations (get_account, get_positions, get_orders) are tested.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime


class TestTradeImport:
    """Tests for Trade imports."""
    
    def test_trade_import_from_tai(self):
        """Test trade can be imported from tai."""
        from tai import trade
        
        assert trade is not None
    
    def test_trade_import_class(self):
        """Test Trade class can be imported."""
        from tai.trade import Trade
        
        assert Trade is not None
    
    def test_trade_singleton(self):
        """Test trade is a singleton instance."""
        from tai import trade
        from tai.trade import trade as trade2
        
        assert trade is trade2


class TestTradeInit:
    """Tests for Trade initialization."""
    
    def test_trade_init(self):
        """Test Trade initialization."""
        from tai.trade import Trade
        
        trade = Trade()
        
        assert trade._broker_instances == {}
        assert trade._initialized is False


class TestTradeBrokerRequired:
    """Tests for Trade broker requirement."""
    
    def test_broker_required_empty_string(self):
        """Test that empty broker raises ValueError."""
        from tai.trade import Trade
        
        trade = Trade()
        trade._initialized = True
        
        with pytest.raises(ValueError, match="REQUIRED"):
            trade._get_broker('')
    
    def test_broker_required_none(self):
        """Test that None broker raises ValueError."""
        from tai.trade import Trade
        
        trade = Trade()
        trade._initialized = True
        
        with pytest.raises(ValueError, match="REQUIRED"):
            trade._get_broker(None)
    
    def test_unknown_broker(self):
        """Test that unknown broker raises ValueError."""
        from tai.trade import Trade
        
        trade = Trade()
        trade._initialized = True
        trade._broker_classes = {'alpaca': Mock}
        
        with pytest.raises(ValueError, match="Unknown broker"):
            trade._get_broker('nonexistent')


class TestTradeListMethods:
    """Tests for Trade list methods."""
    
    def test_list_brokers(self):
        """Test list_brokers method."""
        from tai.trade import Trade
        
        trade = Trade()
        brokers = trade.list_brokers()
        
        assert isinstance(brokers, list)
    
    def test_list_brokers_excludes_polygon(self):
        """Test that Polygon is not in trading brokers."""
        from tai.trade import Trade
        
        trade = Trade()
        brokers = trade.list_brokers()
        
        # Polygon is data-only, should not be in trading brokers
        assert 'polygon' not in brokers


class TestTradeAccountMethods:
    """Tests for Trade account methods (read-only)."""
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_account(self, mock_get_broker, mock_account_data):
        """Test get_account method."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_account.return_value = mock_account_data
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        result = trade.get_account(broker='alpaca')
        
        mock_get_broker.assert_called_once_with('alpaca')
        mock_broker.get_account.assert_called_once()
        assert result['equity'] == 100000.00
        assert result['cash'] == 50000.00
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_account_different_brokers(self, mock_get_broker, mock_account_data):
        """Test get_account with different brokers."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_account.return_value = mock_account_data
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        
        # Test with different brokers
        for broker_name in ['alpaca', 'ib', 'robinhood']:
            trade.get_account(broker=broker_name)
            mock_get_broker.assert_called_with(broker_name)


class TestTradePositionMethods:
    """Tests for Trade position methods (read-only)."""
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_positions(self, mock_get_broker, mock_position_data):
        """Test get_positions method."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_positions.return_value = mock_position_data
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        result = trade.get_positions(broker='alpaca')
        
        mock_get_broker.assert_called_once_with('alpaca')
        mock_broker.get_positions.assert_called_once()
        assert len(result) == 2
        assert result[0]['symbol'] == 'AAPL'
        assert result[1]['symbol'] == 'GOOGL'
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_positions_empty(self, mock_get_broker):
        """Test get_positions with no positions."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_positions.return_value = []
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        result = trade.get_positions(broker='alpaca')
        
        assert result == []


class TestTradeOrderReadMethods:
    """Tests for Trade order read methods (read-only)."""
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_orders(self, mock_get_broker, mock_order_data):
        """Test get_orders method (read-only)."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_orders.return_value = mock_order_data
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        result = trade.get_orders(broker='alpaca')
        
        mock_broker.get_orders.assert_called_once_with(status=None, limit=100)
        assert len(result) == 2
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_orders_with_status(self, mock_get_broker, mock_order_data):
        """Test get_orders with status filter."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_orders.return_value = mock_order_data
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        result = trade.get_orders(broker='alpaca', status='filled', limit=50)
        
        mock_broker.get_orders.assert_called_once_with(status='filled', limit=50)
    
    @patch('tai.trade.Trade._get_broker')
    def test_get_order(self, mock_get_broker, mock_order_data):
        """Test get_order method (read-only)."""
        from tai.trade import Trade
        
        mock_broker = Mock()
        mock_broker.get_order.return_value = mock_order_data[0]
        mock_get_broker.return_value = mock_broker
        
        trade = Trade()
        result = trade.get_order(order_id='order-123', broker='alpaca')
        
        mock_broker.get_order.assert_called_once_with('order-123')
        assert result['id'] == 'order-123'


class TestTradeOrderWriteMethodsExcluded:
    """Verify order write methods exist but are not tested with real calls.
    
    IMPORTANT: submit_order and cancel_order are excluded from testing
    to avoid accidental real money transactions.
    """
    
    def test_submit_order_exists(self):
        """Test that submit_order method exists."""
        from tai.trade import Trade
        
        trade = Trade()
        
        assert hasattr(trade, 'submit_order')
        assert callable(trade.submit_order)
    
    def test_cancel_order_exists(self):
        """Test that cancel_order method exists."""
        from tai.trade import Trade
        
        trade = Trade()
        
        assert hasattr(trade, 'cancel_order')
        assert callable(trade.cancel_order)
    
    def test_submit_order_requires_broker(self):
        """Test submit_order requires broker parameter."""
        from tai.trade import Trade
        import inspect
        
        trade = Trade()
        sig = inspect.signature(trade.submit_order)
        
        # broker should be the first parameter
        params = list(sig.parameters.keys())
        assert 'broker' in params
    
    def test_cancel_order_requires_broker(self):
        """Test cancel_order requires broker parameter."""
        from tai.trade import Trade
        import inspect
        
        trade = Trade()
        sig = inspect.signature(trade.cancel_order)
        
        params = list(sig.parameters.keys())
        assert 'broker' in params


class TestTradeModuleExports:
    """Tests for trade module exports."""
    
    def test_trade_module_exports_class(self):
        """Test trade module exports Trade class."""
        from tai.trade import Trade
        
        assert Trade is not None
    
    def test_trade_module_exports_instance(self):
        """Test trade module exports trade instance."""
        from tai.trade import trade
        
        assert trade is not None
    
    def test_trade_all_exports(self):
        """Test __all__ exports."""
        from tai.trade import __all__
        
        assert 'Trade' in __all__
        assert 'trade' in __all__


class TestTradeSubmodules:
    """Tests for trade submodules (orders.py, portfolio.py)."""
    
    def test_orders_module_import(self):
        """Test orders module can be imported."""
        from tai.trade.orders import OrderHandler
        
        assert OrderHandler is not None
    
    def test_portfolio_module_import(self):
        """Test portfolio module can be imported."""
        from tai.trade.portfolio import PortfolioHandler
        
        assert PortfolioHandler is not None
    
    def test_order_handler_list_brokers(self):
        """Test OrderHandler list_brokers method."""
        from tai.trade.orders import OrderHandler
        
        brokers = OrderHandler.list_brokers()
        
        assert isinstance(brokers, list)
        assert 'polygon' not in brokers  # Data-only broker
    
    def test_portfolio_handler_list_brokers(self):
        """Test PortfolioHandler list_brokers method."""
        from tai.trade.portfolio import PortfolioHandler
        
        brokers = PortfolioHandler.list_brokers()
        
        assert isinstance(brokers, list)
        assert 'polygon' not in brokers  # Data-only broker
