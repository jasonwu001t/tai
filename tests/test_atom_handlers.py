"""
Tests for tai.atom submodules - Handler classes for different data types.

Tests for MarketDataHandler, EconomicDataHandler, FundamentalDataHandler,
SocialDataHandler, and NewsDataHandler.
"""

import pytest
from unittest.mock import Mock, patch
import pandas as pd


class TestMarketDataHandler:
    """Tests for MarketDataHandler class."""
    
    def test_market_handler_import(self):
        """Test MarketDataHandler can be imported."""
        from tai.atom.market import MarketDataHandler
        
        assert MarketDataHandler is not None
    
    def test_market_handler_default_broker(self):
        """Test MarketDataHandler default broker."""
        from tai.atom.market import MarketDataHandler
        
        assert MarketDataHandler.DEFAULT_BROKER == 'alpaca'
    
    def test_market_handler_list_brokers(self):
        """Test MarketDataHandler list_brokers method."""
        from tai.atom.market import MarketDataHandler
        
        brokers = MarketDataHandler.list_brokers()
        
        assert isinstance(brokers, list)
    
    @patch('tai.atom.market.MarketDataHandler._get_broker')
    def test_market_handler_get_historical(self, mock_get_broker, mock_historical_data):
        """Test MarketDataHandler get_historical method."""
        from tai.atom.market import MarketDataHandler
        
        mock_broker = Mock()
        mock_broker.get_historical.return_value = mock_historical_data
        mock_get_broker.return_value = mock_broker
        
        result = MarketDataHandler.get_historical('AAPL', '2024-01-01', '2024-01-31')
        
        assert len(result) == 30
    
    @patch('tai.atom.market.MarketDataHandler._get_broker')
    def test_market_handler_get_quote(self, mock_get_broker, mock_quote_data):
        """Test MarketDataHandler get_quote method."""
        from tai.atom.market import MarketDataHandler
        
        mock_broker = Mock()
        mock_broker.get_quote.return_value = mock_quote_data
        mock_get_broker.return_value = mock_broker
        
        result = MarketDataHandler.get_quote('AAPL')
        
        assert result['symbol'] == 'AAPL'
    
    @patch('tai.atom.market.MarketDataHandler._get_broker')
    def test_market_handler_get_option_chain(self, mock_get_broker, mock_option_chain_data):
        """Test MarketDataHandler get_option_chain method."""
        from tai.atom.market import MarketDataHandler
        
        mock_broker = Mock()
        mock_broker.get_option_chain.return_value = mock_option_chain_data
        mock_get_broker.return_value = mock_broker
        
        result = MarketDataHandler.get_option_chain('AAPL', '2024-03-15')
        
        assert len(result) == 4


class TestEconomicDataHandler:
    """Tests for EconomicDataHandler class."""
    
    def test_economic_handler_import(self):
        """Test EconomicDataHandler can be imported."""
        from tai.atom.economic import EconomicDataHandler
        
        assert EconomicDataHandler is not None
    
    def test_economic_handler_default_provider(self):
        """Test EconomicDataHandler default provider."""
        from tai.atom.economic import EconomicDataHandler
        
        assert EconomicDataHandler.DEFAULT_PROVIDER == 'fred'
    
    def test_economic_handler_list_providers(self):
        """Test EconomicDataHandler list_providers method."""
        from tai.atom.economic import EconomicDataHandler
        
        providers = EconomicDataHandler.list_providers()
        
        assert isinstance(providers, list)
    
    @patch('tai.atom.economic.EconomicDataHandler._get_provider')
    def test_economic_handler_get_series(self, mock_get_provider, mock_economic_series):
        """Test EconomicDataHandler get_series method."""
        from tai.atom.economic import EconomicDataHandler
        
        mock_provider = Mock()
        mock_provider.get_series.return_value = mock_economic_series
        mock_get_provider.return_value = mock_provider
        
        result = EconomicDataHandler.get_series('gdp')
        
        assert len(result) == 24
    
    @patch('tai.atom.economic.EconomicDataHandler._get_provider')
    def test_economic_handler_get_latest(self, mock_get_provider, mock_economic_series):
        """Test EconomicDataHandler get_latest method."""
        from tai.atom.economic import EconomicDataHandler
        
        mock_provider = Mock()
        mock_provider.get_latest.return_value = mock_economic_series.iloc[-1]
        mock_get_provider.return_value = mock_provider
        
        result = EconomicDataHandler.get_latest('gdp')
        
        assert result == mock_economic_series.iloc[-1]


