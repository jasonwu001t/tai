"""
tai.economic.treasury - Treasury yield data
"""

from typing import Any, Optional
import pandas as pd
from datetime import datetime
import requests

from tai.economic.abc import EconomicProvider
from tai.core.exceptions import DataNotFoundError


class Treasury(EconomicProvider):
    """Treasury yield data provider."""
    
    BASE_URL = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView"
    
    YIELD_COLUMNS = {
        '1mo': '1 Mo', '2mo': '2 Mo', '3mo': '3 Mo', '4mo': '4 Mo', '6mo': '6 Mo',
        '1yr': '1 Yr', '2yr': '2 Yr', '3yr': '3 Yr', '5yr': '5 Yr', '7yr': '7 Yr',
        '10yr': '10 Yr', '20yr': '20 Yr', '30yr': '30 Yr',
    }
    
    @property
    def name(self) -> str:
        return 'treasury'
    
    def is_authenticated(self) -> bool:
        return True  # Public data
    
    def get_series(self, series_id: str, start: Optional[str] = None, 
                   end: Optional[str] = None) -> pd.Series:
        column = self.YIELD_COLUMNS.get(series_id.lower())
        if not column:
            raise DataNotFoundError('series', series_id, f"Available: {list(self.YIELD_COLUMNS.keys())}")
        
        start_year = int(start[:4]) if start else 2020
        end_year = int(end[:4]) if end else datetime.now().year
        
        try:
            df = self.get_yield_curve_historical(start_year, end_year)
            df['Date'] = pd.to_datetime(df['Date'])
            
            if start:
                df = df[df['Date'] >= start]
            if end:
                df = df[df['Date'] <= end]
            
            return df.set_index('Date')[column]
        except Exception as e:
            raise DataNotFoundError('series', series_id, str(e))
    
    def get_latest(self, series_id: str) -> Any:
        series = self.get_series(series_id)
        return series.iloc[-1] if len(series) > 0 else None
    
    def get_yield_curve(self, year: int) -> pd.DataFrame:
        """Get Treasury yield curve for a specific year."""
        url = f"{self.BASE_URL}?type=daily_treasury_yield_curve&field_tdr_date_value={year}"
        
        try:
            response = requests.get(url)
            tables = pd.read_html(response.content)
            
            if not tables:
                raise DataNotFoundError('yield_curve', str(year), "No data found")
            
            df = tables[0]
            columns = ['Date'] + list(self.YIELD_COLUMNS.values())
            return df[[c for c in columns if c in df.columns]]
        except Exception as e:
            raise DataNotFoundError('yield_curve', str(year), str(e))
    
    def get_yield_curve_historical(self, start_year: int = 1990, end_year: int = None) -> pd.DataFrame:
        """Get historical Treasury yield curve."""
        if end_year is None:
            end_year = datetime.now().year
        
        all_data = []
        for year in range(start_year, end_year + 1):
            try:
                all_data.append(self.get_yield_curve(year))
            except DataNotFoundError:
                continue
        
        if not all_data:
            raise DataNotFoundError('yield_curve', f"{start_year}-{end_year}", "No data found")
        
        return pd.concat(all_data, ignore_index=True)
