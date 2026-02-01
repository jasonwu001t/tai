"""
tai.core.retry - Retry utilities with backoff

Provides utilities for creating resilient HTTP sessions and retry logic.
"""

import time
from functools import wraps
from typing import Callable, Any, Tuple, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def create_session_with_retries(
    retries: int = 3,
    backoff_factor: float = 1.0,
    status_forcelist: Tuple[int, ...] = (429, 500, 502, 503, 504),
    allowed_methods: Tuple[str, ...] = ("HEAD", "GET", "OPTIONS", "POST"),
) -> requests.Session:
    """
    Create a requests session with automatic retry support.
    
    Usage:
        session = create_session_with_retries()
        response = session.get('https://api.example.com/data')
    
    Args:
        retries: Number of retries (default: 3)
        backoff_factor: Backoff factor for retry delays (default: 1.0)
        status_forcelist: HTTP status codes to retry on
        allowed_methods: HTTP methods to retry
    
    Returns:
        requests.Session with retry configuration
    """
    session = requests.Session()
    retry_strategy = Retry(
        total=retries,
        status_forcelist=status_forcelist,
        allowed_methods=allowed_methods,
        backoff_factor=backoff_factor
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def retry_with_backoff(
    max_retries: int = 3,
    backoff_factor: float = 1.0,
    exceptions: Tuple[type, ...] = (Exception,),
    on_retry: Optional[Callable[[Exception, int], None]] = None
):
    """
    Decorator to retry a function with exponential backoff.
    
    Usage:
        @retry_with_backoff(max_retries=3, backoff_factor=2.0)
        def call_api():
            return requests.get('https://api.example.com')
    
    Args:
        max_retries: Maximum number of retry attempts
        backoff_factor: Multiplier for delay between retries
        exceptions: Tuple of exception types to catch and retry
        on_retry: Optional callback called on each retry (exception, attempt)
    
    Returns:
        Decorated function with retry logic
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < max_retries:
                        # Calculate delay with exponential backoff
                        delay = backoff_factor * (2 ** attempt)
                        
                        if on_retry:
                            on_retry(e, attempt + 1)
                        
                        time.sleep(delay)
                    else:
                        raise
            
            # Should not reach here, but raise if we do
            raise last_exception
        
        return wrapper
    return decorator
