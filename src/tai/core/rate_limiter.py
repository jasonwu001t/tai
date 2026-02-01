"""
tai.core.rate_limiter - Rate limiting utilities

Provides decorators and utilities for rate limiting API calls.
"""

import time
from functools import wraps
from typing import Callable, Any


def rate_limit(max_calls_per_second: int = 10):
    """
    Decorator to enforce rate limiting on function calls.
    
    Ensures that the decorated function is not called more than
    max_calls_per_second times per second.
    
    Usage:
        @rate_limit(max_calls_per_second=10)
        def call_api():
            return requests.get('https://api.example.com')
    
    Args:
        max_calls_per_second: Maximum number of calls per second
    
    Returns:
        Decorated function with rate limiting
    """
    def decorator(func: Callable) -> Callable:
        last_called = [0.0]
        min_interval = 1.0 / max_calls_per_second
        
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed
            if left_to_wait > 0:
                time.sleep(left_to_wait)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        
        return wrapper
    return decorator


class RateLimiter:
    """
    Class-based rate limiter for more control.
    
    Usage:
        limiter = RateLimiter(max_calls_per_second=10)
        
        for item in items:
            limiter.wait()  # Wait if necessary
            call_api(item)
    """
    
    def __init__(self, max_calls_per_second: int = 10):
        """
        Initialize rate limiter.
        
        Args:
            max_calls_per_second: Maximum calls per second
        """
        self.max_calls_per_second = max_calls_per_second
        self.min_interval = 1.0 / max_calls_per_second
        self.last_called = 0.0
    
    def wait(self):
        """Wait if necessary to respect rate limit."""
        elapsed = time.time() - self.last_called
        left_to_wait = self.min_interval - elapsed
        if left_to_wait > 0:
            time.sleep(left_to_wait)
        self.last_called = time.time()
    
    def reset(self):
        """Reset the rate limiter."""
        self.last_called = 0.0
