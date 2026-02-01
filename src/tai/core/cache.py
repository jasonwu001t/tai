"""
tai.core.cache - TTL-based caching utilities

Provides a simple in-memory cache with time-to-live (TTL) support.
"""

import time
from typing import Any, Optional, Dict


class Cache:
    """
    Simple in-memory cache with TTL support.
    
    Usage:
        cache = Cache(ttl=3600)  # 1 hour TTL
        
        # Set a value
        cache.set('key', {'data': 'value'})
        
        # Get a value (returns None if expired or not found)
        data = cache.get('key')
        
        # Clear all cached data
        cache.clear()
    """
    
    def __init__(self, ttl: int = 3600):
        """
        Initialize cache.
        
        Args:
            ttl: Time-to-live in seconds (default: 3600 = 1 hour)
        """
        self._cache: Dict[str, tuple] = {}
        self.ttl = ttl
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get item from cache if not expired.
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None if expired/not found
        """
        if key in self._cache:
            timestamp, data = self._cache[key]
            if time.time() - timestamp < self.ttl:
                return data
            else:
                # Expired - remove from cache
                del self._cache[key]
        return None
    
    def set(self, key: str, data: Any):
        """
        Set item in cache with current timestamp.
        
        Args:
            key: Cache key
            data: Data to cache
        """
        self._cache[key] = (time.time(), data)
    
    def delete(self, key: str) -> bool:
        """
        Delete item from cache.
        
        Args:
            key: Cache key
        
        Returns:
            True if item was deleted, False if not found
        """
        if key in self._cache:
            del self._cache[key]
            return True
        return False
    
    def clear(self):
        """Clear all cached data."""
        self._cache.clear()
    
    def has(self, key: str) -> bool:
        """
        Check if key exists in cache and is not expired.
        
        Args:
            key: Cache key
        
        Returns:
            True if key exists and is not expired
        """
        return self.get(key) is not None
    
    def size(self) -> int:
        """
        Get number of items in cache.
        
        Note: May include expired items that haven't been cleaned up.
        """
        return len(self._cache)
    
    def cleanup(self):
        """Remove all expired items from cache."""
        current_time = time.time()
        expired_keys = [
            key for key, (timestamp, _) in self._cache.items()
            if current_time - timestamp >= self.ttl
        ]
        for key in expired_keys:
            del self._cache[key]
