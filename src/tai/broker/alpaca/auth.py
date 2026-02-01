"""
tai.broker.alpaca.auth - Alpaca authentication

Handles authentication with Alpaca Markets API.
"""

from typing import Any
from tai.core.config import ConfigLoader
from tai.core.auth import BaseAuth
from tai.core.exceptions import AuthenticationError


class AlpacaAuth(BaseAuth):
    """
    Alpaca authentication handler.
    
    Loads credentials from environment variables or auth.ini:
        - ALPACA_API_KEY or [Alpaca] api_key
        - ALPACA_SECRET_KEY or [Alpaca] secret_key
        - ALPACA_PAPER or [Alpaca] paper (default: true)
    
    Paper vs Live Trading:
        - Default: Paper trading (safe for testing)
        - To use live trading: set ALPACA_PAPER=false or [Alpaca] paper=false
    
    Available clients:
        - Trading: get_trade_client()
        - Stock Data: get_stock_md_client()
        - Option Data: get_option_md_client()
        - Crypto Data: get_crypto_md_client()
        - News Data: get_news_client()
        - Streaming: get_stock_stream(), get_crypto_stream(), get_option_stream()
    """
    
    @property
    def provider_name(self) -> str:
        return 'alpaca'
    
    def _load_credentials(self):
        """Load Alpaca credentials from config."""
        self.api_key = self.config.get_config('Alpaca', 'api_key')
        self.api_secret = self.config.get_config('Alpaca', 'secret_key')
        self.base_url = self.config.get_config('Alpaca', 'base_url')
        
        # Paper trading setting: default to True (paper) for safety
        # Set ALPACA_PAPER=false or [Alpaca] paper=false for live trading
        paper_config = self.config.get_config('Alpaca', 'paper')
        self.paper = paper_config.lower() != 'false' if paper_config else True
    
    def authenticate(self) -> Any:
        """
        Authenticate with Alpaca and return trading client.
        
        Returns:
            TradingClient instance
        
        Raises:
            AuthenticationError: If credentials are missing or invalid
        """
        if not self.api_key or not self.api_secret:
            raise AuthenticationError(
                'alpaca',
                "Missing Alpaca credentials. Set ALPACA_API_KEY and ALPACA_API_SECRET "
                "environment variables or configure in auth.ini"
            )
        
        try:
            from alpaca.trading.client import TradingClient
            return TradingClient(self.api_key, self.api_secret, paper=self.paper)
        except Exception as e:
            raise AuthenticationError('alpaca', f"Failed to authenticate: {e}")
    
    def get_trade_client(self):
        """Get trading client (convenience method)."""
        return self.get_client()
    
    # ========== Market Data Clients ==========
    
    def get_stock_md_client(self):
        """Get stock market data client."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.historical import StockHistoricalDataClient
        return StockHistoricalDataClient(self.api_key, self.api_secret)
    
    def get_option_md_client(self):
        """Get option market data client."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.historical import OptionHistoricalDataClient
        return OptionHistoricalDataClient(self.api_key, self.api_secret)
    
    def get_crypto_md_client(self):
        """
        Get crypto market data client.
        Note: Crypto data doesn't require API keys, but having them increases rate limits.
        """
        from alpaca.data.historical import CryptoHistoricalDataClient
        # Can work without keys, but use them if available for higher rate limits
        if self.api_key and self.api_secret:
            return CryptoHistoricalDataClient(self.api_key, self.api_secret)
        return CryptoHistoricalDataClient()
    
    def get_news_client(self):
        """Get news data client."""
        from alpaca.data.historical.news import NewsClient
        # News client can work without keys
        if self.api_key and self.api_secret:
            return NewsClient(self.api_key, self.api_secret)
        return NewsClient()
    
    def get_screener_client(self):
        """Get screener client for most active/movers."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.historical.screener import ScreenerClient
        return ScreenerClient(self.api_key, self.api_secret)
    
    # ========== Streaming Clients ==========
    
    def get_stock_stream(self):
        """Get stock data stream for real-time data."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.live import StockDataStream
        return StockDataStream(self.api_key, self.api_secret)
    
    def get_crypto_stream(self):
        """Get crypto data stream for real-time data."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.live import CryptoDataStream
        return CryptoDataStream(self.api_key, self.api_secret)
    
    def get_option_stream(self):
        """Get option data stream for real-time data."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.live import OptionDataStream
        return OptionDataStream(self.api_key, self.api_secret)
    
    def get_news_stream(self):
        """Get news data stream for real-time news."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.data.live.news import NewsDataStream
        return NewsDataStream(self.api_key, self.api_secret)
    
    def get_trading_stream(self):
        """Get trading stream for real-time order updates."""
        if not self.api_key or not self.api_secret:
            raise AuthenticationError('alpaca', "Missing credentials")
        
        from alpaca.trading.stream import TradingStream
        return TradingStream(self.api_key, self.api_secret, paper=self.paper)