class TestFundamentalDataHandler:
    """Tests for FundamentalDataHandler class."""
    
    def test_fundamental_handler_import(self):
        """Test FundamentalDataHandler can be imported."""
        from tai.atom.fundamental import FundamentalDataHandler
        
        assert FundamentalDataHandler is not None
    
    def test_fundamental_handler_default_provider(self):
        """Test FundamentalDataHandler default provider."""
        from tai.atom.fundamental import FundamentalDataHandler
        
        assert FundamentalDataHandler.DEFAULT_PROVIDER == 'sec'
    
    def test_fundamental_handler_list_providers(self):
        """Test FundamentalDataHandler list_providers method."""
        from tai.atom.fundamental import FundamentalDataHandler
        
        providers = FundamentalDataHandler.list_providers()
        
        assert isinstance(providers, list)
    
    @patch('tai.atom.fundamental.FundamentalDataHandler._get_provider')
    def test_fundamental_handler_get_fundamentals(self, mock_get_provider, mock_fundamentals_data):
        """Test FundamentalDataHandler get_fundamentals method."""
        from tai.atom.fundamental import FundamentalDataHandler
        
        mock_provider = Mock()
        mock_provider.get_fundamentals.return_value = mock_fundamentals_data
        mock_get_provider.return_value = mock_provider
        
        result = FundamentalDataHandler.get_fundamentals('AAPL')
        
        assert result['symbol'] == 'AAPL'
    
    @patch('tai.atom.fundamental.FundamentalDataHandler._get_provider')
    def test_fundamental_handler_get_filings(self, mock_get_provider, mock_filings_data):
        """Test FundamentalDataHandler get_filings method."""
        from tai.atom.fundamental import FundamentalDataHandler
        
        mock_provider = Mock()
        mock_provider.get_filings.return_value = mock_filings_data
        mock_get_provider.return_value = mock_provider
        
        result = FundamentalDataHandler.get_filings('AAPL', '10-K')
        
        assert len(result) == 3


class TestSocialDataHandler:
    """Tests for SocialDataHandler class."""
    
    def test_social_handler_import(self):
        """Test SocialDataHandler can be imported."""
        from tai.atom.social import SocialDataHandler
        
        assert SocialDataHandler is not None
    
    def test_social_handler_default_provider(self):
        """Test SocialDataHandler default provider."""
        from tai.atom.social import SocialDataHandler
        
        assert SocialDataHandler.DEFAULT_PROVIDER == 'x'
    
    def test_social_handler_list_providers(self):
        """Test SocialDataHandler list_providers method."""
        from tai.atom.social import SocialDataHandler
        
        providers = SocialDataHandler.list_providers()
        
        assert isinstance(providers, list)
    
    @patch('tai.atom.social.SocialDataHandler._get_provider')
    def test_social_handler_get_mentions(self, mock_get_provider, mock_social_mentions):
        """Test SocialDataHandler get_mentions method."""
        from tai.atom.social import SocialDataHandler
        
        mock_provider = Mock()
        mock_provider.get_mentions.return_value = mock_social_mentions
        mock_get_provider.return_value = mock_provider
        
        result = SocialDataHandler.get_mentions('AAPL')
        
        assert len(result) == 3
    
    @patch('tai.atom.social.SocialDataHandler._get_provider')
    def test_social_handler_get_sentiment(self, mock_get_provider, mock_sentiment_data):
        """Test SocialDataHandler get_sentiment method."""
        from tai.atom.social import SocialDataHandler
        
        mock_provider = Mock()
        mock_provider.get_sentiment.return_value = mock_sentiment_data
        mock_get_provider.return_value = mock_provider
        
        result = SocialDataHandler.get_sentiment('AAPL')
        
        assert result['overall_sentiment'] == 0.65


class TestNewsDataHandler:
    """Tests for NewsDataHandler class."""
    
    def test_news_handler_import(self):
        """Test NewsDataHandler can be imported."""
        from tai.atom.news import NewsDataHandler
        
        assert NewsDataHandler is not None
    
    def test_news_handler_no_default_provider(self):
        """Test NewsDataHandler has no default provider (placeholder)."""
        from tai.atom.news import NewsDataHandler
        
        # News is a placeholder, so default provider is None
        assert NewsDataHandler.DEFAULT_PROVIDER is None
    
    def test_news_handler_list_providers(self):
        """Test NewsDataHandler list_providers method."""
        from tai.atom.news import NewsDataHandler
        
        providers = NewsDataHandler.list_providers()
        
        assert isinstance(providers, list)
        # Should be empty since it's a placeholder
        assert len(providers) == 0
    
    def test_news_handler_get_news_not_implemented(self):
        """Test NewsDataHandler get_news raises NotImplementedError."""
        from tai.atom.news import NewsDataHandler
        
        with pytest.raises(NotImplementedError):
            NewsDataHandler.get_news(symbol='AAPL')
    
    def test_news_handler_get_headlines_not_implemented(self):
        """Test NewsDataHandler get_headlines raises NotImplementedError."""
        from tai.atom.news import NewsDataHandler
        
        with pytest.raises(NotImplementedError):
            NewsDataHandler.get_headlines()
