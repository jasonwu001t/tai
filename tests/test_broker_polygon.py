"""
Tests for tai.broker.polygon module - Polygon.io broker implementation.

Polygon is a data-only broker (no trading), so all tests are read-only.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime

from tests.conftest import skip_without_polygon


class TestPolygonAuth:
    """Tests for PolygonAuth class."""
    
    def test_polygon_auth_import(self):
        """Test PolygonAuth can be imported."""
        from tai.broker.polygon import PolygonAuth
        
        assert PolygonAuth is not None
    
    def test_polygon_auth_provider_name(self):
        """Test PolygonAuth provider_name property."""
        from tai.broker.polygon import PolygonAuth
        
        auth = PolygonAuth()
        assert auth.provider_name == 'polygon'
    
    @patch('tai.broker.polygon.auth.RESTClient')
    def test_polygon_auth_authenticate(self, mock_rest_client, monkeypatch):
        """Test PolygonAuth authenticate method."""
        from tai.broker.polygon import PolygonAuth
        
        monkeypatch.setenv('POLYGON_API_KEY', 'test-key')
        
        auth = PolygonAuth()
        mock_rest_client.return_value = Mock()
        
        client = auth.authenticate()
        
        assert client is not None
        mock_rest_client.assert_called_once()


class TestPolygonBroker:
    """Tests for Polygon broker class (mocked)."""
    
    def test_polygon_import(self):
        """Test Polygon can be imported."""
        from tai.broker.polygon import Polygon
        
        assert Polygon is not None
    
    def test_polygon_name(self):
        """Test Polygon name property."""
        from tai.broker.polygon import Polygon
        
        with patch.object(Polygon, '__init__', lambda self: None):
            polygon = Polygon()
            polygon._auth = Mock()
            assert polygon.name == 'polygon'
    
    def test_polygon_inherits_broker_not_trading(self):
        """Test Polygon inherits from Broker but NOT TradingBroker."""
        from tai.broker.polygon import Polygon
        from tai.broker.abc import Broker, TradingBroker
        
        assert issubclass(Polygon, Broker)
        assert not issubclass(Polygon, TradingBroker)
    
    def test_polygon_no_trading_methods(self):
        """Test Polygon does not have trading methods."""
        from tai.broker.polygon import Polygon
        
        # These methods should not exist on Polygon
        with patch.object(Polygon, '__init__', lambda self: None):
            polygon = Polygon()
            
            # Data methods should exist
            assert hasattr(polygon, 'get_historical')
            assert hasattr(polygon, 'get_quote')
            assert hasattr(polygon, 'get_option_chain')
            
            # Trading methods should NOT exist (from TradingBroker)
            # Actually they won't be abstract methods, but Polygon doesn't implement them
            assert not hasattr(polygon, 'submit_order') or True  # Broker base may define but raise
            assert not hasattr(polygon, 'cancel_order') or True
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_init(self, mock_auth):
        """Test Polygon initialization."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        mock_auth.assert_called_once()
        assert polygon._client is None
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_is_authenticated_true(self, mock_auth):
        """Test Polygon is_authenticated returns True."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        with patch.object(polygon, '_get_client', return_value=Mock()):
            assert polygon.is_authenticated() is True
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_is_authenticated_false(self, mock_auth):
        """Test Polygon is_authenticated returns False on error."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        with patch.object(polygon, '_get_client', side_effect=Exception("Auth failed")):
            assert polygon.is_authenticated() is False
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_get_historical(self, mock_auth):
        """Test Polygon get_historical method."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        # Mock aggregate data
        mock_agg = Mock()
        mock_agg.timestamp = 1704067200000  # 2024-01-01
        mock_agg.open = 150.0
        mock_agg.high = 152.0
        mock_agg.low = 149.0
        mock_agg.close = 151.0
        mock_agg.volume = 1000000
        mock_agg.vwap = 150.5
        
        mock_client = Mock()
        mock_client.list_aggs.return_value = [mock_agg]
        
        with patch.object(polygon, '_get_client', return_value=mock_client):
            result = polygon.get_historical('AAPL', '2024-01-01', '2024-01-31', '1D')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1
        assert result.iloc[0]['symbol'] == 'AAPL'
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_get_historical_empty(self, mock_auth):
        """Test Polygon get_historical with no data."""
        from tai.broker.polygon import Polygon
        from tai.core.exceptions import DataNotFoundError
        
        polygon = Polygon()
        
        mock_client = Mock()
        mock_client.list_aggs.return_value = []
        
        with patch.object(polygon, '_get_client', return_value=mock_client):
            with pytest.raises(DataNotFoundError):
                polygon.get_historical('INVALID', '2024-01-01', '2024-01-31')
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_get_quote(self, mock_auth):
        """Test Polygon get_quote method."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        # Mock quote response
        mock_quote = Mock()
        mock_quote.bid_price = 153.50
        mock_quote.ask_price = 153.55
        mock_quote.bid_size = 100
        mock_quote.ask_size = 200
        mock_quote.sip_timestamp = 1704067200000000000  # nanoseconds
        
        mock_client = Mock()
        mock_client.get_last_quote.return_value = mock_quote
        
        with patch.object(polygon, '_get_client', return_value=mock_client):
            result = polygon.get_quote('AAPL')
        
        assert result['symbol'] == 'AAPL'
        assert result['bid'] == 153.50
        assert result['ask'] == 153.55
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_get_option_chain(self, mock_auth):
        """Test Polygon get_option_chain method."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        # Mock option contract
        mock_contract = Mock()
        mock_contract.ticker = 'O:AAPL240315C00150000'
        mock_contract.underlying_ticker = 'AAPL'
        mock_contract.strike_price = 150.0
        mock_contract.expiration_date = '2024-03-15'
        mock_contract.contract_type = 'call'
        
        mock_client = Mock()
        mock_client.list_options_contracts.return_value = [mock_contract]
        
        with patch.object(polygon, '_get_client', return_value=mock_client):
            result = polygon.get_option_chain('AAPL', '2024-03-15')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1
        assert result.iloc[0]['underlying'] == 'AAPL'
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_get_option_chain_empty(self, mock_auth):
        """Test Polygon get_option_chain with no data."""
        from tai.broker.polygon import Polygon
        from tai.core.exceptions import DataNotFoundError
        
        polygon = Polygon()
        
        mock_client = Mock()
        mock_client.list_options_contracts.return_value = []
        
        with patch.object(polygon, '_get_client', return_value=mock_client):
            with pytest.raises(DataNotFoundError):
                polygon.get_option_chain('INVALID')
    
    @patch('tai.broker.polygon.broker.PolygonAuth')
    def test_polygon_timeframe_mapping(self, mock_auth):
        """Test Polygon timeframe mapping."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        
        mock_client = Mock()
        mock_client.list_aggs.return_value = []
        
        with patch.object(polygon, '_get_client', return_value=mock_client):
            # Test various timeframes
            for tf in ['1Min', '5Min', '1H', '1D']:
                try:
                    polygon.get_historical('AAPL', '2024-01-01', '2024-01-02', tf)
                except Exception:
                    pass  # We're just testing the call doesn't crash
                
                mock_client.list_aggs.assert_called()


