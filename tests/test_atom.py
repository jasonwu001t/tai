"""
Tests for tai.atom module - Unified data entry point.

Comprehensive tests for the Atom class and all data methods.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime, timedelta, date


class TestAtomImport:
    """Tests for Atom imports."""
    
    def test_atom_import_from_tai(self):
        """Test atom can be imported from tai."""
        from tai import atom
        
        assert atom is not None
    
    def test_atom_import_class(self):
        """Test Atom class can be imported."""
        from tai.atom import Atom
        
        assert Atom is not None
    
    def test_atom_singleton(self):
        """Test atom is a singleton instance."""
        from tai import atom
        from tai.atom import atom as atom2
        
        assert atom is atom2


class TestAtomDefaults:
    """Tests for Atom default settings."""
    
    def test_default_broker(self):
        """Test default broker is alpaca."""
        from tai.atom import Atom
        
        assert Atom.DEFAULT_BROKER == 'alpaca'
    
    def test_default_economic(self):
        """Test default economic provider is fred."""
        from tai.atom import Atom
        
        assert Atom.DEFAULT_ECONOMIC == 'fred'
    
    def test_default_fundamental(self):
        """Test default fundamental provider is sec."""
        from tai.atom import Atom
        
        assert Atom.DEFAULT_FUNDAMENTAL == 'sec'
    
    def test_default_social(self):
        """Test default social provider is x."""
        from tai.atom import Atom
        
        assert Atom.DEFAULT_SOCIAL == 'x'


class TestAtomInit:
    """Tests for Atom initialization."""
    
    def test_atom_init(self):
        """Test Atom initialization."""
        from tai.atom import Atom
        
        atom = Atom()
        
        assert atom._broker_instances == {}
        assert atom._economic_instances == {}
        assert atom._fundamental_instances == {}
        assert atom._social_instances == {}
        assert atom._initialized is False


class TestAtomListMethods:
    """Tests for Atom list methods."""
    
    def test_list_brokers(self):
        """Test list_brokers method."""
        from tai.atom import Atom
        
        atom = Atom()
        brokers = atom.list_brokers()
        
        assert isinstance(brokers, list)
    
    def test_list_economic_providers(self):
        """Test list_economic_providers method."""
        from tai.atom import Atom
        
        atom = Atom()
        providers = atom.list_economic_providers()
        
        assert isinstance(providers, list)
    
    def test_list_fundamental_providers(self):
        """Test list_fundamental_providers method."""
        from tai.atom import Atom
        
        atom = Atom()
        providers = atom.list_fundamental_providers()
        
        assert isinstance(providers, list)
    
    def test_list_social_providers(self):
        """Test list_social_providers method."""
        from tai.atom import Atom
        
        atom = Atom()
        providers = atom.list_social_providers()
        
        assert isinstance(providers, list)


class TestAtomDateParsing:
    """Tests for date parsing helper."""
    
    def test_parse_date_string_iso(self):
        """Test parsing ISO format string."""
        from tai.atom import _parse_date
        
        assert _parse_date('2024-01-15') == '2024-01-15'
    
    def test_parse_date_string_slash(self):
        """Test parsing slash format string."""
        from tai.atom import _parse_date
        
        assert _parse_date('2024/01/15') == '2024-01-15'
    
    def test_parse_date_datetime(self):
        """Test parsing datetime object."""
        from tai.atom import _parse_date
        
        dt = datetime(2024, 1, 15, 10, 30)
        assert _parse_date(dt) == '2024-01-15'
    
    def test_parse_date_date(self):
        """Test parsing date object."""
        from tai.atom import _parse_date
        
        d = date(2024, 1, 15)
        assert _parse_date(d) == '2024-01-15'
    
    def test_parse_date_none(self):
        """Test parsing None."""
        from tai.atom import _parse_date
        
        assert _parse_date(None) is None
    
    def test_parse_date_invalid(self):
        """Test parsing invalid date raises error."""
        from tai.atom import _parse_date
        
        with pytest.raises(ValueError, match="Unable to parse date"):
            _parse_date('not-a-date')


class TestAtomMarketData:
    """Tests for Atom market data methods."""
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_historical_default_vendor(self, mock_get_broker, mock_historical_data):
        """Test get_historical uses default vendor."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = (mock_broker, 'alpaca')  # Returns tuple now
        
        atom = Atom()
        result = atom.get_historical('AAPL', start='2024-01-01', end='2024-01-31')
        
        mock_get_broker.assert_called_once_with(None)
        mock_broker.get_historical.assert_called_once()
        assert 'vendor' in result.columns
        assert result['vendor'].iloc[0] == 'alpaca'
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_historical_explicit_vendor(self, mock_get_broker, mock_historical_data):
        """Test get_historical with explicit vendor."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = (mock_broker, 'polygon')
        
        atom = Atom()
        result = atom.get_historical('AAPL', start='2024-01-01', end='2024-01-31', 
                                     vendor='polygon')
        
        mock_get_broker.assert_called_once_with('polygon')
        assert result['vendor'].iloc[0] == 'polygon'
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_historical_with_days(self, mock_get_broker, mock_historical_data):
        """Test get_historical with days parameter."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = (mock_broker, 'alpaca')
        
        atom = Atom()
        result = atom.get_historical('AAPL', days=30)
        
        # Should have computed start/end from days
        mock_broker.get_historical.assert_called_once()
        args = mock_broker.get_historical.call_args
        assert args[0][1] is not None  # start
        assert args[0][2] is not None  # end
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_historical_with_datetime_objects(self, mock_get_broker, mock_historical_data):
        """Test get_historical with datetime objects."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = (mock_broker, 'alpaca')
        
        atom = Atom()
        result = atom.get_historical(
            'AAPL', 
            start=datetime(2024, 1, 1), 
            end=datetime(2024, 1, 31)
        )
        
        args = mock_broker.get_historical.call_args
        assert args[0][1] == '2024-01-01'
        assert args[0][2] == '2024-01-31'
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_historical_with_date_objects(self, mock_get_broker, mock_historical_data):
        """Test get_historical with date objects."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = (mock_broker, 'alpaca')
        
        atom = Atom()
        result = atom.get_historical(
            'AAPL', 
            start=date(2024, 1, 1), 
            end=date(2024, 1, 31)
        )
        
        args = mock_broker.get_historical.call_args
        assert args[0][1] == '2024-01-01'
        assert args[0][2] == '2024-01-31'
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_historical_timeframes(self, mock_get_broker, mock_historical_data):
        """Test get_historical with different timeframes."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = (mock_broker, 'alpaca')
        
        atom = Atom()
        
        for timeframe in ['1Min', '5Min', '1H', '1D', '1W']:
            atom.get_historical('AAPL', start='2024-01-01', end='2024-01-31', 
                              timeframe=timeframe)
            
            args = mock_broker.get_historical.call_args
            assert args[0][3] == timeframe
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_quote(self, mock_get_broker, mock_quote_data):
        """Test get_quote method."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_quote.return_value = mock_quote_data.copy()
        mock_get_broker.return_value = (mock_broker, 'alpaca')
        
        atom = Atom()
        result = atom.get_quote('AAPL')
        
        mock_broker.get_quote.assert_called_once_with('AAPL')
        assert result['symbol'] == 'AAPL'
        assert result['bid'] == mock_quote_data['bid']
        assert result['vendor'] == 'alpaca'
    
    @patch('tai.atom.Atom._get_broker')
    def test_get_option_chain(self, mock_get_broker, mock_option_chain_data):
        """Test get_option_chain method."""
        from tai.atom import Atom
        
        mock_broker = Mock()
        mock_broker.get_option_chain.return_value = mock_option_chain_data.copy()
        mock_get_broker.return_value = (mock_broker, 'alpaca')
        
        atom = Atom()
        result = atom.get_option_chain('AAPL', expiration='2024-03-15')
        
        mock_broker.get_option_chain.assert_called_once_with('AAPL', '2024-03-15')
        assert len(result) == 4
        assert 'vendor' in result.columns


