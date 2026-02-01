"""
tai.social.x - X (Twitter) social data

Note: Placeholder - requires X API access.
"""

from typing import Dict
import pandas as pd

from tai.social.abc import SocialProvider


class X(SocialProvider):
    """X (Twitter) social data provider. Placeholder implementation."""
    
    def __init__(self):
        self._api_key = None
    
    @property
    def name(self) -> str:
        return 'x'
    
    def is_authenticated(self) -> bool:
        return False
    
    def get_mentions(self, symbol: str, limit: int = 100) -> pd.DataFrame:
        raise NotImplementedError("X integration not implemented. Requires X API credentials.")
    
    def get_sentiment(self, symbol: str) -> Dict:
        raise NotImplementedError("X integration not implemented. Requires X API credentials.")
