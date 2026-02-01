"""
tai.fundamental.abc - Abstract base class for fundamental data providers
"""

from abc import abstractmethod
from typing import Dict, List, Optional

from tai.core.base import BaseProvider


class FundamentalProvider(BaseProvider):
    """Base class for fundamental data providers (SEC, etc.)."""
    
    @abstractmethod
    def get_fundamentals(self, symbol: str) -> Dict:
        """Get company fundamentals."""
        pass
    
    @abstractmethod
    def get_filings(self, symbol: str, filing_type: Optional[str] = None) -> List[Dict]:
        """Get company filings."""
        pass
    
    def get_financial_statements(self, symbol: str, statement_type: str = 'income') -> Dict:
        """Get financial statements."""
        raise NotImplementedError("get_financial_statements not implemented")
