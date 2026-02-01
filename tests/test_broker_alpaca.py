"""
Tests for tai.broker.alpaca module - Alpaca broker implementation.

Note: Order-related functions (submit_order, cancel_order) are excluded
to avoid accidental real money transactions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime

from tests.conftest import skip_without_alpaca


class TestAlpacaAuth:
    """Tests for AlpacaAuth class."""
    
    def test_alpaca_auth_import(self):
        """Test AlpacaAuth can be imported."""
        from tai.broker.alpaca import AlpacaAuth
        
        assert AlpacaAuth is not None
    
    def test_alpaca_auth_provider_name(self):
        """Test AlpacaAuth provider_name property."""
        from tai.broker.alpaca import AlpacaAuth
        
        auth = AlpacaAuth()
        assert auth.provider_name == 'alpaca'
    
    @patch('alpaca.trading.client.TradingClient')
    def test_alpaca_auth_get_trade_client(self, mock_trading_client, monkeypatch):
        """Test AlpacaAuth get_trade_client method."""
        from tai.broker.alpaca import AlpacaAuth
        
        monkeypatch.setenv('ALPACA_API_KEY', 'test-key')
        monkeypatch.setenv('ALPACA_SECRET_KEY', 'test-secret')
        
        auth = AlpacaAuth()
        mock_trading_client.return_value = Mock()
        
        client = auth.get_trade_client()
        
        assert client is not None
        mock_trading_client.assert_called_once()
    
    @patch('alpaca.data.historical.stock.StockHistoricalDataClient')
    def test_alpaca_auth_get_stock_md_client(self, mock_md_client, monkeypatch):
        """Test AlpacaAuth get_stock_md_client method."""
        from tai.broker.alpaca import AlpacaAuth
        
        monkeypatch.setenv('ALPACA_API_KEY', 'test-key')
        monkeypatch.setenv('ALPACA_SECRET_KEY', 'test-secret')
        
        auth = AlpacaAuth()
        mock_md_client.return_value = Mock()
        
        client = auth.get_stock_md_client()
        
        assert client is not None


class TestAlpacaBroker:
    """Tests for Alpaca broker class (mocked)."""
    
    def test_alpaca_import(self):
        """Test Alpaca can be imported."""
        from tai.broker.alpaca import Alpaca
        
        assert Alpaca is not None
    
    def test_alpaca_name(self):
        """Test Alpaca name property."""
        from tai.broker.alpaca import Alpaca
        
        with patch.object(Alpaca, '__init__', lambda self: None):
            alpaca = Alpaca()
            alpaca._auth = Mock()
            assert alpaca.name == 'alpaca'
    
    def test_alpaca_inherits_trading_broker(self):
        """Test Alpaca inherits from TradingBroker."""
        from tai.broker.alpaca import Alpaca
        from tai.broker.abc import TradingBroker
        
        assert issubclass(Alpaca, TradingBroker)
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_init(self, mock_auth):
        """Test Alpaca initialization."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        mock_auth.assert_called_once()
        assert alpaca._trade_client is None
        assert alpaca._stock_md_client is None
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_is_authenticated_true(self, mock_auth):
        """Test Alpaca is_authenticated returns True when authenticated."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        alpaca._trade_client = Mock()
        
        # Mock the _get_trade_client to succeed
        with patch.object(alpaca, '_get_trade_client', return_value=Mock()):
            assert alpaca.is_authenticated() is True
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_is_authenticated_false(self, mock_auth):
        """Test Alpaca is_authenticated returns False when not authenticated."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock the _get_trade_client to raise exception
        with patch.object(alpaca, '_get_trade_client', side_effect=Exception("Auth failed")):
            assert alpaca.is_authenticated() is False
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_get_historical(self, mock_auth, mock_historical_data):
        """Test Alpaca get_historical method."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock the market data client response
        mock_response = Mock()
        mock_response.df = mock_historical_data.set_index(['symbol', 'timestamp'])
        
        mock_md_client = Mock()
        mock_md_client.get_stock_bars.return_value = mock_response
        
        with patch.object(alpaca, '_get_stock_md_client', return_value=mock_md_client):
            with patch('alpaca.data.requests.StockBarsRequest'):
                result = alpaca.get_historical('AAPL', '2024-01-01', '2024-01-31', '1D')
        
        assert mock_md_client.get_stock_bars.called
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_get_quote(self, mock_auth, mock_quote_data):
        """Test Alpaca get_quote method."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock quote response
        mock_quote = Mock()
        mock_quote.bid_price = mock_quote_data['bid']
        mock_quote.ask_price = mock_quote_data['ask']
        mock_quote.bid_size = mock_quote_data['bid_size']
        mock_quote.ask_size = mock_quote_data['ask_size']
        mock_quote.timestamp = mock_quote_data['timestamp']
        
        mock_md_client = Mock()
        mock_md_client.get_stock_latest_quote.return_value = {'AAPL': mock_quote}
        
        with patch.object(alpaca, '_get_stock_md_client', return_value=mock_md_client):
            with patch('alpaca.data.requests.StockLatestQuoteRequest'):
                result = alpaca.get_quote('AAPL')
        
        assert result['symbol'] == 'AAPL'
        assert result['bid'] == mock_quote_data['bid']
        assert result['ask'] == mock_quote_data['ask']
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_get_option_chain(self, mock_auth, mock_option_chain_data):
        """Test Alpaca get_option_chain method."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock option chain response
        mock_option = Mock()
        mock_option.implied_volatility = 0.25
        mock_greeks = Mock()
        mock_greeks.delta = 0.65
        mock_greeks.gamma = 0.05
        mock_greeks.theta = -0.05
        mock_greeks.vega = 0.15
        mock_option.greeks = mock_greeks
        mock_quote = Mock()
        mock_quote.bid_price = 5.50
        mock_quote.ask_price = 5.60
        mock_option.latest_quote = mock_quote
        
        mock_option_client = Mock()
        mock_option_client.get_option_chain.return_value = {'AAPL240315C00150000': mock_option}
        
        with patch.object(alpaca, '_get_option_md_client', return_value=mock_option_client):
            with patch('alpaca.data.requests.OptionChainRequest'):
                result = alpaca.get_option_chain('AAPL', '2024-03-15')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) > 0
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_get_account(self, mock_auth, mock_account_data):
        """Test Alpaca get_account method."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock account response
        mock_account = Mock()
        mock_account.equity = str(mock_account_data['equity'])
        mock_account.cash = str(mock_account_data['cash'])
        mock_account.buying_power = str(mock_account_data['buying_power'])
        mock_account.portfolio_value = str(mock_account_data['portfolio_value'])
        
        mock_trade_client = Mock()
        mock_trade_client.get_account.return_value = mock_account
        
        with patch.object(alpaca, '_get_trade_client', return_value=mock_trade_client):
            result = alpaca.get_account()
        
        assert result['equity'] == mock_account_data['equity']
        assert result['cash'] == mock_account_data['cash']
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_get_positions(self, mock_auth, mock_position_data):
        """Test Alpaca get_positions method."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock positions response
        mock_positions = []
        for pos in mock_position_data:
            mock_pos = Mock()
            mock_pos.symbol = pos['symbol']
            mock_pos.qty = str(pos['qty'])
            mock_pos.avg_entry_price = str(pos['avg_entry_price'])
            mock_pos.market_value = str(pos['market_value'])
            mock_pos.unrealized_pl = str(pos['unrealized_pl'])
            mock_pos.unrealized_plpc = str(pos['unrealized_pl_pct'] / 100)
            mock_positions.append(mock_pos)
        
        mock_trade_client = Mock()
        mock_trade_client.get_all_positions.return_value = mock_positions
        
        with patch.object(alpaca, '_get_trade_client', return_value=mock_trade_client):
            result = alpaca.get_positions()
        
        assert len(result) == 2
        assert result[0]['symbol'] == 'AAPL'
        assert result[1]['symbol'] == 'GOOGL'
    
    @patch('tai.broker.alpaca.broker.AlpacaAuth')
    def test_alpaca_get_orders(self, mock_auth, mock_order_data):
        """Test Alpaca get_orders method (read-only)."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Mock orders response
        mock_orders = []
        for order in mock_order_data:
            mock_order = Mock()
            mock_order.id = order['id']
            mock_order.symbol = order['symbol']
            mock_order.side = Mock(value=order['side'])
            mock_order.qty = str(order['qty'])
            mock_order.type = Mock(value=order['type'])
            mock_order.status = Mock(value=order['status'])
            mock_order.submitted_at = order['submitted_at']
            mock_orders.append(mock_order)
        
        mock_trade_client = Mock()
        mock_trade_client.get_orders.return_value = mock_orders
        
        with patch.object(alpaca, '_get_trade_client', return_value=mock_trade_client):
            with patch('alpaca.trading.requests.GetOrdersRequest'):
                result = alpaca.get_orders()
        
        assert len(result) == 2
        assert result[0]['id'] == 'order-123'


