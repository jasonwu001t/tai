"""
tai.social.abc - Abstract base class for social media data providers
"""

from abc import abstractmethod
from typing import Dict
import pandas as pd

from tai.core.base import BaseProvider


class SocialProvider(BaseProvider):
    """Base class for social media data providers (X, Reddit, etc.)."""
    
    @abstractmethod
    def get_mentions(self, symbol: str, limit: int = 100) -> pd.DataFrame:
        """Get social mentions for a symbol."""
        pass
    
    @abstractmethod
    def get_sentiment(self, symbol: str) -> Dict:
        """Get sentiment analysis for a symbol."""
        pass