class TestAtomEconomicData:
    """Tests for Atom economic data methods."""
    
    @patch('tai.atom.Atom._get_economic')
    def test_get_economic_default_vendor(self, mock_get_economic, mock_economic_series):
        """Test get_economic uses default vendor."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_series.return_value = mock_economic_series
        mock_get_economic.return_value = (mock_provider, 'fred')
        
        atom = Atom()
        result = atom.get_economic('gdp')
        
        mock_get_economic.assert_called_once_with(None)
        mock_provider.get_series.assert_called_once()
        assert 'vendor' in result.columns
        assert result['vendor'].iloc[0] == 'fred'
    
    @patch('tai.atom.Atom._get_economic')
    def test_get_economic_explicit_vendor(self, mock_get_economic, mock_economic_series):
        """Test get_economic with explicit vendor."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_series.return_value = mock_economic_series
        mock_get_economic.return_value = (mock_provider, 'bls')
        
        atom = Atom()
        result = atom.get_economic('unemployment_rate', vendor='bls')
        
        mock_get_economic.assert_called_once_with('bls')
    
    @patch('tai.atom.Atom._get_economic')
    def test_get_economic_with_dates(self, mock_get_economic, mock_economic_series):
        """Test get_economic with date range."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_series.return_value = mock_economic_series
        mock_get_economic.return_value = (mock_provider, 'fred')
        
        atom = Atom()
        result = atom.get_economic('gdp', start='2023-01-01', end='2024-01-01')
        
        mock_provider.get_series.assert_called_once_with('gdp', '2023-01-01', '2024-01-01')


class TestAtomFundamentalData:
    """Tests for Atom fundamental data methods."""
    
    @patch('tai.atom.Atom._get_fundamental')
    def test_get_fundamentals(self, mock_get_fundamental, mock_fundamentals_data):
        """Test get_fundamentals method."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_fundamentals.return_value = mock_fundamentals_data.copy()
        mock_get_fundamental.return_value = (mock_provider, 'sec')
        
        atom = Atom()
        result = atom.get_fundamentals('AAPL')
        
        mock_provider.get_fundamentals.assert_called_once_with('AAPL')
        assert result['symbol'] == 'AAPL'
        assert result['vendor'] == 'sec'
    
    @patch('tai.atom.Atom._get_fundamental')
    def test_get_filings(self, mock_get_fundamental, mock_filings_data):
        """Test get_filings method."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_filings.return_value = [f.copy() for f in mock_filings_data]
        mock_get_fundamental.return_value = (mock_provider, 'sec')
        
        atom = Atom()
        result = atom.get_filings('AAPL', filing_type='10-K')
        
        mock_provider.get_filings.assert_called_once_with('AAPL', '10-K')
        assert len(result) == 3
        assert all(f['vendor'] == 'sec' for f in result)


class TestAtomSocialData:
    """Tests for Atom social data methods."""
    
    @patch('tai.atom.Atom._get_social')
    def test_get_social(self, mock_get_social, mock_social_mentions):
        """Test get_social method."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_mentions.return_value = mock_social_mentions.copy()
        mock_get_social.return_value = (mock_provider, 'x')
        
        atom = Atom()
        result = atom.get_social('AAPL', limit=50)
        
        mock_provider.get_mentions.assert_called_once_with('AAPL', 50)
        assert len(result) == 3
        assert 'vendor' in result.columns
    
    @patch('tai.atom.Atom._get_social')
    def test_get_sentiment(self, mock_get_social, mock_sentiment_data):
        """Test get_sentiment method."""
        from tai.atom import Atom
        
        mock_provider = Mock()
        mock_provider.get_sentiment.return_value = mock_sentiment_data.copy()
        mock_get_social.return_value = (mock_provider, 'x')
        
        atom = Atom()
        result = atom.get_sentiment('AAPL')
        
        mock_provider.get_sentiment.assert_called_once_with('AAPL')
        assert result['overall_sentiment'] == 0.65
        assert result['vendor'] == 'x'


