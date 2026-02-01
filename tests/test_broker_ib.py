"""
Tests for tai.broker.ib module - Interactive Brokers implementation.

Note: Order-related functions (submit_order, cancel_order) are excluded
to avoid accidental real money transactions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime


class TestIBAuth:
    """Tests for IBAuth class."""
    
    def test_ib_auth_import(self):
        """Test IBAuth can be imported."""
        from tai.broker.ib import IBAuth
        
        assert IBAuth is not None
    
    def test_ib_auth_provider_name(self):
        """Test IBAuth provider_name property."""
        from tai.broker.ib import IBAuth
        
        auth = IBAuth()
        assert auth.provider_name == 'ib'
    
    def test_ib_auth_default_config(self, monkeypatch):
        """Test IBAuth uses default config when not set."""
        from tai.broker.ib import IBAuth
        
        # Clear environment variables
        monkeypatch.delenv('IB_HOST', raising=False)
        monkeypatch.delenv('IB_PORT', raising=False)
        monkeypatch.delenv('IB_CLIENT_ID', raising=False)
        
        auth = IBAuth()
        
        # Should use defaults
        assert auth._host in ['127.0.0.1', None, '']
        assert auth._port in [7497, None, '']
        assert auth._client_id in [1, None, '']


class TestIBBroker:
    """Tests for IB broker class (mocked)."""
    
    def test_ib_import(self):
        """Test IB can be imported."""
        from tai.broker.ib import IB
        
        assert IB is not None
    
    def test_ib_name(self):
        """Test IB name property."""
        from tai.broker.ib import IB
        
        with patch.object(IB, '__init__', lambda self: None):
            ib = IB()
            ib._auth = Mock()
            assert ib.name == 'ib'
    
    def test_ib_inherits_trading_broker(self):
        """Test IB inherits from TradingBroker."""
        from tai.broker.ib import IB
        from tai.broker.abc import TradingBroker
        
        assert issubclass(IB, TradingBroker)
    
    @patch('tai.broker.ib.broker.IBAuth')
    def test_ib_init(self, mock_auth):
        """Test IB initialization."""
        from tai.broker.ib import IB
        
        ib = IB()
        
        mock_auth.assert_called_once()
        assert ib._ib is None
    
    @patch('tai.broker.ib.broker.IBAuth')
    def test_ib_is_authenticated_false_not_connected(self, mock_auth):
        """Test IB is_authenticated returns False when not connected."""
        from tai.broker.ib import IB
        
        ib = IB()
        ib._ib = None
        
        assert ib.is_authenticated() is False
    
    @patch('tai.broker.ib.broker.IBAuth')
    def test_ib_is_authenticated_true(self, mock_auth):
        """Test IB is_authenticated returns True when connected."""
        from tai.broker.ib import IB
        
        ib = IB()
        mock_ib_client = Mock()
        mock_ib_client.isConnected.return_value = True
        ib._ib = mock_ib_client
        
        assert ib.is_authenticated() is True
    
    @patch('tai.broker.ib.broker.IBAuth')
    @patch('tai.broker.ib.broker.ib_insync')
    def test_ib_get_historical(self, mock_ib_insync, mock_auth):
        """Test IB get_historical method."""
        from tai.broker.ib import IB
        
        ib = IB()
        
        # Mock IB client and response
        mock_bar = Mock()
        mock_bar.date = datetime(2024, 1, 15, 12, 0, 0)
        mock_bar.open = 150.0
        mock_bar.high = 152.0
        mock_bar.low = 149.0
        mock_bar.close = 151.0
        mock_bar.volume = 1000000
        mock_bar.average = 150.5
        
        mock_client = Mock()
        mock_client.isConnected.return_value = True
        mock_client.reqHistoricalData.return_value = [mock_bar]
        ib._ib = mock_client
        
        mock_ib_insync.Stock.return_value = Mock()
        
        result = ib.get_historical('AAPL', '2024-01-01', '2024-01-31', '1D')
        
        assert isinstance(result, pd.DataFrame)
    
    @patch('tai.broker.ib.broker.IBAuth')
    @patch('tai.broker.ib.broker.ib_insync')
    def test_ib_get_quote(self, mock_ib_insync, mock_auth):
        """Test IB get_quote method."""
        from tai.broker.ib import IB
        
        ib = IB()
        
        # Mock IB client and ticker
        mock_ticker = Mock()
        mock_ticker.bid = 153.50
        mock_ticker.ask = 153.55
        mock_ticker.bidSize = 100
        mock_ticker.askSize = 200
        mock_ticker.time = datetime.now()
        
        mock_client = Mock()
        mock_client.isConnected.return_value = True
        mock_client.reqMktData.return_value = mock_ticker
        mock_client.ticker.return_value = mock_ticker
        ib._ib = mock_client
        
        mock_ib_insync.Stock.return_value = Mock()
        
        with patch.object(ib, '_get_client', return_value=mock_client):
            result = ib.get_quote('AAPL')
        
        assert result['symbol'] == 'AAPL'
    
    @patch('tai.broker.ib.broker.IBAuth')
    def test_ib_get_account(self, mock_auth):
        """Test IB get_account method."""
        from tai.broker.ib import IB
        
        ib = IB()
        
        # Mock account summary
        mock_account_value = Mock()
        mock_account_value.value = '100000.00'
        
        mock_client = Mock()
        mock_client.isConnected.return_value = True
        mock_client.accountSummary.return_value = [
            Mock(tag='NetLiquidation', value='100000.00'),
            Mock(tag='TotalCashValue', value='50000.00'),
            Mock(tag='BuyingPower', value='100000.00'),
            Mock(tag='GrossPositionValue', value='50000.00'),
        ]
        ib._ib = mock_client
        
        with patch.object(ib, '_get_client', return_value=mock_client):
            result = ib.get_account()
        
        assert 'equity' in result
    
    @patch('tai.broker.ib.broker.IBAuth')
    def test_ib_get_positions(self, mock_auth):
        """Test IB get_positions method."""
        from tai.broker.ib import IB
        
        ib = IB()
        
        # Mock positions
        mock_contract = Mock()
        mock_contract.symbol = 'AAPL'
        
        mock_position = Mock()
        mock_position.contract = mock_contract
        mock_position.position = 100
        mock_position.avgCost = 150.00
        mock_position.marketValue = 15400.00
        mock_position.unrealizedPNL = 400.00
        
        mock_client = Mock()
        mock_client.isConnected.return_value = True
        mock_client.positions.return_value = [mock_position]
        ib._ib = mock_client
        
        with patch.object(ib, '_get_client', return_value=mock_client):
            result = ib.get_positions()
        
        assert isinstance(result, list)
    
    @patch('tai.broker.ib.broker.IBAuth')
    def test_ib_get_orders(self, mock_auth):
        """Test IB get_orders method (read-only)."""
        from tai.broker.ib import IB
        
        ib = IB()
        
        # Mock open orders
        mock_contract = Mock()
        mock_contract.symbol = 'AAPL'
        
        mock_order = Mock()
        mock_order.orderId = 123
        mock_order.action = 'BUY'
        mock_order.totalQuantity = 100
        mock_order.orderType = 'LMT'
        
        mock_trade = Mock()
        mock_trade.order = mock_order
        mock_trade.contract = mock_contract
        mock_trade.orderStatus = Mock(status='Submitted')
        mock_trade.log = [Mock(time=datetime.now())]
        
        mock_client = Mock()
        mock_client.isConnected.return_value = True
        mock_client.openTrades.return_value = [mock_trade]
        ib._ib = mock_client
        
        with patch.object(ib, '_get_client', return_value=mock_client):
            result = ib.get_orders()
        
        assert isinstance(result, list)


class TestIBIntegration:
    """Integration tests for IB broker.
    
    Note: These tests require TWS or IB Gateway to be running.
    They are marked to skip by default as most environments
    won't have IB running.
    """
    
    @pytest.mark.skip(reason="Requires TWS/IB Gateway running")
    def test_ib_real_connection(self):
        """Test real IB connection."""
        from tai.broker.ib import IB
        
        ib = IB()
        assert ib.is_authenticated() is True
    
    @pytest.mark.skip(reason="Requires TWS/IB Gateway running")
    def test_ib_real_get_quote(self):
        """Test getting a real quote from IB."""
        from tai.broker.ib import IB
        
        ib = IB()
        quote = ib.get_quote('AAPL')
        
        assert 'symbol' in quote
        assert 'bid' in quote
    
    @pytest.mark.skip(reason="Requires TWS/IB Gateway running")
    def test_ib_real_get_account(self):
        """Test getting real account data from IB."""
        from tai.broker.ib import IB
        
        ib = IB()
        account = ib.get_account()
        
        assert 'equity' in account
    
    @pytest.mark.skip(reason="Requires TWS/IB Gateway running")
    def test_ib_real_get_positions(self):
        """Test getting real positions from IB."""
        from tai.broker.ib import IB
        
        ib = IB()
        positions = ib.get_positions()
        
        assert isinstance(positions, list)
