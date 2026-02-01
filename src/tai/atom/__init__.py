"""
tai.atom - Unified Data Entry Point

Provides a single interface for accessing all types of financial data:
- Stock data (bars, quotes, trades, snapshots) from brokers
- Options data (chains, bars, quotes, snapshots)
- Crypto data (bars, quotes, trades, orderbook)
- News data (financial news)
- Screener (most active, market movers)
- Economic data (GDP, CPI, rates) from FRED, BLS, etc.
- Fundamental data (filings, financials) from SEC
- Social data (mentions, sentiment) from X, Reddit

Usage:
    from tai import atom
    
    # Stock data (default: alpaca)
    hist = atom.get_historical('AAPL', days=30)
    quote = atom.get_quote('SPY')
    snapshot = atom.get_snapshot('AAPL')
    
    # Crypto data
    crypto_bars = atom.get_crypto_bars('BTC/USD', days=30)
    crypto_quote = atom.get_crypto_quote('ETH/USD')
    
    # Options data
    chain = atom.get_option_chain('AAPL', expiration='2024-03-15')
    option_bars = atom.get_option_bars('AAPL240315C00150000', days=30)
    
    # News
    news = atom.get_news(symbols='AAPL', limit=50)
    
    # Screener
    most_active = atom.get_most_active(top=10)
    movers = atom.get_movers()
    
    # Easy date input - all these work:
    hist = atom.get_historical('AAPL', start='2024-01-01', end='2024-01-31')
    hist = atom.get_historical('AAPL', start=datetime(2024, 1, 1))
    hist = atom.get_historical('AAPL', days=30)
"""

from typing import Optional, Dict, List, Any, Union
from datetime import datetime, timedelta, date
import pandas as pd


