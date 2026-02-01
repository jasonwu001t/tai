"""
tai.broker.robinhood.broker - Robinhood broker implementation

Implements TradingBroker interface for Robinhood.
"""

from typing import Dict, List, Optional
import pandas as pd

from tai.broker.abc import TradingBroker
from tai.broker.robinhood.auth import RobinhoodAuth
from tai.core.exceptions import BrokerError, DataNotFoundError


class Robinhood(TradingBroker):
    """Robinhood broker implementation."""
    
    def __init__(self):
        self._auth = RobinhoodAuth()
        self._logged_in = False
    
    @property
    def name(self) -> str:
        return 'robinhood'
    
    def is_authenticated(self) -> bool:
        return self._logged_in
    
    def _ensure_authenticated(self):
        if not self._logged_in:
            self._auth.authenticate()
            self._logged_in = True
    
    def get_historical(self, symbol: str, start: str, end: str, timeframe: str = '1D') -> pd.DataFrame:
        self._ensure_authenticated()
        import robin_stocks.robinhood.stocks as rs
        
        interval_map = {'5Min': ('5minute', 'day'), '1H': ('hour', 'week'), '1D': ('day', 'year')}
        interval, span = interval_map.get(timeframe, ('day', 'year'))
        
        try:
            data = rs.get_stock_historicals(symbol.upper(), interval=interval, span=span)
            if not data:
                raise DataNotFoundError('historical', symbol, "No data returned")
            
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['begins_at'])
            df['symbol'] = symbol.upper()
            
            start_dt, end_dt = pd.to_datetime(start), pd.to_datetime(end)
            df = df[(df['timestamp'] >= start_dt) & (df['timestamp'] <= end_dt)]
            
            df = df.rename(columns={'open_price': 'open', 'high_price': 'high', 
                                    'low_price': 'low', 'close_price': 'close'})
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            return df[['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']]
        except Exception as e:
            raise BrokerError('robinhood', 'get_historical', str(e))
    
    def get_quote(self, symbol: str) -> Dict:
        self._ensure_authenticated()
        import robin_stocks.robinhood.stocks as rs
        
        try:
            quote = rs.get_quotes(symbol.upper())
            if not quote or not quote[0]:
                raise DataNotFoundError('quote', symbol)
            
            q = quote[0]
            return {
                'symbol': symbol.upper(),
                'bid': float(q.get('bid_price', 0) or 0),
                'ask': float(q.get('ask_price', 0) or 0),
                'bid_size': int(q.get('bid_size', 0) or 0),
                'ask_size': int(q.get('ask_size', 0) or 0),
                'timestamp': q.get('updated_at'),
            }
        except Exception as e:
            raise BrokerError('robinhood', 'get_quote', str(e))
    
    def get_option_chain(self, symbol: str, expiration: Optional[str] = None) -> pd.DataFrame:
        self._ensure_authenticated()
        import robin_stocks.robinhood.options as ro
        
        try:
            chain_data = ro.find_options_by_expiration(symbol.upper(), expirationDate=expiration)
            if not chain_data:
                return pd.DataFrame()
            return pd.DataFrame(chain_data)
        except Exception as e:
            raise BrokerError('robinhood', 'get_option_chain', str(e))
    
    def get_account(self) -> Dict:
        self._ensure_authenticated()
        import robin_stocks.robinhood.profiles as rp
        
        try:
            profile = rp.load_portfolio_profile()
            return {
                'equity': float(profile.get('equity', 0) or 0),
                'cash': float(profile.get('withdrawable_amount', 0) or 0),
                'buying_power': float(profile.get('buying_power', 0) or 0),
                'portfolio_value': float(profile.get('market_value', 0) or 0),
            }
        except Exception as e:
            raise BrokerError('robinhood', 'get_account', str(e))
    
    def get_positions(self) -> List[Dict]:
        self._ensure_authenticated()
        import robin_stocks.robinhood.account as ra
        
        try:
            holdings = ra.build_holdings()
            return [{
                'symbol': symbol,
                'qty': float(data.get('quantity', 0)),
                'avg_entry_price': float(data.get('average_buy_price', 0)),
                'market_value': float(data.get('equity', 0)),
                'unrealized_pl': float(data.get('equity_change', 0)),
                'unrealized_pl_pct': float(data.get('percent_change', 0)),
            } for symbol, data in holdings.items()]
        except Exception as e:
            raise BrokerError('robinhood', 'get_positions', str(e))
    
    def submit_order(self, symbol: str, qty: float, side: str, order_type: str = 'market',
                     limit_price: Optional[float] = None, **kwargs) -> Dict:
        self._ensure_authenticated()
        import robin_stocks.robinhood.orders as ro
        
        try:
            tif = 'gfd' if kwargs.get('time_in_force', 'day').lower() == 'day' else 'gtc'
            
            if side.lower() == 'buy':
                result = ro.order_buy_market(symbol.upper(), qty, timeInForce=tif) if order_type == 'market' \
                    else ro.order_buy_limit(symbol.upper(), qty, limit_price, timeInForce=tif)
            else:
                result = ro.order_sell_market(symbol.upper(), qty, timeInForce=tif) if order_type == 'market' \
                    else ro.order_sell_limit(symbol.upper(), qty, limit_price, timeInForce=tif)
            
            if not result or 'id' not in result:
                raise BrokerError('robinhood', 'submit_order', "Order submission failed")
            
            return {
                'id': result.get('id'), 'symbol': symbol.upper(), 'side': side,
                'qty': qty, 'type': order_type, 'status': result.get('state', 'pending'),
                'submitted_at': result.get('created_at'),
            }
        except Exception as e:
            raise BrokerError('robinhood', 'submit_order', str(e))
    
    def cancel_order(self, order_id: str) -> bool:
        self._ensure_authenticated()
        import robin_stocks.robinhood.orders as ro
        
        try:
            return ro.cancel_stock_order(order_id) is not None
        except Exception as e:
            raise BrokerError('robinhood', 'cancel_order', str(e))
