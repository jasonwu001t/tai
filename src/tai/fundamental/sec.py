"""
tai.fundamental.sec - SEC EDGAR data
"""

from typing import Dict, List, Optional
import os
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from tai.fundamental.abc import FundamentalProvider
from tai.core.cache import Cache
from tai.core.rate_limiter import rate_limit
from tai.core.exceptions import DataNotFoundError

SEC_TICKER_URL = "https://www.sec.gov/include/ticker.txt"
DEFAULT_USER_AGENT = "SEC-Financial-Pipeline/1.0"


class SEC(FundamentalProvider):
    """SEC EDGAR data provider."""
    
    METRICS = {
        'eps_basic': 'EarningsPerShareBasic', 'eps_diluted': 'EarningsPerShareDiluted',
        'revenue': 'Revenues', 'net_income': 'NetIncomeLoss',
        'total_assets': 'Assets', 'total_liabilities': 'Liabilities',
        'equity': 'StockholdersEquity', 'cash': 'CashAndCashEquivalentsAtCarryingValue',
        'operating_cash_flow': 'NetCashProvidedByUsedInOperatingActivities',
        'shares_outstanding': 'CommonStockSharesOutstanding',
        'gross_profit': 'GrossProfit', 'operating_income': 'OperatingIncomeLoss',
    }
    
    def __init__(self, user_agent: str = None, enable_cache: bool = True, cache_ttl: int = 3600):
        self._user_agent = user_agent or os.getenv('SEC_USER_AGENT', DEFAULT_USER_AGENT)
        self._headers = {'User-Agent': self._user_agent}
        self._session = self._create_session()
        self._cache = Cache(ttl=cache_ttl) if enable_cache else None
        self._cik_cache = {}
    
    @property
    def name(self) -> str:
        return 'sec'
    
    def is_authenticated(self) -> bool:
        return bool(self._user_agent)
    
    def _create_session(self) -> requests.Session:
        session = requests.Session()
        retry_strategy = Retry(total=3, status_forcelist=[429, 500, 502, 503, 504],
                               allowed_methods=["HEAD", "GET", "OPTIONS"], backoff_factor=1)
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session
    
    @rate_limit(max_calls_per_second=10)
    def _get_cik(self, ticker: str) -> str:
        ticker = ticker.upper().strip()
        
        if ticker in self._cik_cache:
            return self._cik_cache[ticker]
        
        try:
            response = self._session.get(SEC_TICKER_URL, headers=self._headers, timeout=30)
            response.raise_for_status()
            
            ticker_to_cik = {}
            for line in response.text.strip().split('\n'):
                parts = line.split()
                if len(parts) == 2:
                    ticker_to_cik[parts[0].lower()] = parts[1]
            
            cik = ticker_to_cik.get(ticker.lower())
            if cik:
                cik = cik.zfill(10)
                self._cik_cache[ticker] = cik
                return cik
            
            raise DataNotFoundError('cik', ticker, "Ticker not found in SEC database")
        except Exception as e:
            raise DataNotFoundError('cik', ticker, str(e))
    
    def get_fundamentals(self, symbol: str) -> Dict:
        cik = self._get_cik(symbol)
        
        cache_key = f"fundamentals_{symbol}"
        if self._cache:
            cached = self._cache.get(cache_key)
            if cached:
                return cached
        
        try:
            url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
            response = self._session.get(url, headers=self._headers, timeout=60)
            response.raise_for_status()
            data = response.json()
            
            fundamentals = {'symbol': symbol.upper(), 'cik': cik, 
                           'entity_name': data.get('entityName', '')}
            
            facts = data.get('facts', {}).get('us-gaap', {})
            
            for metric_name, xbrl_tag in self.METRICS.items():
                if xbrl_tag in facts:
                    units = facts[xbrl_tag].get('units', {})
                    for unit_type, values in units.items():
                        if values:
                            sorted_values = sorted(values, key=lambda x: x.get('end', ''), reverse=True)
                            fundamentals[metric_name] = sorted_values[0].get('val')
                            break
            
            if self._cache:
                self._cache.set(cache_key, fundamentals)
            
            return fundamentals
        except Exception as e:
            raise DataNotFoundError('fundamentals', symbol, str(e))
    
    def get_filings(self, symbol: str, filing_type: Optional[str] = None) -> List[Dict]:
        cik = self._get_cik(symbol)
        
        try:
            url = f"https://data.sec.gov/submissions/CIK{cik}.json"
            response = self._session.get(url, headers=self._headers, timeout=60)
            response.raise_for_status()
            data = response.json()
            
            filings = []
            recent = data.get('filings', {}).get('recent', {})
            
            forms = recent.get('form', [])
            filing_dates = recent.get('filingDate', [])
            accession_numbers = recent.get('accessionNumber', [])
            primary_documents = recent.get('primaryDocument', [])
            
            for i in range(len(forms)):
                form = forms[i]
                if filing_type and form != filing_type:
                    continue
                
                accession = accession_numbers[i].replace('-', '')
                filings.append({
                    'filing_type': form, 'filing_date': filing_dates[i],
                    'accession_number': accession_numbers[i],
                    'url': f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{primary_documents[i]}"
                           if i < len(primary_documents) else None
                })
            
            return filings[:100]
        except Exception as e:
            raise DataNotFoundError('filings', symbol, str(e))
