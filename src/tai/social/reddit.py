"""
tai.social.reddit - Reddit social data

Note: Placeholder - requires Reddit API access.
"""

from typing import Dict
import pandas as pd

from tai.social.abc import SocialProvider


class Reddit(SocialProvider):
    """Reddit social data provider. Placeholder implementation."""
    
    def __init__(self):
        self._client_id = None
    
    @property
    def name(self) -> str:
        return 'reddit'
    
    def is_authenticated(self) -> bool:
        return False
    
    def get_mentions(self, symbol: str, limit: int = 100) -> pd.DataFrame:
        raise NotImplementedError("Reddit integration not implemented. Requires Reddit API credentials.")
    
    def get_sentiment(self, symbol: str) -> Dict:
        raise NotImplementedError("Reddit integration not implemented. Requires Reddit API credentials.")
