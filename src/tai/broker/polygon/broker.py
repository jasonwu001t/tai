"""
tai.broker.polygon.broker - Polygon.io broker implementation

Implements Broker interface for Polygon.io (data-only, no trading).
"""

from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime

from tai.broker.abc import Broker
from tai.broker.polygon.auth import PolygonAuth
from tai.core.exceptions import BrokerError, DataNotFoundError


class Polygon(Broker):
    """Polygon.io broker implementation. Market data only - no trading."""
    
    def __init__(self):
        self._auth = PolygonAuth()
        self._client = None
    
    @property
    def name(self) -> str:
        return 'polygon'
    
    def is_authenticated(self) -> bool:
        try:
            self._get_client()
            return True
        except Exception:
            return False
    
    def _get_client(self):
        if self._client is None:
            self._client = self._auth.authenticate()
        return self._client
    
    def get_historical(self, symbol: str, start: str, end: str, timeframe: str = '1D') -> pd.DataFrame:
        timeframe_map = {'1Min': (1, 'minute'), '5Min': (5, 'minute'), 
                         '1H': (1, 'hour'), '1D': (1, 'day')}
        multiplier, timespan = timeframe_map.get(timeframe, (1, 'day'))
        
        try:
            client = self._get_client()
            aggs = list(client.list_aggs(
                ticker=symbol.upper(), multiplier=multiplier, timespan=timespan,
                from_=start, to=end, limit=50000
            ))
            
            if not aggs:
                raise DataNotFoundError('historical', symbol)
            
            return pd.DataFrame([{
                'symbol': symbol.upper(),
                'timestamp': datetime.fromtimestamp(a.timestamp / 1000),
                'open': a.open, 'high': a.high, 'low': a.low, 'close': a.close,
                'volume': a.volume, 'vwap': getattr(a, 'vwap', None),
            } for a in aggs])
        except Exception as e:
            raise BrokerError('polygon', 'get_historical', str(e))
    
    def get_quote(self, symbol: str) -> Dict:
        try:
            client = self._get_client()
            quote = client.get_last_quote(symbol.upper())
            
            return {
                'symbol': symbol.upper(), 'bid': quote.bid_price if quote else 0,
                'ask': quote.ask_price if quote else 0, 'bid_size': quote.bid_size if quote else 0,
                'ask_size': quote.ask_size if quote else 0,
                'timestamp': datetime.fromtimestamp(quote.sip_timestamp / 1e9) if quote else None,
            }
        except Exception as e:
            raise BrokerError('polygon', 'get_quote', str(e))
    
    def get_option_chain(self, symbol: str, expiration: Optional[str] = None) -> pd.DataFrame:
        try:
            client = self._get_client()
            contracts = list(client.list_options_contracts(
                underlying_ticker=symbol.upper(), expiration_date=expiration, limit=1000
            ))
            
            if not contracts:
                raise DataNotFoundError('option_chain', symbol)
            
            return pd.DataFrame([{
                'symbol': c.ticker, 'underlying': c.underlying_ticker,
                'strike': c.strike_price, 'expiration': c.expiration_date,
                'type': c.contract_type,
            } for c in contracts])
        except Exception as e:
            raise BrokerError('polygon', 'get_option_chain', str(e))
