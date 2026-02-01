"""
Pytest configuration and shared fixtures for tai tests.

This module provides fixtures that can be used across all test files.
Fixtures are automatically discovered by pytest.
"""

import pytest
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
import pandas as pd


# ============ ENVIRONMENT SETUP ============

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Set up test environment variables if not already set."""
    # These are placeholder values for testing
    # Real tests should use mocking or have actual credentials
    test_env_vars = {
        'ALPACA_API_KEY': os.getenv('ALPACA_API_KEY', 'test-api-key'),
        'ALPACA_SECRET_KEY': os.getenv('ALPACA_SECRET_KEY', 'test-secret-key'),
        'POLYGON_API_KEY': os.getenv('POLYGON_API_KEY', 'test-polygon-key'),
        'FRED_API_KEY': os.getenv('FRED_API_KEY', 'test-fred-key'),
        'ROBINHOOD_USERNAME': os.getenv('ROBINHOOD_USERNAME', 'test-user'),
        'ROBINHOOD_PASSWORD': os.getenv('ROBINHOOD_PASSWORD', 'test-pass'),
    }
    
    for key, value in test_env_vars.items():
        if key not in os.environ:
            os.environ[key] = value
    
    yield
    
    # Cleanup if needed


# ============ SAMPLE DATA FIXTURES ============

@pytest.fixture
def sample_symbol():
    """Sample stock symbol for testing."""
    return "AAPL"


@pytest.fixture
def sample_symbols():
    """Multiple stock symbols for testing."""
    return ["AAPL", "GOOGL", "MSFT", "TSLA"]


@pytest.fixture
def sample_date_range():
    """Sample date range for testing."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    return {
        "start": start_date.strftime('%Y-%m-%d'),
        "end": end_date.strftime('%Y-%m-%d')
    }


@pytest.fixture
def sample_expiration():
    """Sample option expiration date."""
    future_date = datetime.now() + timedelta(days=30)
    # Round to next Friday
    days_until_friday = (4 - future_date.weekday()) % 7
    expiration = future_date + timedelta(days=days_until_friday)
    return expiration.strftime('%Y-%m-%d')


# ============ MOCK DATA FIXTURES ============

@pytest.fixture
def mock_historical_data():
    """Mock historical OHLCV data."""
    dates = pd.date_range('2024-01-01', periods=30, freq='D')
    return pd.DataFrame({
        'symbol': ['AAPL'] * 30,
        'timestamp': dates,
        'open': [150.0 + i * 0.5 for i in range(30)],
        'high': [152.0 + i * 0.5 for i in range(30)],
        'low': [149.0 + i * 0.5 for i in range(30)],
        'close': [151.0 + i * 0.5 for i in range(30)],
        'volume': [1000000 + i * 10000 for i in range(30)],
        'vwap': [150.5 + i * 0.5 for i in range(30)],
    })


@pytest.fixture
def mock_quote_data():
    """Mock quote data."""
    return {
        'symbol': 'AAPL',
        'bid': 153.50,
        'ask': 153.55,
        'bid_size': 100,
        'ask_size': 200,
        'timestamp': datetime.now(),
    }


@pytest.fixture
def mock_option_chain_data():
    """Mock option chain data."""
    return pd.DataFrame({
        'symbol': ['AAPL240315C00150000', 'AAPL240315C00155000', 
                   'AAPL240315P00150000', 'AAPL240315P00145000'],
        'underlying': ['AAPL'] * 4,
        'strike': [150.0, 155.0, 150.0, 145.0],
        'expiration': ['2024-03-15'] * 4,
        'type': ['call', 'call', 'put', 'put'],
        'bid': [5.50, 2.30, 1.20, 0.80],
        'ask': [5.60, 2.40, 1.25, 0.85],
        'implied_volatility': [0.25, 0.27, 0.24, 0.26],
        'delta': [0.65, 0.45, -0.35, -0.25],
        'gamma': [0.05, 0.06, 0.05, 0.04],
        'theta': [-0.05, -0.04, -0.03, -0.02],
        'vega': [0.15, 0.14, 0.15, 0.13],
    })