def _parse_date(d: Union[str, datetime, date, None]) -> Optional[str]:
    """
    Parse various date formats into 'YYYY-MM-DD' string.
    
    Accepts:
        - String: '2024-01-01', '01/01/2024', '2024/01/01', 'Jan 1, 2024'
        - datetime object
        - date object
        - None (returns None)
    
    Returns:
        String in 'YYYY-MM-DD' format or None
    """
    if d is None:
        return None
    
    if isinstance(d, datetime):
        return d.strftime('%Y-%m-%d')
    
    if isinstance(d, date):
        return d.strftime('%Y-%m-%d')
    
    if isinstance(d, str):
        # Already in correct format
        if len(d) == 10 and d[4] == '-' and d[7] == '-':
            return d
        
        # Try various formats
        formats = [
            '%Y-%m-%d',      # 2024-01-01
            '%Y/%m/%d',      # 2024/01/01
            '%m/%d/%Y',      # 01/01/2024
            '%m-%d-%Y',      # 01-01-2024
            '%d/%m/%Y',      # 01/01/2024 (EU)
            '%b %d, %Y',     # Jan 01, 2024
            '%B %d, %Y',     # January 01, 2024
            '%Y%m%d',        # 20240101
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(d, fmt).strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        raise ValueError(f"Unable to parse date '{d}'. Use format 'YYYY-MM-DD' or datetime object.")
    
    raise TypeError(f"Expected str, datetime, or date, got {type(d).__name__}")


def _normalize_timestamp(ts: Any) -> Optional[datetime]:
    """Normalize timestamp to UTC datetime for consistency across brokers."""
    if ts is None:
        return None
    
    if isinstance(ts, pd.Timestamp):
        return ts.to_pydatetime()
    
    if isinstance(ts, datetime):
        return ts
    
    if isinstance(ts, str):
        try:
            return pd.to_datetime(ts).to_pydatetime()
        except Exception:
            return None
    
    return None


class Atom:
    """
    Unified data entry point.
    Routes requests to appropriate broker/provider based on vendor parameter.
    """
    
    _broker_classes: Dict[str, type] = {}
    _economic_classes: Dict[str, type] = {}
    _fundamental_classes: Dict[str, type] = {}
    _social_classes: Dict[str, type] = {}
    
    DEFAULT_BROKER = 'alpaca'
    DEFAULT_ECONOMIC = 'fred'
    DEFAULT_FUNDAMENTAL = 'sec'
    DEFAULT_SOCIAL = 'x'
    
    def __init__(self):
        self._broker_instances: Dict[str, Any] = {}
        self._economic_instances: Dict[str, Any] = {}
        self._fundamental_instances: Dict[str, Any] = {}
        self._social_instances: Dict[str, Any] = {}
        self._initialized = False
    
    def _ensure_initialized(self):
        if self._initialized:
            return
        
        import importlib
        
        # Register brokers
        broker_configs = [
            ('alpaca', 'tai.broker.alpaca', 'Alpaca'),
            ('robinhood', 'tai.broker.robinhood', 'Robinhood'),
            ('ib', 'tai.broker.ib', 'IB'),
            ('polygon', 'tai.broker.polygon', 'Polygon'),
        ]
        for name, module_path, class_name in broker_configs:
            try:
                module = importlib.import_module(module_path)
                self._broker_classes[name] = getattr(module, class_name)
            except (ImportError, AttributeError):
                pass
        
        # Register economic providers
        economic_configs = [
            ('fred', 'tai.economic.fred', 'Fred'),
            ('bls', 'tai.economic.bls', 'BLS'),
            ('fomc', 'tai.economic.fomc', 'FOMC'),
            ('treasury', 'tai.economic.treasury', 'Treasury'),
        ]
        for name, module_path, class_name in economic_configs:
            try:
                module = importlib.import_module(module_path)
                self._economic_classes[name] = getattr(module, class_name)
            except (ImportError, AttributeError):
                pass
        
        # Register fundamental providers
        try:
            from tai.fundamental.sec import SEC
            self._fundamental_classes['sec'] = SEC
        except ImportError:
            pass
        
        # Register social providers
        social_configs = [
            ('x', 'tai.social.x', 'X'),
            ('reddit', 'tai.social.reddit', 'Reddit'),
        ]
        for name, module_path, class_name in social_configs:
            try:
                module = importlib.import_module(module_path)
                self._social_classes[name] = getattr(module, class_name)
            except (ImportError, AttributeError):
                pass
        
        self._initialized = True
    
    def _resolve_vendor(self, vendor: Optional[str], vendor_type: str = 'broker') -> str:
        """Resolve vendor name, using default if not specified."""
        defaults = {
            'broker': self.DEFAULT_BROKER,
            'economic': self.DEFAULT_ECONOMIC,
            'fundamental': self.DEFAULT_FUNDAMENTAL,
            'social': self.DEFAULT_SOCIAL,
        }
        return vendor or defaults.get(vendor_type, self.DEFAULT_BROKER)
    
    def _get_broker(self, vendor: Optional[str] = None) -> tuple:
        """Get broker instance and resolved vendor name."""
        self._ensure_initialized()
        vendor = self._resolve_vendor(vendor, 'broker')
        
        if vendor not in self._broker_instances:
            if vendor not in self._broker_classes:
                raise ValueError(f"Unknown broker: {vendor}. Available: {list(self._broker_classes.keys())}")
            self._broker_instances[vendor] = self._broker_classes[vendor]()
        
        return self._broker_instances[vendor], vendor
    
    def _get_economic(self, vendor: Optional[str] = None) -> tuple:
        """Get economic provider instance and resolved vendor name."""
        self._ensure_initialized()
        vendor = self._resolve_vendor(vendor, 'economic')
        
        if vendor not in self._economic_instances:
            if vendor not in self._economic_classes:
                raise ValueError(f"Unknown economic provider: {vendor}. Available: {list(self._economic_classes.keys())}")
            self._economic_instances[vendor] = self._economic_classes[vendor]()
        
        return self._economic_instances[vendor], vendor
    
    def _get_fundamental(self, vendor: Optional[str] = None) -> tuple:
        """Get fundamental provider instance and resolved vendor name."""
        self._ensure_initialized()
        vendor = self._resolve_vendor(vendor, 'fundamental')
        
        if vendor not in self._fundamental_instances:
            if vendor not in self._fundamental_classes:
                raise ValueError(f"Unknown fundamental provider: {vendor}. Available: {list(self._fundamental_classes.keys())}")
            self._fundamental_instances[vendor] = self._fundamental_classes[vendor]()
        
        return self._fundamental_instances[vendor], vendor
    
    def _get_social(self, vendor: Optional[str] = None) -> tuple:
        """Get social provider instance and resolved vendor name."""
        self._ensure_initialized()
        vendor = self._resolve_vendor(vendor, 'social')
        
        if vendor not in self._social_instances:
            if vendor not in self._social_classes:
                raise ValueError(f"Unknown social provider: {vendor}. Available: {list(self._social_classes.keys())}")
            self._social_instances[vendor] = self._social_classes[vendor]()
        
        return self._social_instances[vendor], vendor
    
    def _normalize_dataframe_timestamps(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize timestamp columns in DataFrame for consistency."""
        if df.empty:
            return df
        
        ts_columns = ['timestamp', 'date', 'datetime', 'time', 'created_at', 'updated_at']
        
        for col in ts_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], utc=True, errors='coerce')
        
        return df
    
    # ========== STOCK DATA ==========
    
    def get_historical(
        self, 
        symbol: str, 
        start: Union[str, datetime, date, None] = None, 
        end: Union[str, datetime, date, None] = None,
        days: Optional[int] = None, 
        timeframe: str = '1D', 
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get historical OHLCV data for stocks."""
        broker, vendor_name = self._get_broker(vendor)
        
        start_str = _parse_date(start)
        end_str = _parse_date(end)
        
        if days and not start_str:
            end_str = end_str or datetime.now().strftime('%Y-%m-%d')
            start_str = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        df = broker.get_historical(symbol, start_str, end_str, timeframe)
        df = self._normalize_dataframe_timestamps(df)
        df['vendor'] = vendor_name
        
        return df
    
    def get_quote(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest quote (bid/ask) for a stock."""
        broker, vendor_name = self._get_broker(vendor)
        quote = broker.get_quote(symbol)
        quote['timestamp'] = _normalize_timestamp(quote.get('timestamp'))
        quote['vendor'] = vendor_name
        return quote
    
    def get_latest_trade(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest trade for a stock."""
        broker, vendor_name = self._get_broker(vendor)
        trade = broker.get_latest_trade(symbol)
        trade['timestamp'] = _normalize_timestamp(trade.get('timestamp'))
        trade['vendor'] = vendor_name
        return trade
    
    def get_snapshot(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get snapshot (quote + trade + bar) for a stock."""
        broker, vendor_name = self._get_broker(vendor)
        snapshot = broker.get_snapshot(symbol)
        snapshot['vendor'] = vendor_name
        return snapshot
    
    def get_trades(
        self,
        symbol: str,
        start: Union[str, datetime, date, None] = None,
        end: Union[str, datetime, date, None] = None,
        days: Optional[int] = None,
        limit: int = 10000,
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get historical trade data (price & sales)."""
        broker, vendor_name = self._get_broker(vendor)
        
        start_str = _parse_date(start)
        end_str = _parse_date(end)
        
        if days and not start_str:
            end_str = end_str or datetime.now().strftime('%Y-%m-%d')
            start_str = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        df = broker.get_trades(symbol, start_str, end_str, limit)
        df = self._normalize_dataframe_timestamps(df)
        df['vendor'] = vendor_name
        return df
    
    def get_latest_price(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest price info including close, bid, ask, and mid price."""
        broker, vendor_name = self._get_broker(vendor)
        
        quote = broker.get_quote(symbol)
        hist = self.get_historical(symbol, days=5, vendor=vendor)
        
        if hist.empty:
            latest_close = None
            latest_volume = None
            bar_timestamp = None
        else:
            latest_close = float(hist['close'].iloc[-1])
            latest_volume = int(hist['volume'].iloc[-1]) if 'volume' in hist.columns else None
            bar_timestamp = _normalize_timestamp(hist['timestamp'].iloc[-1]) if 'timestamp' in hist.columns else None
        
        return {
            'symbol': symbol,
            'close': latest_close,
            'bid': quote.get('bid'),
            'ask': quote.get('ask'),
            'mid': (quote.get('bid', 0) + quote.get('ask', 0)) / 2 if quote.get('bid') and quote.get('ask') else None,
            'volume': latest_volume,
            'quote_timestamp': _normalize_timestamp(quote.get('timestamp')),
            'bar_timestamp': bar_timestamp,
            'vendor': vendor_name,
        }
    
    # ========== OPTIONS DATA ==========
    
    def get_option_chain(
        self, 
        symbol: str, 
        expiration: Union[str, datetime, date, None] = None, 
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get option chain for an underlying symbol."""
        broker, vendor_name = self._get_broker(vendor)
        expiration_str = _parse_date(expiration)
        
        df = broker.get_option_chain(symbol, expiration_str)
        df['vendor'] = vendor_name
        return df
    
    def get_option_bars(
        self,
        symbol: str,
        start: Union[str, datetime, date, None] = None,
        end: Union[str, datetime, date, None] = None,
        days: Optional[int] = None,
        timeframe: str = '1D',
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get historical OHLCV data for an option contract."""
        broker, vendor_name = self._get_broker(vendor)
        
        start_str = _parse_date(start)
        end_str = _parse_date(end)
        
        if days and not start_str:
            end_str = end_str or datetime.now().strftime('%Y-%m-%d')
            start_str = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        df = broker.get_option_bars(symbol, start_str, end_str, timeframe)
        df = self._normalize_dataframe_timestamps(df)
        df['vendor'] = vendor_name
        return df
    
    def get_option_quote(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest quote for an option contract."""
        broker, vendor_name = self._get_broker(vendor)
        quote = broker.get_option_quote(symbol)
        quote['timestamp'] = _normalize_timestamp(quote.get('timestamp'))
        quote['vendor'] = vendor_name
        return quote
    
    def get_option_trade(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest trade for an option contract."""
        broker, vendor_name = self._get_broker(vendor)
        trade = broker.get_option_trade(symbol)
        trade['timestamp'] = _normalize_timestamp(trade.get('timestamp'))
        trade['vendor'] = vendor_name
        return trade
    
    def get_option_snapshot(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get snapshot for an option contract."""
        broker, vendor_name = self._get_broker(vendor)
        snapshot = broker.get_option_snapshot(symbol)
        snapshot['vendor'] = vendor_name
        return snapshot
    
    # ========== CRYPTO DATA ==========
    
    def get_crypto_bars(
        self,
        symbol: str,
        start: Union[str, datetime, date, None] = None,
        end: Union[str, datetime, date, None] = None,
        days: Optional[int] = None,
        timeframe: str = '1D',
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get historical OHLCV data for crypto (e.g., BTC/USD)."""
        broker, vendor_name = self._get_broker(vendor)
        
        start_str = _parse_date(start)
        end_str = _parse_date(end)
        
        if days and not start_str:
            end_str = end_str or datetime.now().strftime('%Y-%m-%d')
            start_str = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        df = broker.get_crypto_bars(symbol, start_str, end_str, days=None, timeframe=timeframe)
        df = self._normalize_dataframe_timestamps(df)
        df['vendor'] = vendor_name
        return df
    
    def get_crypto_quote(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest quote for crypto (e.g., BTC/USD)."""
        broker, vendor_name = self._get_broker(vendor)
        quote = broker.get_crypto_quote(symbol)
        quote['timestamp'] = _normalize_timestamp(quote.get('timestamp'))
        quote['vendor'] = vendor_name
        return quote
    
    def get_crypto_trade(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get latest trade for crypto."""
        broker, vendor_name = self._get_broker(vendor)
        trade = broker.get_crypto_trade(symbol)
        trade['timestamp'] = _normalize_timestamp(trade.get('timestamp'))
        trade['vendor'] = vendor_name
        return trade
    
    def get_crypto_orderbook(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get orderbook for crypto."""
        broker, vendor_name = self._get_broker(vendor)
        orderbook = broker.get_crypto_orderbook(symbol)
        orderbook['timestamp'] = _normalize_timestamp(orderbook.get('timestamp'))
        orderbook['vendor'] = vendor_name
        return orderbook
    
    def get_crypto_snapshot(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get snapshot for crypto."""
        broker, vendor_name = self._get_broker(vendor)
        snapshot = broker.get_crypto_snapshot(symbol)
        snapshot['vendor'] = vendor_name
        return snapshot
    
    # ========== NEWS DATA ==========
    
    def get_news(
        self,
        symbols: Optional[Union[str, List[str]]] = None,
        start: Union[str, datetime, date, None] = None,
        end: Union[str, datetime, date, None] = None,
        limit: int = 50,
        include_content: bool = False,
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get financial news articles."""
        broker, vendor_name = self._get_broker(vendor)
        
        start_str = _parse_date(start)
        end_str = _parse_date(end)
        
        df = broker.get_news(symbols, start_str, end_str, limit, include_content)
        df = self._normalize_dataframe_timestamps(df)
        df['vendor'] = vendor_name
        return df
    
    # ========== SCREENER ==========
    
    def get_most_active(
        self, 
        top: int = 10, 
        by: str = 'volume',
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get most active stocks by volume or trades."""
        broker, vendor_name = self._get_broker(vendor)
        df = broker.get_most_active(top, by)
        df['vendor'] = vendor_name
        return df
    
    def get_movers(
        self, 
        market_type: str = 'stocks', 
        top: int = 10,
        vendor: Optional[str] = None
    ) -> Dict:
        """Get market movers (top gainers and losers)."""
        broker, vendor_name = self._get_broker(vendor)
        result = broker.get_movers(market_type, top)
        result['gainers']['vendor'] = vendor_name
        result['losers']['vendor'] = vendor_name
        return result
    
    # ========== ECONOMIC DATA ==========
    
    def get_economic(
        self, 
        series: str, 
        start: Union[str, datetime, date, None] = None, 
        end: Union[str, datetime, date, None] = None,
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get economic data series."""
        provider, vendor_name = self._get_economic(vendor)
        
        start_str = _parse_date(start)
        end_str = _parse_date(end)
        
        result = provider.get_series(series, start_str, end_str)
        
        if isinstance(result, pd.Series):
            df = result.reset_index()
            df.columns = ['date', 'value']
        else:
            df = result
        
        df['vendor'] = vendor_name
        return df
    
    # ========== FUNDAMENTAL DATA ==========
    
    def get_fundamentals(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get company fundamentals."""
        provider, vendor_name = self._get_fundamental(vendor)
        result = provider.get_fundamentals(symbol)
        result['vendor'] = vendor_name
        return result
    
    def get_filings(
        self, 
        symbol: str, 
        filing_type: Optional[str] = None, 
        vendor: Optional[str] = None
    ) -> List[Dict]:
        """Get company filings."""
        provider, vendor_name = self._get_fundamental(vendor)
        filings = provider.get_filings(symbol, filing_type)
        
        for filing in filings:
            filing['vendor'] = vendor_name
        
        return filings
    
    # ========== SOCIAL DATA ==========
    
    def get_social(
        self, 
        symbol: str, 
        limit: int = 100, 
        vendor: Optional[str] = None
    ) -> pd.DataFrame:
        """Get social media mentions."""
        provider, vendor_name = self._get_social(vendor)
        df = provider.get_mentions(symbol, limit)
        df = self._normalize_dataframe_timestamps(df)
        df['vendor'] = vendor_name
        return df
    
    def get_sentiment(self, symbol: str, vendor: Optional[str] = None) -> Dict:
        """Get sentiment analysis."""
        provider, vendor_name = self._get_social(vendor)
        result = provider.get_sentiment(symbol)
        result['vendor'] = vendor_name
        return result
    
    # ========== STREAMING ==========
    
    def get_stock_stream(self, vendor: Optional[str] = None):
        """Get stock data stream for real-time data."""
        broker, _ = self._get_broker(vendor)
        return broker.get_stock_stream()
    
    def get_crypto_stream(self, vendor: Optional[str] = None):
        """Get crypto data stream for real-time data."""
        broker, _ = self._get_broker(vendor)
        return broker.get_crypto_stream()
    
    def get_option_stream(self, vendor: Optional[str] = None):
        """Get option data stream for real-time data."""
        broker, _ = self._get_broker(vendor)
        return broker.get_option_stream()
    
    def get_news_stream(self, vendor: Optional[str] = None):
        """Get news stream for real-time news."""
        broker, _ = self._get_broker(vendor)
        return broker.get_news_stream()
    
    # ========== UTILITY ==========
    
    def list_brokers(self) -> List[str]:
        """List available broker/market data vendors."""
        self._ensure_initialized()
        return list(self._broker_classes.keys())
    
    def list_economic_providers(self) -> List[str]:
        """List available economic data vendors."""
        self._ensure_initialized()
        return list(self._economic_classes.keys())
    
    def list_fundamental_providers(self) -> List[str]:
        """List available fundamental data vendors."""
        self._ensure_initialized()
        return list(self._fundamental_classes.keys())
    
    def list_social_providers(self) -> List[str]:
        """List available social data vendors."""
        self._ensure_initialized()
        return list(self._social_classes.keys())
    
    @property
    def default_broker(self) -> str:
        return self.DEFAULT_BROKER
    
    @property  
    def default_economic(self) -> str:
        return self.DEFAULT_ECONOMIC
    
    @property
    def default_fundamental(self) -> str:
        return self.DEFAULT_FUNDAMENTAL
    
    @property
    def default_social(self) -> str:
        return self.DEFAULT_SOCIAL


# Singleton instance
atom = Atom()

__all__ = ["Atom", "atom", "_parse_date", "_normalize_timestamp"]