# ============ INTEGRATION TESTS (requires real credentials) ============

@skip_without_alpaca
class TestAlpacaIntegration:
    """Integration tests for Alpaca broker (requires real credentials).
    
    These tests are skipped if ALPACA_API_KEY and ALPACA_SECRET_KEY
    are not set to real values.
    """
    
    def test_alpaca_real_authentication(self):
        """Test real Alpaca authentication."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        assert alpaca.is_authenticated() is True
    
    def test_alpaca_real_get_quote(self):
        """Test getting a real quote from Alpaca."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        quote = alpaca.get_quote('AAPL')
        
        assert 'symbol' in quote
        assert 'bid' in quote
        assert 'ask' in quote
        assert quote['symbol'] == 'AAPL'
    
    def test_alpaca_real_get_historical(self):
        """Test getting real historical data from Alpaca."""
        from tai.broker.alpaca import Alpaca
        from datetime import datetime, timedelta
        
        alpaca = Alpaca()
        
        end = datetime.now()
        start = end - timedelta(days=7)
        
        hist = alpaca.get_historical(
            'AAPL',
            start.strftime('%Y-%m-%d'),
            end.strftime('%Y-%m-%d'),
            '1D'
        )
        
        assert isinstance(hist, pd.DataFrame)
        assert len(hist) > 0
        assert 'close' in hist.columns
    
    def test_alpaca_real_get_account(self):
        """Test getting real account data from Alpaca."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        account = alpaca.get_account()
        
        assert 'equity' in account
        assert 'cash' in account
        assert 'buying_power' in account
    
    def test_alpaca_real_get_positions(self):
        """Test getting real positions from Alpaca."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        positions = alpaca.get_positions()
        
        assert isinstance(positions, list)
        # Positions list may be empty
    
    def test_alpaca_real_get_orders(self):
        """Test getting real orders from Alpaca (read-only)."""
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        orders = alpaca.get_orders(status='all', limit=10)
        
        assert isinstance(orders, list)
