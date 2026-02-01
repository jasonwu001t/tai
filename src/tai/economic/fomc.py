"""
tai.economic.fomc - Federal Open Market Committee data
"""

from typing import Any, Optional
import pandas as pd
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import io
import re
import calendar

from tai.economic.abc import EconomicProvider
from tai.core.exceptions import DataNotFoundError


class FOMC(EconomicProvider):
    """FOMC meeting dates and federal funds rate data provider."""
    
    def __init__(self, start_year: int = 2024):
        self._start_year = start_year
        self._meeting_months = [1, 3, 4, 6, 7, 9, 11, 12]
    
    @property
    def name(self) -> str:
        return 'fomc'
    
    def is_authenticated(self) -> bool:
        return True  # Public data
    
    def get_series(self, series_id: str, start: Optional[str] = None, 
                   end: Optional[str] = None) -> pd.Series:
        if series_id.lower() in ['federal_funds_rate', 'fed_funds_rate', 'ffr']:
            df = self.get_federal_funds_rate(start, end)
            return df.set_index('date')['federal_fund_rate']
        elif series_id.lower() in ['meeting_dates', 'meetings']:
            df = self.get_meeting_dates()
            return df['From Date']
        else:
            raise DataNotFoundError('series', series_id, "Available: federal_funds_rate, meeting_dates")
    
    def get_latest(self, series_id: str) -> Any:
        series = self.get_series(series_id)
        return series.iloc[-1] if len(series) > 0 else None
    
    def get_meeting_dates(self) -> pd.DataFrame:
        """Scrape FOMC meeting dates."""
        url = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
        
        try:
            response = requests.get(url)
            soup = BeautifulSoup(response.content, "html.parser")
            
            dates = [item.get_text(strip=True) for item in soup.select(".fomc-meeting__date")]
            df = pd.DataFrame(dates, columns=["Meeting Date"])
            
            # Process dates
            current_year = self._start_year
            from_dates, to_dates = [], []
            
            for i, date in enumerate(df["Meeting Date"]):
                month = self._meeting_months[i % len(self._meeting_months)]
                days = re.findall(r'\d+', date)
                
                if not days:
                    from_dates.append(None)
                    to_dates.append(None)
                    continue
                
                start_day = min(int(days[0]), calendar.monthrange(current_year, month)[1])
                start_date = datetime(current_year, month, start_day)
                
                if len(days) > 1:
                    end_day = int(days[1])
                    if end_day < start_day:
                        next_month = month + 1 if month < 12 else 1
                        next_year = current_year if next_month > 1 else current_year + 1
                        end_date = datetime(next_year, next_month, end_day)
                    else:
                        end_date = datetime(current_year, month, min(end_day, calendar.monthrange(current_year, month)[1]))
                else:
                    end_date = start_date
                
                from_dates.append(start_date.strftime('%Y-%m-%d'))
                to_dates.append(end_date.strftime('%Y-%m-%d'))
                
                if month == 12:
                    current_year += 1
            
            df['From Date'] = from_dates
            df['To Date'] = to_dates
            return df
        except Exception as e:
            raise DataNotFoundError('meeting_dates', 'fomc', str(e))
    
    def get_federal_funds_rate(self, start: Optional[str] = None, end: Optional[str] = None) -> pd.DataFrame:
        """Get historical federal funds rate."""
        start = start or "1960-01-01"
        end = end or datetime.now().strftime("%Y-%m-%d")
        
        from_fmt = datetime.strptime(start, "%Y-%m-%d").strftime("%m/%d/%Y")
        to_fmt = datetime.strptime(end, "%Y-%m-%d").strftime("%m/%d/%Y")
        
        url = (f"https://www.federalreserve.gov/datadownload/Output.aspx?"
               f"rel=H15&series=8e83f7f17c5cea4d190d85ae6737639f"
               f"&from={from_fmt}&to={to_fmt}&filetype=csv&label=include&layout=seriescolumn")
        
        try:
            response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            
            df = pd.read_csv(io.StringIO(response.text), skiprows=5)
            df = df.rename(columns={"Time Period": "date", "RIFSPFF_N.WW": "federal_fund_rate"})
            df = df[['date', 'federal_fund_rate']]
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df['federal_fund_rate'] = pd.to_numeric(df['federal_fund_rate'], errors='coerce')
            return df.dropna()
        except Exception as e:
            raise DataNotFoundError('federal_funds_rate', 'fomc', str(e))
