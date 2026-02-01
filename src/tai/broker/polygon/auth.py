"""
tai.broker.polygon.auth - Polygon.io authentication

Handles authentication with Polygon.io API.
"""

from typing import Any
from tai.core.config import ConfigLoader
from tai.core.auth import BaseAuth
from tai.core.exceptions import AuthenticationError


class PolygonAuth(BaseAuth):
    """
    Polygon.io authentication handler.
    
    Loads API key from environment variables or auth.ini:
        - POLYGON_API_KEY or [Polygon] api_key
    """
    
    @property
    def provider_name(self) -> str:
        return 'polygon'
    
    def _load_credentials(self):
        self.api_key = self.config.get_config('Polygon', 'api_key')
    
    def authenticate(self) -> Any:
        if not self.api_key:
            raise AuthenticationError(
                'polygon', "Missing Polygon API key. Set POLYGON_API_KEY environment variable"
            )
        
        try:
            from polygon import RESTClient
            return RESTClient(self.api_key)
        except Exception as e:
            raise AuthenticationError('polygon', f"Failed to initialize client: {e}")