class TestAtomErrorHandling:
    """Tests for Atom error handling."""
    
    def test_unknown_broker(self):
        """Test error handling for unknown broker."""
        from tai.atom import Atom
        
        atom = Atom()
        atom._initialized = True
        atom._broker_classes = {}
        
        with pytest.raises(ValueError, match="Unknown broker"):
            atom._get_broker('nonexistent')
    
    def test_unknown_economic_provider(self):
        """Test error handling for unknown economic provider."""
        from tai.atom import Atom
        
        atom = Atom()
        atom._initialized = True
        atom._economic_classes = {}
        
        with pytest.raises(ValueError, match="Unknown economic provider"):
            atom._get_economic('nonexistent')
    
    def test_unknown_fundamental_provider(self):
        """Test error handling for unknown fundamental provider."""
        from tai.atom import Atom
        
        atom = Atom()
        atom._initialized = True
        atom._fundamental_classes = {}
        
        with pytest.raises(ValueError, match="Unknown fundamental provider"):
            atom._get_fundamental('nonexistent')
    
    def test_unknown_social_provider(self):
        """Test error handling for unknown social provider."""
        from tai.atom import Atom
        
        atom = Atom()
        atom._initialized = True
        atom._social_classes = {}
        
        with pytest.raises(ValueError, match="Unknown social provider"):
            atom._get_social('nonexistent')


class TestAtomModuleExports:
    """Tests for atom module exports."""
    
    def test_atom_module_exports_class(self):
        """Test atom module exports Atom class."""
        from tai.atom import Atom
        
        assert Atom is not None
    
    def test_atom_module_exports_instance(self):
        """Test atom module exports atom instance."""
        from tai.atom import atom
        
        assert atom is not None
    
    def test_atom_module_exports_helpers(self):
        """Test atom module exports helper functions."""
        from tai.atom import _parse_date, _normalize_timestamp
        
        assert _parse_date is not None
        assert _normalize_timestamp is not None
    
    def test_atom_all_exports(self):
        """Test __all__ exports."""
        from tai.atom import __all__
        
        assert 'Atom' in __all__
        assert 'atom' in __all__


class TestAtomProperties:
    """Tests for Atom property accessors."""
    
    def test_default_broker_property(self):
        """Test default_broker property."""
        from tai.atom import Atom
        
        atom = Atom()
        assert atom.default_broker == 'alpaca'
    
    def test_default_economic_property(self):
        """Test default_economic property."""
        from tai.atom import Atom
        
        atom = Atom()
        assert atom.default_economic == 'fred'
    
    def test_default_fundamental_property(self):
        """Test default_fundamental property."""
        from tai.atom import Atom
        
        atom = Atom()
        assert atom.default_fundamental == 'sec'
    
    def test_default_social_property(self):
        """Test default_social property."""
        from tai.atom import Atom
        
        atom = Atom()
        assert atom.default_social == 'x'
