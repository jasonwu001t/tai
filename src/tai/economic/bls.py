"""
tai.economic.bls - Bureau of Labor Statistics data
"""

from typing import Any, Optional, List
import pandas as pd
from datetime import datetime
import requests

from tai.economic.abc import EconomicProvider
from tai.core.config import ConfigLoader
from tai.core.exceptions import DataNotFoundError


class BLS(EconomicProvider):
    """Bureau of Labor Statistics data provider."""
    
    BASE_URL = 'https://api.bls.gov/publicAPI/v2/timeseries/data/'
    
    SERIES_CODES = {
        'unemployment_rate': 'LNS14000000', 'cpi': 'CUUR0000SA0',
        'cpi_food': 'CUUR0000SAF1', 'cpi_energy': 'CUUR0000SA0E',
        'nonfarm_payrolls': 'CES0000000001',
    }
    
    def __init__(self, lookback_years: int = 10):
        config = ConfigLoader()
        self._api_key = config.get_config('BLS', 'api_key')
        self._lookback_years = lookback_years
        self._start_year = datetime.now().year - lookback_years
        self._end_year = datetime.now().year
    
    @property
    def name(self) -> str:
        return 'bls'
    
    def is_authenticated(self) -> bool:
        return self._api_key is not None
    
    def _resolve_series_id(self, series_id: str) -> str:
        return self.SERIES_CODES.get(series_id.lower(), series_id.upper())
    
    def get_series(self, series_id: str, start: Optional[str] = None, 
                   end: Optional[str] = None) -> pd.Series:
        code = self._resolve_series_id(series_id)
        start_year = int(start[:4]) if start else self._start_year
        end_year = int(end[:4]) if end else self._end_year
        
        try:
            all_data = []
            current_start = start_year
            
            while current_start <= end_year:
                current_end = min(current_start + 19, end_year)
                
                payload = {"seriesid": [code], "startyear": str(current_start), 
                           "endyear": str(current_end)}
                if self._api_key:
                    payload["registrationkey"] = self._api_key
                
                response = requests.post(self.BASE_URL, json=payload, 
                                        headers={'Content-type': 'application/json'})
                data = response.json()
                
                if data.get("status") == "REQUEST_SUCCEEDED":
                    for series in data['Results']['series']:
                        for item in series['data']:
                            if item['period'].startswith('M'):
                                month = int(item['period'][1:])
                                all_data.append({
                                    'date': pd.Timestamp(year=int(item['year']), month=month, day=1),
                                    'value': float(item['value'])
                                })
                
                current_start = current_end + 1
            
            if not all_data:
                raise DataNotFoundError('series', series_id, "No data returned")
            
            df = pd.DataFrame(all_data).sort_values('date').set_index('date')
            return df['value']
        except Exception as e:
            raise DataNotFoundError('series', series_id, str(e))
    
    def get_latest(self, series_id: str) -> Any:
        series = self.get_series(series_id)
        return series.iloc[-1] if len(series) > 0 else None
