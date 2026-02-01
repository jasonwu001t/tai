"""
tai.core - Shared utilities and base classes

This module contains:
- BaseProvider: Root class for all providers
- ConfigLoader: Configuration management
- Cache: TTL-based caching
- Rate limiting and retry utilities
- Exception hierarchy
"""

from tai.core.base import BaseProvider
from tai.core.config import ConfigLoader
from tai.core.cache import Cache
from tai.core.rate_limiter import rate_limit
from tai.core.retry import create_session_with_retries
from tai.core.exceptions import (
    TaiError,
    AuthenticationError,
    BrokerError,
    DataNotFoundError,
    RateLimitError,
    ValidationError,
)

__all__ = [
    "BaseProvider",
    "ConfigLoader",
    "Cache",
    "rate_limit",
    "create_session_with_retries",
    "TaiError",
    "AuthenticationError",
    "BrokerError",
    "DataNotFoundError",
    "RateLimitError",
    "ValidationError",
]