@pytest.fixture
def mock_account_data():
    """Mock account data."""
    return {
        'equity': 100000.00,
        'cash': 50000.00,
        'buying_power': 100000.00,
        'portfolio_value': 100000.00,
    }


@pytest.fixture
def mock_position_data():
    """Mock position data."""
    return [
        {
            'symbol': 'AAPL',
            'qty': 100.0,
            'avg_entry_price': 150.00,
            'market_value': 15400.00,
            'unrealized_pl': 400.00,
            'unrealized_pl_pct': 2.67,
        },
        {
            'symbol': 'GOOGL',
            'qty': 50.0,
            'avg_entry_price': 140.00,
            'market_value': 7200.00,
            'unrealized_pl': 200.00,
            'unrealized_pl_pct': 2.86,
        },
    ]


@pytest.fixture
def mock_order_data():
    """Mock order data (for read-only operations)."""
    return [
        {
            'id': 'order-123',
            'symbol': 'AAPL',
            'side': 'buy',
            'qty': 100.0,
            'type': 'limit',
            'status': 'filled',
            'filled_qty': 100.0,
            'filled_avg_price': 150.50,
            'submitted_at': datetime.now() - timedelta(hours=2),
        },
        {
            'id': 'order-456',
            'symbol': 'GOOGL',
            'side': 'sell',
            'qty': 50.0,
            'type': 'market',
            'status': 'filled',
            'filled_qty': 50.0,
            'filled_avg_price': 142.30,
            'submitted_at': datetime.now() - timedelta(hours=1),
        },
    ]


@pytest.fixture
def mock_economic_series():
    """Mock economic data series."""
    dates = pd.date_range('2023-01-01', periods=24, freq='M')
    return pd.Series(
        [3.4, 3.5, 3.6, 3.5, 3.4, 3.3, 3.4, 3.5, 3.6, 3.7, 3.6, 3.5,
         3.4, 3.3, 3.2, 3.3, 3.4, 3.5, 3.4, 3.3, 3.2, 3.1, 3.0, 2.9],
        index=dates,
        name='unemployment_rate'
    )


@pytest.fixture
def mock_fundamentals_data():
    """Mock fundamental data."""
    return {
        'symbol': 'AAPL',
        'cik': '0000320193',
        'entity_name': 'Apple Inc.',
        'revenue': 394328000000,
        'net_income': 96995000000,
        'total_assets': 352755000000,
        'total_liabilities': 290437000000,
        'equity': 62318000000,
        'eps_basic': 6.16,
        'eps_diluted': 6.13,
        'shares_outstanding': 15550061000,
    }


@pytest.fixture
def mock_filings_data():
    """Mock SEC filings data."""
    return [
        {
            'filing_type': '10-K',
            'filing_date': '2023-11-03',
            'accession_number': '0000320193-23-000106',
            'url': 'https://www.sec.gov/Archives/edgar/data/320193/...',
        },
        {
            'filing_type': '10-Q',
            'filing_date': '2023-08-04',
            'accession_number': '0000320193-23-000077',
            'url': 'https://www.sec.gov/Archives/edgar/data/320193/...',
        },
        {
            'filing_type': '8-K',
            'filing_date': '2023-10-30',
            'accession_number': '0000320193-23-000100',
            'url': 'https://www.sec.gov/Archives/edgar/data/320193/...',
        },
    ]


@pytest.fixture
def mock_social_mentions():
    """Mock social media mentions."""
    return pd.DataFrame({
        'id': ['tweet_1', 'tweet_2', 'tweet_3'],
        'text': [
            '$AAPL looking bullish today!',
            'Just bought more $AAPL shares',
            'Apple earnings next week $AAPL'
        ],
        'author': ['user1', 'user2', 'user3'],
        'timestamp': pd.date_range('2024-01-01', periods=3, freq='H'),
        'likes': [100, 50, 200],
        'retweets': [20, 10, 45],
    })


