"""
tai.broker.ib.auth - Interactive Brokers authentication

Handles connection to Interactive Brokers via ib_insync.
"""

from typing import Any
from tai.core.config import ConfigLoader
from tai.core.auth import BaseAuth
from tai.core.exceptions import AuthenticationError


class IBAuth(BaseAuth):
    """
    Interactive Brokers connection handler.
    
    Loads connection settings from environment variables or auth.ini:
        - IB_HOST or [IB] host (default: 127.0.0.1)
        - IB_PORT or [IB] port (default: 7497 for paper, 7496 for live)
        - IB_CLIENT_ID or [IB] client_id
    """
    
    @property
    def provider_name(self) -> str:
        return 'ib'
    
    def _load_credentials(self):
        self.host = self.config.get_config('IB', 'host') or '127.0.0.1'
        self.port = int(self.config.get_config('IB', 'port') or 7497)
        self.client_id = int(self.config.get_config('IB', 'client_id') or 1)
    
    def authenticate(self) -> Any:
        try:
            from ib_insync import IB, util
            import logging
            
            logging.getLogger('ib_insync').setLevel(logging.ERROR)
            util.startLoop()
            
            ib = IB()
            ib.connect(self.host, self.port, clientId=self.client_id)
            return ib
        except Exception as e:
            raise AuthenticationError('ib', f"Failed to connect to IB: {e}")
    
    def disconnect(self):
        if self._client:
            try:
                self._client.disconnect()
            except Exception:
                pass
            self._client = None
            self._authenticated = False
