"""
tai.broker.alpaca.broker - Alpaca broker implementation

Implements TradingBroker interface for Alpaca Markets.
Supports stocks, options, and crypto data and trading.
"""

from typing import Dict, List, Optional, Any, Callable, Union
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
import pandas as pd

from tai.broker.abc import TradingBroker
from tai.broker.alpaca.auth import AlpacaAuth
from tai.core.exceptions import BrokerError, DataNotFoundError


class Alpaca(TradingBroker):
    """
    Alpaca broker implementation.
    
    Provides market data and trading capabilities via Alpaca Markets API.
    Supports:
        - Stocks: historical bars, quotes, trades, snapshots
        - Options: chains, historical bars, quotes, trades
        - Crypto: historical bars, quotes, trades, orderbook
        - News: financial news data
        - Screener: most active, movers
        - Trading: market/limit/stop/trailing orders, options trading
        - Streaming: real-time data via WebSocket
    
    Usage:
        from tai.broker.alpaca import Alpaca
        
        alpaca = Alpaca()
        
        # Stock data
        hist = alpaca.get_historical('AAPL', '2024-01-01', '2024-02-01')
        quote = alpaca.get_quote('SPY')
        
        # Crypto data
        crypto_bars = alpaca.get_crypto_bars('BTC/USD', days=30)
        
        # Trading
        order = alpaca.submit_order('AAPL', 100, 'buy')
    """
    
    def __init__(self):
        """Initialize Alpaca broker."""
        self._auth = AlpacaAuth()
        self._trade_client = None
        self._stock_md_client = None
        self._option_md_client = None
        self._crypto_md_client = None
        self._news_client = None
        self._screener_client = None
        self._now = datetime.now(tz=ZoneInfo("America/New_York"))
    
    @property
    def name(self) -> str:
        return 'alpaca'
    
    def is_authenticated(self) -> bool:
        """Check if authenticated with Alpaca."""
        try:
            self._get_trade_client()
            return True
        except Exception:
            return False
    
    # ========== Client Getters ==========
    
    def _get_trade_client(self):
        """Get or create trading client."""
        if self._trade_client is None:
            self._trade_client = self._auth.get_trade_client()
        return self._trade_client
    
    def _get_stock_md_client(self):
        """Get or create stock market data client."""
        if self._stock_md_client is None:
            self._stock_md_client = self._auth.get_stock_md_client()
        return self._stock_md_client
    
    def _get_option_md_client(self):
        """Get or create option market data client."""
        if self._option_md_client is None:
            self._option_md_client = self._auth.get_option_md_client()
        return self._option_md_client
    
    def _get_crypto_md_client(self):
        """Get or create crypto market data client."""
        if self._crypto_md_client is None:
            self._crypto_md_client = self._auth.get_crypto_md_client()
        return self._crypto_md_client
    
    def _get_news_client(self):
        """Get or create news client."""
        if self._news_client is None:
            self._news_client = self._auth.get_news_client()
        return self._news_client
    
    def _get_screener_client(self):
        """Get or create screener client."""
        if self._screener_client is None:
            self._screener_client = self._auth.get_screener_client()
        return self._screener_client
    
    def _parse_timeframe(self, timeframe: str):
        """
        Parse timeframe string to Alpaca TimeFrame.
        
        Supported formats (case-insensitive):
            Minutes: '1min', '1m', '5min', '5m', '15min', '15m', '30min', '30m'
            Hours:   '1h', '1hour', '4h', '4hour'
            Days:    '1d', 'day', 'daily'
            Weeks:   '1w', 'week', 'weekly'
            Months:  '1mo', 'month', 'monthly'
        """
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
        
        # Normalize to lowercase for case-insensitive matching
        tf = timeframe.lower().strip()
        
        # Minute timeframes
        if tf in ['1min', '1m', '1minute']:
            return TimeFrame(1, TimeFrameUnit.Minute)
        elif tf in ['5min', '5m', '5minute']:
            return TimeFrame(5, TimeFrameUnit.Minute)
        elif tf in ['15min', '15m', '15minute']:
            return TimeFrame(15, TimeFrameUnit.Minute)
        elif tf in ['30min', '30m', '30minute']:
            return TimeFrame(30, TimeFrameUnit.Minute)
        
        # Hour timeframes
        elif tf in ['1h', '1hour', '1hr', 'hour', 'hourly']:
            return TimeFrame(1, TimeFrameUnit.Hour)
        elif tf in ['4h', '4hour', '4hr']:
            return TimeFrame(4, TimeFrameUnit.Hour)
        
        # Day timeframes
        elif tf in ['1d', 'day', 'daily', 'd']:
            return TimeFrame.Day
        
        # Week timeframes
        elif tf in ['1w', 'week', 'weekly', 'w']:
            return TimeFrame.Week
        
        # Month timeframes
        elif tf in ['1mo', 'month', 'monthly', 'mo', '1month']:
            return TimeFrame.Month
        
        # Default to daily
        else:
            return TimeFrame.Day
    
    def _parse_date(self, d: Union[str, datetime, date]) -> datetime:
        """Parse date to datetime with timezone."""
        if isinstance(d, datetime):
            if d.tzinfo is None:
                return d.replace(tzinfo=ZoneInfo("America/New_York"))
            return d
        if isinstance(d, date):
            return datetime.combine(d, datetime.min.time(), tzinfo=ZoneInfo("America/New_York"))
        if isinstance(d, str):
            return datetime.strptime(d, '%Y-%m-%d').replace(tzinfo=ZoneInfo("America/New_York"))
        raise ValueError(f"Invalid date format: {d}")
    
    # ========== STOCK DATA ==========
    
    def get_historical(
        self,
        symbol: str,
        start: str,
        end: str,
        timeframe: str = '1D',
        feed: str = 'auto'
    ) -> pd.DataFrame:
        """
        Get historical OHLCV data for stocks.
        
        Args:
            symbol: Stock symbol
            start: Start date
            end: End date
            timeframe: '1Min', '5Min', '15Min', '30Min', '1H', '4H', '1D', '1W', '1M'
            feed: Data feed - 'sip' (paid), 'iex' (free), or 'auto' (auto-select)
                  For intraday data, 'auto' will try SIP first then fall back to IEX.
        """
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.enums import DataFeed
        
        tf = self._parse_timeframe(timeframe)
        tf_lower = timeframe.lower().strip()
        is_intraday = tf_lower in ['1min', '1m', '5min', '5m', '15min', '15m', '30min', '30m', 
                                    '1h', '1hour', '1hr', '4h', '4hour', '4hr', 'hour', 'hourly']
        
        def _make_request(use_iex: bool = False):
            params = {
                'symbol_or_symbols': symbol.upper(),
                'timeframe': tf,
                'start': self._parse_date(start),
                'end': self._parse_date(end),
                'adjustment': 'all',
            }
            if use_iex:
                params['feed'] = DataFeed.IEX
            return StockBarsRequest(**params)
        
        try:
            client = self._get_stock_md_client()
            
            # Try SIP first for paid accounts, fall back to IEX for free accounts
            if feed == 'iex':
                response = client.get_stock_bars(_make_request(use_iex=True))
            elif feed == 'sip':
                response = client.get_stock_bars(_make_request(use_iex=False))
            else:  # auto
                try:
                    response = client.get_stock_bars(_make_request(use_iex=False))
                except Exception as e:
                    # If SIP fails (subscription issue), try IEX
                    if 'subscription' in str(e).lower() or '403' in str(e):
                        response = client.get_stock_bars(_make_request(use_iex=True))
                    else:
                        raise
            
            df = response.df
            if df.empty:
                return pd.DataFrame(columns=['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume', 'vwap'])
            
            df = df.reset_index()
            
            # Select available columns (trade_count may not always be present)
            output_cols = ['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']
            if 'vwap' in df.columns:
                output_cols.append('vwap')
            if 'trade_count' in df.columns:
                output_cols.append('trade_count')
            
            return df[output_cols]
        except Exception as e:
            raise BrokerError('alpaca', 'get_historical', str(e))
    
    def get_quote(self, symbol: str) -> Dict:
        """Get latest quote for a stock symbol."""
        from alpaca.data.requests import StockLatestQuoteRequest
        
        request = StockLatestQuoteRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_stock_md_client()
            response = client.get_stock_latest_quote(request)
            quote = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'bid': quote.bid_price,
                'ask': quote.ask_price,
                'bid_size': quote.bid_size,
                'ask_size': quote.ask_size,
                'timestamp': quote.timestamp,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_quote', str(e))
    
    def get_latest_trade(self, symbol: str) -> Dict:
        """Get latest trade for a stock symbol."""
        from alpaca.data.requests import StockLatestTradeRequest
        
        request = StockLatestTradeRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_stock_md_client()
            response = client.get_stock_latest_trade(request)
            trade = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'price': trade.price,
                'size': trade.size,
                'timestamp': trade.timestamp,
                'exchange': trade.exchange,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_latest_trade', str(e))
    
    def get_snapshot(self, symbol: str) -> Dict:
        """Get snapshot (quote + trade + bar) for a stock symbol."""
        from alpaca.data.requests import StockSnapshotRequest
        
        request = StockSnapshotRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_stock_md_client()
            response = client.get_stock_snapshot(request)
            snap = response[symbol.upper()]
            
            result = {'symbol': symbol.upper()}
            
            if snap.latest_quote:
                result['bid'] = snap.latest_quote.bid_price
                result['ask'] = snap.latest_quote.ask_price
                result['quote_timestamp'] = snap.latest_quote.timestamp
            
            if snap.latest_trade:
                result['last_price'] = snap.latest_trade.price
                result['last_size'] = snap.latest_trade.size
                result['trade_timestamp'] = snap.latest_trade.timestamp
            
            if snap.daily_bar:
                result['open'] = snap.daily_bar.open
                result['high'] = snap.daily_bar.high
                result['low'] = snap.daily_bar.low
                result['close'] = snap.daily_bar.close
                result['volume'] = snap.daily_bar.volume
            
            if snap.minute_bar:
                result['minute_close'] = snap.minute_bar.close
                result['minute_volume'] = snap.minute_bar.volume
            
            return result
        except Exception as e:
            raise BrokerError('alpaca', 'get_snapshot', str(e))
    
    def get_trades(
        self,
        symbol: str,
        start: str,
        end: str,
        limit: int = 10000
    ) -> pd.DataFrame:
        """Get historical trade data (price & sales)."""
        from alpaca.data.requests import StockTradesRequest
        
        request = StockTradesRequest(
            symbol_or_symbols=symbol.upper(),
            start=self._parse_date(start),
            end=self._parse_date(end),
            limit=limit,
        )
        
        try:
            client = self._get_stock_md_client()
            response = client.get_stock_trades(request)
            return response.df.reset_index()
        except Exception as e:
            raise BrokerError('alpaca', 'get_trades', str(e))
    
    # ========== OPTIONS DATA ==========
    
    def get_option_chain(
        self,
        symbol: str,
        expiration: Optional[str] = None
    ) -> pd.DataFrame:
        """Get option chain for a symbol."""
        from alpaca.data.requests import OptionChainRequest
        
        request = OptionChainRequest(
            underlying_symbol=symbol.upper(),
            expiration_date=expiration,
        )
        
        try:
            client = self._get_option_md_client()
            response = client.get_option_chain(request)
            
            if len(response) == 0:
                raise DataNotFoundError('option_chain', symbol, 
                    f"No options found for {symbol} with expiration {expiration}")
            
            data = []
            for option_symbol, details in response.items():
                greeks = getattr(details, 'greeks', None)
                quote = getattr(details, 'latest_quote', None)
                
                data.append({
                    'symbol': option_symbol,
                    'implied_volatility': getattr(details, 'implied_volatility', None),
                    'delta': getattr(greeks, 'delta', None) if greeks else None,
                    'gamma': getattr(greeks, 'gamma', None) if greeks else None,
                    'theta': getattr(greeks, 'theta', None) if greeks else None,
                    'vega': getattr(greeks, 'vega', None) if greeks else None,
                    'bid': getattr(quote, 'bid_price', None) if quote else None,
                    'ask': getattr(quote, 'ask_price', None) if quote else None,
                })
            
            return pd.DataFrame(data)
        except DataNotFoundError:
            raise
        except Exception as e:
            raise BrokerError('alpaca', 'get_option_chain', str(e))
    
    def get_option_bars(
        self,
        symbol: str,
        start: str,
        end: str,
        timeframe: str = '1D'
    ) -> pd.DataFrame:
        """Get historical OHLCV data for options."""
        from alpaca.data.requests import OptionBarsRequest
        
        request = OptionBarsRequest(
            symbol_or_symbols=symbol.upper(),
            timeframe=self._parse_timeframe(timeframe),
            start=self._parse_date(start),
            end=self._parse_date(end),
        )
        
        try:
            client = self._get_option_md_client()
            response = client.get_option_bars(request)
            return response.df.reset_index()
        except Exception as e:
            raise BrokerError('alpaca', 'get_option_bars', str(e))
    
    def get_option_quote(self, symbol: str) -> Dict:
        """Get latest quote for an option symbol."""
        from alpaca.data.requests import OptionLatestQuoteRequest
        
        request = OptionLatestQuoteRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_option_md_client()
            response = client.get_option_latest_quote(request)
            quote = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'bid': quote.bid_price,
                'ask': quote.ask_price,
                'bid_size': quote.bid_size,
                'ask_size': quote.ask_size,
                'timestamp': quote.timestamp,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_option_quote', str(e))
    
    def get_option_trade(self, symbol: str) -> Dict:
        """Get latest trade for an option symbol."""
        from alpaca.data.requests import OptionLatestTradeRequest
        
        request = OptionLatestTradeRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_option_md_client()
            response = client.get_option_latest_trade(request)
            trade = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'price': trade.price,
                'size': trade.size,
                'timestamp': trade.timestamp,
                'exchange': trade.exchange,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_option_trade', str(e))
    
    def get_option_snapshot(self, symbol: str) -> Dict:
        """Get snapshot for an option symbol."""
        from alpaca.data.requests import OptionSnapshotRequest
        
        request = OptionSnapshotRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_option_md_client()
            response = client.get_option_snapshot(request)
            snap = response[symbol.upper()]
            
            result = {'symbol': symbol.upper()}
            
            if snap.latest_quote:
                result['bid'] = snap.latest_quote.bid_price
                result['ask'] = snap.latest_quote.ask_price
            
            if snap.latest_trade:
                result['last_price'] = snap.latest_trade.price
                result['last_size'] = snap.latest_trade.size
            
            if snap.greeks:
                result['delta'] = snap.greeks.delta
                result['gamma'] = snap.greeks.gamma
                result['theta'] = snap.greeks.theta
                result['vega'] = snap.greeks.vega
            
            result['implied_volatility'] = getattr(snap, 'implied_volatility', None)
            
            return result
        except Exception as e:
            raise BrokerError('alpaca', 'get_option_snapshot', str(e))
    
    # ========== CRYPTO DATA ==========
    
    def get_crypto_bars(
        self,
        symbol: str,
        start: Optional[str] = None,
        end: Optional[str] = None,
        days: Optional[int] = None,
        timeframe: str = '1D'
    ) -> pd.DataFrame:
        """Get historical OHLCV data for crypto."""
        from alpaca.data.requests import CryptoBarsRequest
        
        if days and not start:
            end = end or datetime.now().strftime('%Y-%m-%d')
            start = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        request = CryptoBarsRequest(
            symbol_or_symbols=symbol.upper(),
            timeframe=self._parse_timeframe(timeframe),
            start=self._parse_date(start),
            end=self._parse_date(end) if end else None,
        )
        
        try:
            client = self._get_crypto_md_client()
            response = client.get_crypto_bars(request)
            df = response.df.reset_index()
            return df
        except Exception as e:
            raise BrokerError('alpaca', 'get_crypto_bars', str(e))
    
    def get_crypto_quote(self, symbol: str) -> Dict:
        """Get latest quote for a crypto symbol (e.g., BTC/USD)."""
        from alpaca.data.requests import CryptoLatestQuoteRequest
        
        request = CryptoLatestQuoteRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_crypto_md_client()
            response = client.get_crypto_latest_quote(request)
            quote = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'bid': quote.bid_price,
                'ask': quote.ask_price,
                'bid_size': quote.bid_size,
                'ask_size': quote.ask_size,
                'timestamp': quote.timestamp,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_crypto_quote', str(e))
    
    def get_crypto_trade(self, symbol: str) -> Dict:
        """Get latest trade for a crypto symbol."""
        from alpaca.data.requests import CryptoLatestTradeRequest
        
        request = CryptoLatestTradeRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_crypto_md_client()
            response = client.get_crypto_latest_trade(request)
            trade = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'price': trade.price,
                'size': trade.size,
                'timestamp': trade.timestamp,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_crypto_trade', str(e))
    
    def get_crypto_orderbook(self, symbol: str) -> Dict:
        """Get latest orderbook for a crypto symbol."""
        from alpaca.data.requests import CryptoLatestOrderbookRequest
        
        request = CryptoLatestOrderbookRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_crypto_md_client()
            response = client.get_crypto_latest_orderbook(request)
            book = response[symbol.upper()]
            
            return {
                'symbol': symbol.upper(),
                'bids': [{'price': b.price, 'size': b.size} for b in book.bids],
                'asks': [{'price': a.price, 'size': a.size} for a in book.asks],
                'timestamp': book.timestamp,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_crypto_orderbook', str(e))
    
    def get_crypto_snapshot(self, symbol: str) -> Dict:
        """Get snapshot for a crypto symbol."""
        from alpaca.data.requests import CryptoSnapshotRequest
        
        request = CryptoSnapshotRequest(symbol_or_symbols=symbol.upper())
        
        try:
            client = self._get_crypto_md_client()
            response = client.get_crypto_snapshot(request)
            snap = response[symbol.upper()]
            
            result = {'symbol': symbol.upper()}
            
            if snap.latest_quote:
                result['bid'] = snap.latest_quote.bid_price
                result['ask'] = snap.latest_quote.ask_price
            
            if snap.latest_trade:
                result['last_price'] = snap.latest_trade.price
                result['last_size'] = snap.latest_trade.size
            
            if snap.daily_bar:
                result['open'] = snap.daily_bar.open
                result['high'] = snap.daily_bar.high
                result['low'] = snap.daily_bar.low
                result['close'] = snap.daily_bar.close
                result['volume'] = snap.daily_bar.volume
            
            return result
        except Exception as e:
            raise BrokerError('alpaca', 'get_crypto_snapshot', str(e))
    
    # ========== NEWS DATA ==========
    
    def get_news(
        self,
        symbols: Optional[Union[str, List[str]]] = None,
        start: Optional[str] = None,
        end: Optional[str] = None,
        limit: int = 50,
        include_content: bool = False
    ) -> pd.DataFrame:
        """Get news articles."""
        from alpaca.data.requests import NewsRequest
        
        request_params = {'limit': limit, 'include_content': include_content}
        
        if symbols:
            # NewsRequest expects symbols as a string (comma-separated) or single symbol
            if isinstance(symbols, list):
                request_params['symbols'] = ','.join([s.upper() for s in symbols])
            else:
                request_params['symbols'] = symbols.upper()
        
        if start:
            request_params['start'] = self._parse_date(start)
        if end:
            request_params['end'] = self._parse_date(end)
        
        request = NewsRequest(**request_params)
        
        try:
            client = self._get_news_client()
            response = client.get_news(request)
            
            # Response is a NewsSet with data['news'] containing News objects
            news_data = response.data.get('news', []) if hasattr(response, 'data') else []
            
            data = []
            for article in news_data:
                data.append({
                    'id': getattr(article, 'id', None),
                    'headline': getattr(article, 'headline', None),
                    'summary': getattr(article, 'summary', None),
                    'author': getattr(article, 'author', None),
                    'source': getattr(article, 'source', None),
                    'url': getattr(article, 'url', None),
                    'symbols': getattr(article, 'symbols', None),
                    'created_at': getattr(article, 'created_at', None),
                    'updated_at': getattr(article, 'updated_at', None),
                    'content': getattr(article, 'content', None) if include_content else None,
                })
            
            return pd.DataFrame(data)
        except Exception as e:
            raise BrokerError('alpaca', 'get_news', str(e))
    
    # ========== SCREENER ==========
    
    def get_most_active(self, top: int = 10, by: str = 'volume') -> pd.DataFrame:
        """
        Get most active stocks.
        
        Args:
            top: Number of stocks to return
            by: 'volume' or 'trades'
        """
        from alpaca.data.requests import MostActivesRequest
        
        try:
            client = self._get_screener_client()
            
            request = MostActivesRequest(top=top, by=by)
            response = client.get_most_actives(request)
            
            data = []
            for item in response.most_actives:
                # Item can be dict or object depending on SDK version
                if isinstance(item, dict):
                    data.append({
                        'symbol': item['symbol'],
                        'volume': item['volume'],
                        'trade_count': item['trade_count'],
                    })
                else:
                    data.append({
                        'symbol': item.symbol,
                        'volume': item.volume,
                        'trade_count': item.trade_count,
                    })
            
            return pd.DataFrame(data)
        except Exception as e:
            raise BrokerError('alpaca', 'get_most_active', str(e))
    
    def get_movers(self, market_type: str = 'stocks', top: int = 10) -> Dict:
        """
        Get market movers (top gainers and losers).
        
        Args:
            market_type: 'stocks' or 'crypto'
            top: Number of gainers/losers to return
        """
        from alpaca.data.requests import MarketMoversRequest
        from alpaca.data.enums import MarketType
        
        try:
            client = self._get_screener_client()
            
            mt = MarketType.STOCKS if market_type.lower() == 'stocks' else MarketType.CRYPTO
            request = MarketMoversRequest(top=top, market_type=mt)
            response = client.get_market_movers(request)
            
            def _extract_mover(item):
                if isinstance(item, dict):
                    return {
                        'symbol': item['symbol'],
                        'price': item['price'],
                        'change': item['change'],
                        'percent_change': item['percent_change'],
                    }
                else:
                    return {
                        'symbol': item.symbol,
                        'price': item.price,
                        'change': item.change,
                        'percent_change': item.percent_change,
                    }
            
            gainers = [_extract_mover(item) for item in response.gainers]
            losers = [_extract_mover(item) for item in response.losers]
            
            return {
                'gainers': pd.DataFrame(gainers),
                'losers': pd.DataFrame(losers),
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_movers', str(e))
    
    # ========== TRADING - Account & Positions ==========
    
    def get_account(self) -> Dict:
        """Get account information."""
        try:
            client = self._get_trade_client()
            account = client.get_account()
            
            return {
                'equity': float(account.equity),
                'cash': float(account.cash),
                'buying_power': float(account.buying_power),
                'portfolio_value': float(account.portfolio_value),
                'currency': account.currency,
                'account_number': account.account_number,
                'status': account.status.value if account.status else None,
                'pattern_day_trader': account.pattern_day_trader,
                'trading_blocked': account.trading_blocked,
                'transfers_blocked': account.transfers_blocked,
                'account_blocked': account.account_blocked,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_account', str(e))
    
    def get_positions(self) -> List[Dict]:
        """Get current positions."""
        try:
            client = self._get_trade_client()
            positions = client.get_all_positions()
            
            return [{
                'symbol': pos.symbol,
                'qty': float(pos.qty),
                'avg_entry_price': float(pos.avg_entry_price),
                'market_value': float(pos.market_value),
                'unrealized_pl': float(pos.unrealized_pl),
                'unrealized_pl_pct': float(pos.unrealized_plpc) * 100,
                'current_price': float(pos.current_price),
                'side': pos.side.value if pos.side else None,
                'asset_class': pos.asset_class.value if pos.asset_class else None,
            } for pos in positions]
        except Exception as e:
            raise BrokerError('alpaca', 'get_positions', str(e))
    
    def get_position(self, symbol: str) -> Dict:
        """Get position for a specific symbol."""
        try:
            client = self._get_trade_client()
            pos = client.get_open_position(symbol.upper())
            
            return {
                'symbol': pos.symbol,
                'qty': float(pos.qty),
                'avg_entry_price': float(pos.avg_entry_price),
                'market_value': float(pos.market_value),
                'unrealized_pl': float(pos.unrealized_pl),
                'unrealized_pl_pct': float(pos.unrealized_plpc) * 100,
                'current_price': float(pos.current_price),
                'side': pos.side.value if pos.side else None,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_position', str(e))
    
    def close_position(self, symbol: str, qty: Optional[float] = None) -> Dict:
        """Close position for a symbol (all or partial)."""
        try:
            client = self._get_trade_client()
            
            if qty:
                order = client.close_position(symbol.upper(), close_options={'qty': str(qty)})
            else:
                order = client.close_position(symbol.upper())
            
            return {
                'id': str(order.id),
                'symbol': order.symbol,
                'status': order.status.value,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'close_position', str(e))
    
    def close_all_positions(self, cancel_orders: bool = True) -> List[Dict]:
        """Close all positions."""
        try:
            client = self._get_trade_client()
            responses = client.close_all_positions(cancel_orders=cancel_orders)
            
            return [{
                'symbol': r.symbol,
                'status': r.status,
            } for r in responses]
        except Exception as e:
            raise BrokerError('alpaca', 'close_all_positions', str(e))
    
    # ========== TRADING - Orders ==========
    
    def submit_order(
        self,
        symbol: str,
        qty: float,
        side: str,
        order_type: str = 'market',
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        trail_percent: Optional[float] = None,
        trail_price: Optional[float] = None,
        time_in_force: str = 'day',
        extended_hours: bool = False,
        client_order_id: Optional[str] = None,
        **kwargs
    ) -> Dict:
        """
        Submit an order.
        
        Args:
            symbol: Stock/crypto symbol
            qty: Quantity to trade
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit', 'trailing_stop'
            limit_price: Limit price (for limit/stop_limit orders)
            stop_price: Stop price (for stop/stop_limit orders)
            trail_percent: Trailing percent (for trailing_stop)
            trail_price: Trailing dollar amount (for trailing_stop)
            time_in_force: 'day', 'gtc', 'ioc', 'fok', 'opg', 'cls'
            extended_hours: Allow extended hours trading
            client_order_id: Custom order ID
        """
        from alpaca.trading.requests import (
            MarketOrderRequest, LimitOrderRequest, 
            StopOrderRequest, StopLimitOrderRequest, TrailingStopOrderRequest
        )
        from alpaca.trading.enums import OrderSide, TimeInForce
        
        order_side = OrderSide.BUY if side.lower() == 'buy' else OrderSide.SELL
        
        tif_mapping = {
            'day': TimeInForce.DAY,
            'gtc': TimeInForce.GTC,
            'ioc': TimeInForce.IOC,
            'fok': TimeInForce.FOK,
            'opg': TimeInForce.OPG,
            'cls': TimeInForce.CLS,
        }
        tif = tif_mapping.get(time_in_force.lower(), TimeInForce.DAY)
        
        try:
            client = self._get_trade_client()
            
            common_params = {
                'symbol': symbol.upper(),
                'qty': qty,
                'side': order_side,
                'time_in_force': tif,
                'extended_hours': extended_hours,
            }
            if client_order_id:
                common_params['client_order_id'] = client_order_id
            
            if order_type == 'market':
                request = MarketOrderRequest(**common_params)
            
            elif order_type == 'limit':
                if not limit_price:
                    raise BrokerError('alpaca', 'submit_order', "limit_price required for limit order")
                request = LimitOrderRequest(**common_params, limit_price=limit_price)
            
            elif order_type == 'stop':
                if not stop_price:
                    raise BrokerError('alpaca', 'submit_order', "stop_price required for stop order")
                request = StopOrderRequest(**common_params, stop_price=stop_price)
            
            elif order_type == 'stop_limit':
                if not stop_price or not limit_price:
                    raise BrokerError('alpaca', 'submit_order', 
                        "stop_price and limit_price required for stop_limit order")
                request = StopLimitOrderRequest(
                    **common_params, stop_price=stop_price, limit_price=limit_price
                )
            
            elif order_type == 'trailing_stop':
                if not trail_percent and not trail_price:
                    raise BrokerError('alpaca', 'submit_order', 
                        "trail_percent or trail_price required for trailing_stop order")
                
                trail_params = common_params.copy()
                if trail_percent:
                    trail_params['trail_percent'] = trail_percent
                if trail_price:
                    trail_params['trail_price'] = trail_price
                
                request = TrailingStopOrderRequest(**trail_params)
            
            else:
                raise BrokerError('alpaca', 'submit_order', f"Unsupported order type: {order_type}")
            
            order = client.submit_order(request)
            
            return {
                'id': str(order.id),
                'client_order_id': order.client_order_id,
                'symbol': order.symbol,
                'side': order.side.value,
                'qty': float(order.qty) if order.qty else None,
                'type': order.type.value,
                'status': order.status.value,
                'limit_price': float(order.limit_price) if order.limit_price else None,
                'stop_price': float(order.stop_price) if order.stop_price else None,
                'submitted_at': order.submitted_at,
            }
        except BrokerError:
            raise
        except Exception as e:
            raise BrokerError('alpaca', 'submit_order', str(e))
    
    def submit_bracket_order(
        self,
        symbol: str,
        qty: float,
        side: str,
        take_profit_price: float,
        stop_loss_price: float,
        limit_price: Optional[float] = None,
        time_in_force: str = 'day'
    ) -> Dict:
        """
        Submit a bracket order (entry + take profit + stop loss).
        """
        from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest
        from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass
        
        order_side = OrderSide.BUY if side.lower() == 'buy' else OrderSide.SELL
        tif = TimeInForce.DAY if time_in_force.lower() == 'day' else TimeInForce.GTC
        
        try:
            client = self._get_trade_client()
            
            if limit_price:
                request = LimitOrderRequest(
                    symbol=symbol.upper(),
                    qty=qty,
                    side=order_side,
                    time_in_force=tif,
                    order_class=OrderClass.BRACKET,
                    limit_price=limit_price,
                    take_profit={'limit_price': take_profit_price},
                    stop_loss={'stop_price': stop_loss_price},
                )
            else:
                request = MarketOrderRequest(
                    symbol=symbol.upper(),
                    qty=qty,
                    side=order_side,
                    time_in_force=tif,
                    order_class=OrderClass.BRACKET,
                    take_profit={'limit_price': take_profit_price},
                    stop_loss={'stop_price': stop_loss_price},
                )
            
            order = client.submit_order(request)
            
            return {
                'id': str(order.id),
                'symbol': order.symbol,
                'side': order.side.value,
                'qty': float(order.qty) if order.qty else None,
                'type': order.type.value,
                'status': order.status.value,
                'order_class': order.order_class.value if order.order_class else None,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'submit_bracket_order', str(e))
    
    def submit_oco_order(
        self,
        symbol: str,
        qty: float,
        side: str,
        take_profit_price: float,
        stop_loss_price: float,
        time_in_force: str = 'day'
    ) -> Dict:
        """
        Submit an OCO (One-Cancels-Other) order.
        """
        from alpaca.trading.requests import LimitOrderRequest
        from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass
        
        order_side = OrderSide.BUY if side.lower() == 'buy' else OrderSide.SELL
        tif = TimeInForce.DAY if time_in_force.lower() == 'day' else TimeInForce.GTC
        
        try:
            client = self._get_trade_client()
            
            request = LimitOrderRequest(
                symbol=symbol.upper(),
                qty=qty,
                side=order_side,
                time_in_force=tif,
                order_class=OrderClass.OCO,
                take_profit={'limit_price': take_profit_price},
                stop_loss={'stop_price': stop_loss_price},
            )
            
            order = client.submit_order(request)
            
            return {
                'id': str(order.id),
                'symbol': order.symbol,
                'side': order.side.value,
                'qty': float(order.qty) if order.qty else None,
                'status': order.status.value,
                'order_class': order.order_class.value if order.order_class else None,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'submit_oco_order', str(e))
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order."""
        try:
            client = self._get_trade_client()
            client.cancel_order_by_id(order_id)
            return True
        except Exception as e:
            raise BrokerError('alpaca', 'cancel_order', str(e))
    
    def cancel_all_orders(self) -> List[Dict]:
        """Cancel all open orders."""
        try:
            client = self._get_trade_client()
            responses = client.cancel_orders()
            
            return [{
                'id': str(r.id) if hasattr(r, 'id') else None,
                'status': r.status if hasattr(r, 'status') else 'cancelled',
            } for r in responses]
        except Exception as e:
            raise BrokerError('alpaca', 'cancel_all_orders', str(e))
    
    def get_order(self, order_id: str) -> Dict:
        """Get a specific order by ID."""
        try:
            client = self._get_trade_client()
            order = client.get_order_by_id(order_id)
            
            return {
                'id': str(order.id),
                'client_order_id': order.client_order_id,
                'symbol': order.symbol,
                'side': order.side.value,
                'qty': float(order.qty) if order.qty else None,
                'filled_qty': float(order.filled_qty) if order.filled_qty else None,
                'type': order.type.value,
                'status': order.status.value,
                'limit_price': float(order.limit_price) if order.limit_price else None,
                'stop_price': float(order.stop_price) if order.stop_price else None,
                'filled_avg_price': float(order.filled_avg_price) if order.filled_avg_price else None,
                'submitted_at': order.submitted_at,
                'filled_at': order.filled_at,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_order', str(e))
    
    def get_orders(self, status: Optional[str] = None, limit: int = 100) -> List[Dict]:
        """Get orders."""
        from alpaca.trading.requests import GetOrdersRequest
        
        try:
            client = self._get_trade_client()
            request = GetOrdersRequest(status=status, limit=limit)
            orders = client.get_orders(filter=request)
            
            return [{
                'id': str(order.id),
                'client_order_id': order.client_order_id,
                'symbol': order.symbol,
                'side': order.side.value,
                'qty': float(order.qty) if order.qty else None,
                'filled_qty': float(order.filled_qty) if order.filled_qty else None,
                'type': order.type.value,
                'status': order.status.value,
                'submitted_at': order.submitted_at,
            } for order in orders]
        except Exception as e:
            raise BrokerError('alpaca', 'get_orders', str(e))
    
    def replace_order(
        self,
        order_id: str,
        qty: Optional[float] = None,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        trail: Optional[float] = None,
        time_in_force: Optional[str] = None
    ) -> Dict:
        """Replace/modify an existing order."""
        from alpaca.trading.requests import ReplaceOrderRequest
        
        try:
            client = self._get_trade_client()
            
            params = {}
            if qty:
                params['qty'] = qty
            if limit_price:
                params['limit_price'] = limit_price
            if stop_price:
                params['stop_price'] = stop_price
            if trail:
                params['trail'] = trail
            if time_in_force:
                from alpaca.trading.enums import TimeInForce
                tif_mapping = {
                    'day': TimeInForce.DAY,
                    'gtc': TimeInForce.GTC,
                    'ioc': TimeInForce.IOC,
                }
                params['time_in_force'] = tif_mapping.get(time_in_force.lower())
            
            request = ReplaceOrderRequest(**params)
            order = client.replace_order_by_id(order_id, request)
            
            return {
                'id': str(order.id),
                'symbol': order.symbol,
                'status': order.status.value,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'replace_order', str(e))
    
    # ========== TRADING UTILITIES ==========
    
    def get_assets(
        self, 
        status: str = 'active', 
        asset_class: Optional[str] = None
    ) -> pd.DataFrame:
        """Get available assets."""
        from alpaca.trading.requests import GetAssetsRequest
        from alpaca.trading.enums import AssetStatus, AssetClass
        
        try:
            client = self._get_trade_client()
            
            params = {}
            if status:
                params['status'] = AssetStatus.ACTIVE if status == 'active' else AssetStatus.INACTIVE
            if asset_class:
                ac_mapping = {
                    'us_equity': AssetClass.US_EQUITY,
                    'crypto': AssetClass.CRYPTO,
                    'us_option': AssetClass.US_OPTION,
                }
                params['asset_class'] = ac_mapping.get(asset_class.lower())
            
            request = GetAssetsRequest(**params) if params else None
            assets = client.get_all_assets(request)
            
            data = [{
                'symbol': a.symbol,
                'name': a.name,
                'asset_class': a.asset_class.value if a.asset_class else None,
                'exchange': a.exchange.value if a.exchange else None,
                'status': a.status.value if a.status else None,
                'tradable': a.tradable,
                'marginable': a.marginable,
                'shortable': a.shortable,
                'fractionable': a.fractionable,
            } for a in assets]
            
            return pd.DataFrame(data)
        except Exception as e:
            raise BrokerError('alpaca', 'get_assets', str(e))
    
    def get_asset(self, symbol: str) -> Dict:
        """Get asset info for a symbol."""
        try:
            client = self._get_trade_client()
            asset = client.get_asset(symbol.upper())
            
            return {
                'symbol': asset.symbol,
                'name': asset.name,
                'asset_class': asset.asset_class.value if asset.asset_class else None,
                'exchange': asset.exchange.value if asset.exchange else None,
                'status': asset.status.value if asset.status else None,
                'tradable': asset.tradable,
                'marginable': asset.marginable,
                'shortable': asset.shortable,
                'fractionable': asset.fractionable,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_asset', str(e))
    
    def get_calendar(
        self, 
        start: Optional[str] = None, 
        end: Optional[str] = None
    ) -> pd.DataFrame:
        """Get market calendar."""
        from alpaca.trading.requests import GetCalendarRequest
        
        try:
            client = self._get_trade_client()
            
            params = {}
            if start:
                params['start'] = start
            if end:
                params['end'] = end
            
            request = GetCalendarRequest(**params) if params else None
            calendar = client.get_calendar(request)
            
            data = [{
                'date': c.date,
                'open': c.open,
                'close': c.close,
            } for c in calendar]
            
            return pd.DataFrame(data)
        except Exception as e:
            raise BrokerError('alpaca', 'get_calendar', str(e))
    
    def get_clock(self) -> Dict:
        """Get market clock (current time, open/close status)."""
        try:
            client = self._get_trade_client()
            clock = client.get_clock()
            
            return {
                'timestamp': clock.timestamp,
                'is_open': clock.is_open,
                'next_open': clock.next_open,
                'next_close': clock.next_close,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_clock', str(e))
    
    def get_portfolio_history(
        self,
        period: str = '1M',
        timeframe: str = '1D',
        extended_hours: bool = False
    ) -> pd.DataFrame:
        """
        Get portfolio history.
        
        Args:
            period: '1D', '1W', '1M', '3M', '6M', '1A', 'all'
            timeframe: '1Min', '5Min', '15Min', '1H', '1D'
        """
        from alpaca.trading.requests import GetPortfolioHistoryRequest
        
        try:
            client = self._get_trade_client()
            
            request = GetPortfolioHistoryRequest(
                period=period,
                timeframe=timeframe,
                extended_hours=extended_hours
            )
            
            history = client.get_portfolio_history(request)
            
            df = pd.DataFrame({
                'timestamp': history.timestamp,
                'equity': history.equity,
                'profit_loss': history.profit_loss,
                'profit_loss_pct': history.profit_loss_pct,
            })
            
            return df
        except Exception as e:
            raise BrokerError('alpaca', 'get_portfolio_history', str(e))
    
    # ========== WATCHLISTS ==========
    
    def get_watchlists(self) -> List[Dict]:
        """Get all watchlists."""
        try:
            client = self._get_trade_client()
            watchlists = client.get_watchlists()
            
            return [{
                'id': str(w.id),
                'name': w.name,
                'account_id': str(w.account_id),
                'created_at': w.created_at,
                'updated_at': w.updated_at,
            } for w in watchlists]
        except Exception as e:
            raise BrokerError('alpaca', 'get_watchlists', str(e))
    
    def get_watchlist(self, watchlist_id: str) -> Dict:
        """Get a specific watchlist with its assets."""
        try:
            client = self._get_trade_client()
            watchlist = client.get_watchlist_by_id(watchlist_id)
            
            return {
                'id': str(watchlist.id),
                'name': watchlist.name,
                'assets': [a.symbol for a in watchlist.assets] if watchlist.assets else [],
            }
        except Exception as e:
            raise BrokerError('alpaca', 'get_watchlist', str(e))
    
    def create_watchlist(self, name: str, symbols: List[str]) -> Dict:
        """Create a new watchlist."""
        from alpaca.trading.requests import CreateWatchlistRequest
        
        try:
            client = self._get_trade_client()
            request = CreateWatchlistRequest(name=name, symbols=[s.upper() for s in symbols])
            watchlist = client.create_watchlist(request)
            
            return {
                'id': str(watchlist.id),
                'name': watchlist.name,
            }
        except Exception as e:
            raise BrokerError('alpaca', 'create_watchlist', str(e))
    
    def delete_watchlist(self, watchlist_id: str) -> bool:
        """Delete a watchlist."""
        try:
            client = self._get_trade_client()
            client.delete_watchlist_by_id(watchlist_id)
            return True
        except Exception as e:
            raise BrokerError('alpaca', 'delete_watchlist', str(e))
    
    # ========== STREAMING ==========
    
    def get_stock_stream(self):
        """
        Get stock data stream for real-time data.
        
        Usage:
            stream = alpaca.get_stock_stream()
            
            async def handle_quote(data):
                print(data)
            
            stream.subscribe_quotes(handle_quote, 'AAPL')
            stream.run()
        """
        return self._auth.get_stock_stream()
    
    def get_crypto_stream(self):
        """Get crypto data stream for real-time data."""
        return self._auth.get_crypto_stream()
    
    def get_option_stream(self):
        """Get option data stream for real-time data."""
        return self._auth.get_option_stream()
    
    def get_news_stream(self):
        """Get news stream for real-time news."""
        return self._auth.get_news_stream()
    
    def get_trading_stream(self):
        """
        Get trading stream for real-time order updates.
        
        Usage:
            stream = alpaca.get_trading_stream()
            
            async def handle_update(data):
                print(data)
            
            stream.subscribe_trade_updates(handle_update)
            stream.run()
        """
        return self._auth.get_trading_stream()