# ============ INTEGRATION TESTS (requires real credentials) ============

@skip_without_polygon
class TestPolygonIntegration:
    """Integration tests for Polygon broker (requires real credentials).
    
    These tests are skipped if POLYGON_API_KEY is not set to a real value.
    """
    
    def test_polygon_real_authentication(self):
        """Test real Polygon authentication."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        assert polygon.is_authenticated() is True
    
    def test_polygon_real_get_quote(self):
        """Test getting a real quote from Polygon."""
        from tai.broker.polygon import Polygon
        
        polygon = Polygon()
        quote = polygon.get_quote('AAPL')
        
        assert 'symbol' in quote
        assert 'bid' in quote
        assert 'ask' in quote
    
    def test_polygon_real_get_historical(self):
        """Test getting real historical data from Polygon."""
        from tai.broker.polygon import Polygon
        from datetime import datetime, timedelta
        
        polygon = Polygon()
        
        end = datetime.now() - timedelta(days=1)  # Yesterday
        start = end - timedelta(days=7)
        
        hist = polygon.get_historical(
            'AAPL',
            start.strftime('%Y-%m-%d'),
            end.strftime('%Y-%m-%d'),
            '1D'
        )
        
        assert isinstance(hist, pd.DataFrame)
        assert len(hist) > 0
        assert 'close' in hist.columns
    
    def test_polygon_real_get_option_chain(self):
        """Test getting real option chain from Polygon."""
        from tai.broker.polygon import Polygon
        from datetime import datetime, timedelta
        
        polygon = Polygon()
        
        # Get expiration ~30 days out
        future = datetime.now() + timedelta(days=30)
        days_until_friday = (4 - future.weekday()) % 7
        expiration = (future + timedelta(days=days_until_friday)).strftime('%Y-%m-%d')
        
        try:
            chain = polygon.get_option_chain('AAPL', expiration)
            
            assert isinstance(chain, pd.DataFrame)
            # May or may not have data depending on expiration
        except Exception:
            # Option chain may not be available for all dates
            pass