@pytest.fixture
def mock_sentiment_data():
    """Mock sentiment analysis data."""
    return {
        'symbol': 'AAPL',
        'overall_sentiment': 0.65,
        'positive_count': 150,
        'negative_count': 45,
        'neutral_count': 105,
        'total_mentions': 300,
        'sentiment_label': 'positive',
    }


# ============ MOCK PROVIDER FIXTURES ============

@pytest.fixture
def mock_broker():
    """Create a mock broker for testing."""
    broker = Mock()
    broker.name = 'mock_broker'
    broker.is_authenticated.return_value = True
    return broker


@pytest.fixture
def mock_trading_broker(mock_broker, mock_historical_data, mock_quote_data, 
                        mock_option_chain_data, mock_account_data, 
                        mock_position_data, mock_order_data):
    """Create a mock trading broker with all methods mocked."""
    broker = mock_broker
    broker.get_historical.return_value = mock_historical_data
    broker.get_quote.return_value = mock_quote_data
    broker.get_option_chain.return_value = mock_option_chain_data
    broker.get_account.return_value = mock_account_data
    broker.get_positions.return_value = mock_position_data
    broker.get_orders.return_value = mock_order_data
    broker.get_order.return_value = mock_order_data[0]
    return broker


@pytest.fixture
def mock_economic_provider(mock_economic_series):
    """Create a mock economic provider."""
    provider = Mock()
    provider.name = 'mock_economic'
    provider.is_authenticated.return_value = True
    provider.get_series.return_value = mock_economic_series
    provider.get_latest.return_value = mock_economic_series.iloc[-1]
    provider.search.return_value = pd.DataFrame({
        'id': ['UNRATE', 'GDP', 'CPIAUCSL'],
        'title': ['Unemployment Rate', 'Gross Domestic Product', 'Consumer Price Index'],
    })
    return provider


@pytest.fixture
def mock_fundamental_provider(mock_fundamentals_data, mock_filings_data):
    """Create a mock fundamental provider."""
    provider = Mock()
    provider.name = 'mock_fundamental'
    provider.is_authenticated.return_value = True
    provider.get_fundamentals.return_value = mock_fundamentals_data
    provider.get_filings.return_value = mock_filings_data
    return provider


@pytest.fixture
def mock_social_provider(mock_social_mentions, mock_sentiment_data):
    """Create a mock social provider."""
    provider = Mock()
    provider.name = 'mock_social'
    provider.is_authenticated.return_value = True
    provider.get_mentions.return_value = mock_social_mentions
    provider.get_sentiment.return_value = mock_sentiment_data
    return provider


# ============ SKIP CONDITIONS ============

def has_alpaca_credentials():
    """Check if Alpaca credentials are available."""
    api_key = os.getenv('ALPACA_API_KEY', '')
    secret_key = os.getenv('ALPACA_SECRET_KEY', '')
    return api_key and secret_key and api_key != 'test-api-key'


def has_polygon_credentials():
    """Check if Polygon credentials are available."""
    api_key = os.getenv('POLYGON_API_KEY', '')
    return api_key and api_key != 'test-polygon-key'


def has_fred_credentials():
    """Check if FRED credentials are available."""
    api_key = os.getenv('FRED_API_KEY', '')
    return api_key and api_key != 'test-fred-key'


def has_robinhood_credentials():
    """Check if Robinhood credentials are available."""
    username = os.getenv('ROBINHOOD_USERNAME', '')
    password = os.getenv('ROBINHOOD_PASSWORD', '')
    return username and password and username != 'test-user'


# Skip decorators for integration tests
skip_without_alpaca = pytest.mark.skipif(
    not has_alpaca_credentials(),
    reason="Alpaca credentials not available"
)

skip_without_polygon = pytest.mark.skipif(
    not has_polygon_credentials(),
    reason="Polygon credentials not available"
)

skip_without_fred = pytest.mark.skipif(
    not has_fred_credentials(),
    reason="FRED credentials not available"
)

skip_without_robinhood = pytest.mark.skipif(
    not has_robinhood_credentials(),
    reason="Robinhood credentials not available"
)
