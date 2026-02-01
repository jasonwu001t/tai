"""
tai.economic.fred - Federal Reserve Economic Data (FRED)
"""

from typing import Any, Optional, Dict
import pandas as pd

from tai.economic.abc import EconomicProvider
from tai.core.config import ConfigLoader
from tai.core.exceptions import AuthenticationError, DataNotFoundError


class Fred(EconomicProvider):
    """FRED economic data provider."""
    
    SERIES_CODES = {
        'gdp': 'GDP', 'cpi': 'CPIAUCSL', 'consumer_price_index': 'CPIAUCSL',
        'core_cpi': 'CORESTICKM159SFRBATL', 'federal_funds_rate': 'DFF',
        'unemployment_rate': 'UNRATE', 'mortgage_rate_30yr': 'MORTGAGE30US',
        'fed_total_assets': 'WALCL', 'm2': 'WM2NS', 'sp500': 'SP500',
    }
    
    def __init__(self):
        config = ConfigLoader()
        self._api_key = config.get_config('Fred', 'api_key')
        self._client = None
    
    @property
    def name(self) -> str:
        return 'fred'
    
    def is_authenticated(self) -> bool:
        return self._api_key is not None
    
    def _get_client(self):
        if self._client is None:
            if not self._api_key:
                raise AuthenticationError('fred', "Missing FRED API key")
            from fredapi import Fred as FredAPI
            self._client = FredAPI(self._api_key)
        return self._client
    
    def _resolve_series_id(self, series_id: str) -> str:
        return self.SERIES_CODES.get(series_id.lower(), series_id.upper())
    
    def get_series(self, series_id: str, start: Optional[str] = None, 
                   end: Optional[str] = None) -> pd.Series:
        client = self._get_client()
        code = self._resolve_series_id(series_id)
        
        try:
            return client.get_series(code, observation_start=start, observation_end=end).ffill()
        except Exception as e:
            raise DataNotFoundError('series', series_id, str(e))
    
    def get_latest(self, series_id: str) -> Any:
        client = self._get_client()
        code = self._resolve_series_id(series_id)
        
        try:
            series = client.get_series_latest_release(code)
            return series.iloc[-1] if len(series) > 0 else None
        except Exception as e:
            raise DataNotFoundError('series', series_id, str(e))
    
    def search(self, query: str) -> pd.DataFrame:
        return self._get_client().search(query)
