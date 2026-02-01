"""
tai.economic.abc - Abstract base class for economic data providers
"""

from abc import abstractmethod
from typing import Any, Optional
import pandas as pd

from tai.core.base import BaseProvider


class EconomicProvider(BaseProvider):
    """Base class for economic data providers (FRED, BLS, Treasury, FOMC)."""
    
    @abstractmethod
    def get_series(self, series_id: str, start: Optional[str] = None, 
                   end: Optional[str] = None) -> pd.Series:
        """Get economic data series."""
        pass
    
    @abstractmethod
    def get_latest(self, series_id: str) -> Any:
        """Get latest value for a series."""
        pass
    
    def search(self, query: str) -> pd.DataFrame:
        """Search for available series."""
        raise NotImplementedError("search not implemented for this provider")
