"""
Tests for tai.broker.robinhood module - Robinhood broker implementation.

Note: Order-related functions (submit_order, cancel_order) are excluded
to avoid accidental real money transactions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime

from tests.conftest import skip_without_robinhood


class TestRobinhoodAuth:
    """Tests for RobinhoodAuth class."""
    
    def test_robinhood_auth_import(self):
        """Test RobinhoodAuth can be imported."""
        from tai.broker.robinhood import RobinhoodAuth
        
        assert RobinhoodAuth is not None
    
    def test_robinhood_auth_provider_name(self):
        """Test RobinhoodAuth provider_name property."""
        from tai.broker.robinhood import RobinhoodAuth
        
        auth = RobinhoodAuth()
        assert auth.provider_name == 'robinhood'


class TestRobinhoodBroker:
    """Tests for Robinhood broker class (mocked)."""
    
    def test_robinhood_import(self):
        """Test Robinhood can be imported."""
        from tai.broker.robinhood import Robinhood
        
        assert Robinhood is not None
    
    def test_robinhood_name(self):
        """Test Robinhood name property."""
        from tai.broker.robinhood import Robinhood
        
        with patch.object(Robinhood, '__init__', lambda self: None):
            rh = Robinhood()
            rh._auth = Mock()
            assert rh.name == 'robinhood'
    
    def test_robinhood_inherits_trading_broker(self):
        """Test Robinhood inherits from TradingBroker."""
        from tai.broker.robinhood import Robinhood
        from tai.broker.abc import TradingBroker
        
        assert issubclass(Robinhood, TradingBroker)
    
    @patch('tai.broker.robinhood.broker.RobinhoodAuth')
    def test_robinhood_init(self, mock_auth):
        """Test Robinhood initialization."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        
        mock_auth.assert_called_once()
        assert rh._authenticated is False
    
    @patch('tai.broker.robinhood.broker.RobinhoodAuth')
    @patch('tai.broker.robinhood.broker.robin_stocks')
    def test_robinhood_get_historical(self, mock_rs, mock_auth):
        """Test Robinhood get_historical method."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        rh._authenticated = True
        
        # Mock historical data response
        mock_rs.robinhood.stocks.get_stock_historicals.return_value = [
            {
                'begins_at': '2024-01-01T00:00:00Z',
                'open_price': '150.00',
                'high_price': '152.00',
                'low_price': '149.00',
                'close_price': '151.00',
                'volume': '1000000',
            }
        ]
        
        result = rh.get_historical('AAPL', '2024-01-01', '2024-01-31', '1D')
        
        assert isinstance(result, pd.DataFrame)
        mock_rs.robinhood.stocks.get_stock_historicals.assert_called()
    
    @patch('tai.broker.robinhood.broker.RobinhoodAuth')
    @patch('tai.broker.robinhood.broker.robin_stocks')
    def test_robinhood_get_quote(self, mock_rs, mock_auth):
        """Test Robinhood get_quote method."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        rh._authenticated = True
        
        # Mock quote response
        mock_rs.robinhood.stocks.get_latest_price.return_value = ['153.50']
        mock_rs.robinhood.stocks.get_quotes.return_value = [{
            'symbol': 'AAPL',
            'bid_price': '153.50',
            'ask_price': '153.55',
            'bid_size': '100',
            'ask_size': '200',
            'updated_at': '2024-01-15T12:00:00Z',
        }]
        
        result = rh.get_quote('AAPL')
        
        assert result['symbol'] == 'AAPL'
    
    @patch('tai.broker.robinhood.broker.RobinhoodAuth')
    @patch('tai.broker.robinhood.broker.robin_stocks')
    def test_robinhood_get_account(self, mock_rs, mock_auth):
        """Test Robinhood get_account method."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        rh._authenticated = True
        
        # Mock account response
        mock_rs.robinhood.profiles.load_portfolio_profile.return_value = {
            'equity': '100000.00',
            'extended_hours_equity': '100050.00',
        }
        mock_rs.robinhood.account.load_phoenix_account.return_value = {
            'account_buying_power': {'amount': '50000.00'},
            'uninvested_cash': {'amount': '25000.00'},
        }
        
        result = rh.get_account()
        
        assert 'equity' in result
        assert 'buying_power' in result
    
    @patch('tai.broker.robinhood.broker.RobinhoodAuth')
    @patch('tai.broker.robinhood.broker.robin_stocks')
    def test_robinhood_get_positions(self, mock_rs, mock_auth):
        """Test Robinhood get_positions method."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        rh._authenticated = True
        
        # Mock positions response
        mock_rs.robinhood.account.get_open_stock_positions.return_value = [
            {
                'symbol': 'AAPL',
                'quantity': '100.0000',
                'average_buy_price': '150.00',
            }
        ]
        mock_rs.robinhood.stocks.get_latest_price.return_value = ['154.00']
        
        result = rh.get_positions()
        
        assert isinstance(result, list)
    
    @patch('tai.broker.robinhood.broker.RobinhoodAuth')
    @patch('tai.broker.robinhood.broker.robin_stocks')
    def test_robinhood_get_orders(self, mock_rs, mock_auth):
        """Test Robinhood get_orders method (read-only)."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        rh._authenticated = True
        
        # Mock orders response
        mock_rs.robinhood.orders.get_all_stock_orders.return_value = [
            {
                'id': 'order-123',
                'symbol': 'AAPL',
                'side': 'buy',
                'quantity': '100.0000',
                'type': 'limit',
                'state': 'filled',
                'created_at': '2024-01-15T12:00:00Z',
            }
        ]
        
        result = rh.get_orders()
        
        assert isinstance(result, list)


# ============ INTEGRATION TESTS (requires real credentials) ============

@skip_without_robinhood
class TestRobinhoodIntegration:
    """Integration tests for Robinhood broker (requires real credentials).
    
    These tests are skipped if ROBINHOOD_USERNAME and ROBINHOOD_PASSWORD
    are not set to real values.
    
    WARNING: These tests will actually authenticate with Robinhood.
    Make sure to use a test account or be aware of the implications.
    """
    
    def test_robinhood_real_authentication(self):
        """Test real Robinhood authentication."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        assert rh.is_authenticated() is True
    
    def test_robinhood_real_get_quote(self):
        """Test getting a real quote from Robinhood."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        quote = rh.get_quote('AAPL')
        
        assert 'symbol' in quote
    
    def test_robinhood_real_get_account(self):
        """Test getting real account data from Robinhood."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        account = rh.get_account()
        
        assert 'equity' in account
    
    def test_robinhood_real_get_positions(self):
        """Test getting real positions from Robinhood."""
        from tai.broker.robinhood import Robinhood
        
        rh = Robinhood()
        positions = rh.get_positions()
        
        assert isinstance(positions, list)
