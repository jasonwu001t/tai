"""
tai.broker.robinhood.auth - Robinhood authentication

Handles authentication with Robinhood API via robin_stocks.
"""

from typing import Any
from tai.core.config import ConfigLoader
from tai.core.auth import BaseAuth
from tai.core.exceptions import AuthenticationError


class RobinhoodAuth(BaseAuth):
    """
    Robinhood authentication handler.
    
    Loads credentials from environment variables or auth.ini:
        - ROBINHOOD_USERNAME or [Robinhood] username
        - ROBINHOOD_PASSWORD or [Robinhood] password
        - ROBINHOOD_PYOPT or [Robinhood] pyopt (TOTP secret for MFA)
    """
    
    @property
    def provider_name(self) -> str:
        return 'robinhood'
    
    def _load_credentials(self):
        """Load Robinhood credentials from config."""
        self.username = self.config.get_config('Robinhood', 'username')
        self.password = self.config.get_config('Robinhood', 'password')
        self.pyotp_secret = self.config.get_config('Robinhood', 'pyopt')
    
    def authenticate(self) -> Any:
        """Authenticate with Robinhood."""
        if not self.username or not self.password:
            raise AuthenticationError(
                'robinhood',
                "Missing Robinhood credentials. Set ROBINHOOD_USERNAME and ROBINHOOD_PASSWORD"
            )
        
        try:
            import robin_stocks.robinhood.authentication as ra
            import pyotp
            
            mfa_code = None
            if self.pyotp_secret:
                mfa_code = pyotp.TOTP(self.pyotp_secret).now()
            
            result = ra.login(
                username=self.username, password=self.password,
                store_session=True, mfa_code=mfa_code
            )
            
            if not result:
                raise AuthenticationError('robinhood', "Login failed")
            
            return result
        except AuthenticationError:
            raise
        except Exception as e:
            raise AuthenticationError('robinhood', f"Failed to authenticate: {e}")
    
    def logout(self):
        """Logout from Robinhood."""
        try:
            import robin_stocks.robinhood.authentication as ra
            ra.logout()
            self._authenticated = False
            self._client = None
        except Exception:
            pass
