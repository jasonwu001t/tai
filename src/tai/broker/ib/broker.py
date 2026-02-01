"""
tai.broker.ib.broker - Interactive Brokers implementation

Implements TradingBroker interface for Interactive Brokers.
"""

from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime

from tai.broker.abc import TradingBroker
from tai.broker.ib.auth import IBAuth
from tai.core.exceptions import BrokerError, DataNotFoundError


class IB(TradingBroker):
    """Interactive Brokers implementation. Requires TWS or IB Gateway."""
    
    def __init__(self):
        self._auth = IBAuth()
        self._ib = None
    
    @property
    def name(self) -> str:
        return 'ib'
    
    def is_authenticated(self) -> bool:
        return self._ib is not None and self._ib.isConnected()
    
    def _ensure_connected(self):
        if not self.is_authenticated():
            self._ib = self._auth.authenticate()
    
    def _get_stock_contract(self, symbol: str):
        from ib_insync import Stock
        return Stock(symbol.upper(), 'SMART', 'USD')
    
    def get_historical(self, symbol: str, start: str, end: str, timeframe: str = '1D') -> pd.DataFrame:
        self._ensure_connected()
        from ib_insync import util
        
        bar_size_map = {'1Min': '1 min', '5Min': '5 mins', '1H': '1 hour', '1D': '1 day'}
        bar_size = bar_size_map.get(timeframe, '1 day')
        
        try:
            contract = self._get_stock_contract(symbol)
            self._ib.qualifyContracts(contract)
            
            start_dt = datetime.strptime(start, '%Y-%m-%d')
            end_dt = datetime.strptime(end, '%Y-%m-%d')
            days = (end_dt - start_dt).days
            duration = f"{(days + 364) // 365} Y" if days > 365 else f"{days} D"
            
            bars = self._ib.reqHistoricalData(
                contract, endDateTime=end_dt, durationStr=duration,
                barSizeSetting=bar_size, whatToShow='TRADES', useRTH=True,
            )
            
            if not bars:
                raise DataNotFoundError('historical', symbol)
            
            df = util.df(bars)
            df['symbol'] = symbol.upper()
            df = df.rename(columns={'date': 'timestamp'})
            return df[['symbol', 'timestamp', 'open', 'high', 'low', 'close', 'volume']]
        except Exception as e:
            raise BrokerError('ib', 'get_historical', str(e))
    
    def get_quote(self, symbol: str) -> Dict:
        self._ensure_connected()
        
        try:
            contract = self._get_stock_contract(symbol)
            self._ib.qualifyContracts(contract)
            ticker = self._ib.reqMktData(contract)
            self._ib.sleep(1)
            
            return {
                'symbol': symbol.upper(), 'bid': ticker.bid or 0, 'ask': ticker.ask or 0,
                'bid_size': ticker.bidSize or 0, 'ask_size': ticker.askSize or 0,
                'timestamp': datetime.now(),
            }
        except Exception as e:
            raise BrokerError('ib', 'get_quote', str(e))
    
    def get_option_chain(self, symbol: str, expiration: Optional[str] = None) -> pd.DataFrame:
        self._ensure_connected()
        from ib_insync import Option
        
        try:
            contract = self._get_stock_contract(symbol)
            self._ib.qualifyContracts(contract)
            
            chains = self._ib.reqSecDefOptParams(
                underlyingSymbol=contract.symbol, futFopExchange='',
                underlyingSecType=contract.secType, underlyingConId=contract.conId
            )
            
            if not chains:
                raise DataNotFoundError('option_chain', symbol)
            
            chain = next((c for c in chains if c.exchange == 'SMART'), chains[0])
            exp = expiration.replace('-', '') if expiration else chain.expirations[0]
            
            options = [Option(symbol.upper(), exp, strike, right, 'SMART') 
                      for strike in chain.strikes[:20] for right in ['C', 'P']]
            self._ib.qualifyContracts(*options)
            tickers = self._ib.reqTickers(*options)
            
            return pd.DataFrame([{
                'symbol': t.contract.localSymbol, 'strike': t.contract.strike,
                'right': t.contract.right, 'bid': t.bid, 'ask': t.ask,
            } for t in tickers])
        except Exception as e:
            raise BrokerError('ib', 'get_option_chain', str(e))
    
    def get_account(self) -> Dict:
        self._ensure_connected()
        try:
            values = {v.tag: float(v.value) for v in self._ib.accountValues() if v.currency == 'USD'}
            return {
                'equity': values.get('NetLiquidation', 0),
                'cash': values.get('TotalCashValue', 0),
                'buying_power': values.get('BuyingPower', 0),
                'portfolio_value': values.get('GrossPositionValue', 0),
            }
        except Exception as e:
            raise BrokerError('ib', 'get_account', str(e))
    
    def get_positions(self) -> List[Dict]:
        self._ensure_connected()
        try:
            return [{
                'symbol': pos.contract.symbol, 'qty': float(pos.position),
                'avg_entry_price': float(pos.avgCost),
                'market_value': float(pos.position * pos.avgCost),
                'unrealized_pl': 0, 'unrealized_pl_pct': 0,
            } for pos in self._ib.positions()]
        except Exception as e:
            raise BrokerError('ib', 'get_positions', str(e))
    
    def submit_order(self, symbol: str, qty: float, side: str, order_type: str = 'market',
                     limit_price: Optional[float] = None, **kwargs) -> Dict:
        self._ensure_connected()
        from ib_insync import MarketOrder, LimitOrder
        
        try:
            contract = self._get_stock_contract(symbol)
            self._ib.qualifyContracts(contract)
            
            action = 'BUY' if side.lower() == 'buy' else 'SELL'
            order = MarketOrder(action, qty) if order_type == 'market' \
                else LimitOrder(action, qty, limit_price)
            
            trade = self._ib.placeOrder(contract, order)
            return {
                'id': str(trade.order.orderId), 'symbol': symbol.upper(), 'side': side,
                'qty': qty, 'type': order_type, 'status': trade.orderStatus.status,
                'submitted_at': datetime.now(),
            }
        except Exception as e:
            raise BrokerError('ib', 'submit_order', str(e))
    
    def cancel_order(self, order_id: str) -> bool:
        self._ensure_connected()
        try:
            for trade in self._ib.openTrades():
                if str(trade.order.orderId) == order_id:
                    self._ib.cancelOrder(trade.order)
                    return True
            return False
        except Exception as e:
            raise BrokerError('ib', 'cancel_order', str(e))
    
    def disconnect(self):
        if self._ib:
            self._ib.disconnect()
            self._ib = None
