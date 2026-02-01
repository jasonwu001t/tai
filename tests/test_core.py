"""
Tests for tai.core module.

Tests all core utilities: base classes, config, cache, rate limiter, retry, exceptions.
"""

import pytest
import time
import requests
from unittest.mock import Mock, patch, MagicMock


# ============ CACHE TESTS ============

class TestCache:
    """Tests for Cache class."""
    
    def test_cache_init_default_ttl(self):
        """Test cache initializes with default TTL."""
        from tai.core.cache import Cache
        
        cache = Cache()
        assert cache.ttl == 3600
    
    def test_cache_init_custom_ttl(self):
        """Test cache initializes with custom TTL."""
        from tai.core.cache import Cache
        
        cache = Cache(ttl=1800)
        assert cache.ttl == 1800
    
    def test_cache_set_and_get(self):
        """Test basic set and get operations."""
        from tai.core.cache import Cache
        
        cache = Cache(ttl=3600)
        cache.set('key1', {'data': 'value'})
        
        result = cache.get('key1')
        assert result == {'data': 'value'}
    
    def test_cache_get_nonexistent(self):
        """Test getting a nonexistent key."""
        from tai.core.cache import Cache
        
        cache = Cache()
        assert cache.get('nonexistent') is None
    
    def test_cache_expiration(self):
        """Test that cache entries expire."""
        from tai.core.cache import Cache
        
        cache = Cache(ttl=1)  # 1 second TTL
        cache.set('key1', 'value')
        
        # Should exist immediately
        assert cache.get('key1') == 'value'
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Should be expired
        assert cache.get('key1') is None
    
    def test_cache_delete_existing(self):
        """Test deleting an existing key."""
        from tai.core.cache import Cache
        
        cache = Cache()
        cache.set('key1', 'value')
        
        assert cache.delete('key1') is True
        assert cache.get('key1') is None
    
    def test_cache_delete_nonexistent(self):
        """Test deleting a nonexistent key."""
        from tai.core.cache import Cache
        
        cache = Cache()
        assert cache.delete('nonexistent') is False
    
    def test_cache_clear(self):
        """Test clearing all cache."""
        from tai.core.cache import Cache
        
        cache = Cache()
        cache.set('key1', 'value1')
        cache.set('key2', 'value2')
        cache.set('key3', 'value3')
        
        cache.clear()
        
        assert cache.get('key1') is None
        assert cache.get('key2') is None
        assert cache.get('key3') is None
        assert cache.size() == 0
    
    def test_cache_has_existing(self):
        """Test has method for existing key."""
        from tai.core.cache import Cache
        
        cache = Cache()
        cache.set('key1', 'value')
        
        assert cache.has('key1') is True
    
    def test_cache_has_nonexistent(self):
        """Test has method for nonexistent key."""
        from tai.core.cache import Cache
        
        cache = Cache()
        assert cache.has('nonexistent') is False
    
    def test_cache_size(self):
        """Test size method."""
        from tai.core.cache import Cache
        
        cache = Cache()
        assert cache.size() == 0
        
        cache.set('key1', 'value1')
        assert cache.size() == 1
        
        cache.set('key2', 'value2')
        assert cache.size() == 2
    
    def test_cache_cleanup(self):
        """Test cleanup removes expired entries."""
        from tai.core.cache import Cache
        
        cache = Cache(ttl=1)
        cache.set('key1', 'value1')
        cache.set('key2', 'value2')
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Add a new entry (not expired)
        cache._cache['key3'] = (time.time(), 'value3')
        
        cache.cleanup()
        
        # Expired entries should be removed
        assert 'key1' not in cache._cache
        assert 'key2' not in cache._cache
        # New entry should remain
        assert 'key3' in cache._cache


# ============ CONFIG LOADER TESTS ============

class TestConfigLoader:
    """Tests for ConfigLoader class."""
    
    def test_config_loader_init(self):
        """Test ConfigLoader initialization."""
        from tai.core.config import ConfigLoader
        
        config = ConfigLoader()
        assert config.config_file == 'auth.ini'
    
    def test_config_loader_custom_file(self):
        """Test ConfigLoader with custom config file."""
        from tai.core.config import ConfigLoader
        
        config = ConfigLoader(config_file='custom.ini')
        assert config.config_file == 'custom.ini'
    
    def test_config_loader_env_priority(self, monkeypatch):
        """Test that environment variables take priority."""
        from tai.core.config import ConfigLoader
        
        monkeypatch.setenv('TEST_API_KEY', 'env-value')
        
        config = ConfigLoader()
        value = config.get_config('Test', 'api_key')
        
        assert value == 'env-value'
    
    def test_config_loader_env_uppercase(self, monkeypatch):
        """Test environment variable key format."""
        from tai.core.config import ConfigLoader
        
        monkeypatch.setenv('ALPACA_SECRET_KEY', 'my-secret')
        
        config = ConfigLoader()
        value = config.get_config('Alpaca', 'secret_key')
        
        assert value == 'my-secret'
    
    def test_config_loader_missing_key(self):
        """Test handling of missing keys."""
        from tai.core.config import ConfigLoader
        
        config = ConfigLoader()
        value = config.get_config('NonExistent', 'key')
        
        assert value is None
    
    def test_has_config_true(self, monkeypatch):
        """Test has_config returns True for existing config."""
        from tai.core.config import ConfigLoader
        
        monkeypatch.setenv('TEST_VALUE', 'exists')
        
        config = ConfigLoader()
        assert config.has_config('Test', 'value') is True
    
    def test_has_config_false(self):
        """Test has_config returns False for missing config."""
        from tai.core.config import ConfigLoader
        
        config = ConfigLoader()
        assert config.has_config('NonExistent', 'key') is False
    
    def test_get_section_empty(self):
        """Test get_section returns empty dict for missing section."""
        from tai.core.config import ConfigLoader
        
        config = ConfigLoader()
        section = config.get_section('NonExistent')
        
        assert section == {}
    
    def test_get_config_path(self):
        """Test get_config_path returns correct path."""
        from tai.core.config import ConfigLoader
        import os
        
        config = ConfigLoader()
        path = config.get_config_path()
        
        assert path.endswith('auth.ini')
        assert 'core' in path


# ============ EXCEPTIONS TESTS ============

class TestExceptions:
    """Tests for custom exceptions."""
    
    def test_tai_error_basic(self):
        """Test basic TaiError."""
        from tai.core.exceptions import TaiError
        
        error = TaiError("Test error")
        
        assert error.message == "Test error"
        assert error.details == {}
        assert str(error) == "Test error"
    
    def test_tai_error_with_details(self):
        """Test TaiError with details."""
        from tai.core.exceptions import TaiError
        
        error = TaiError("Test error", {"key": "value", "code": 500})
        
        assert error.message == "Test error"
        assert error.details == {"key": "value", "code": 500}
        assert "key" in str(error)
    
    def test_authentication_error(self):
        """Test AuthenticationError."""
        from tai.core.exceptions import AuthenticationError
        
        error = AuthenticationError("alpaca")
        
        assert error.provider == "alpaca"
        assert "alpaca" in str(error)
        assert "Authentication failed" in str(error)
    
    def test_authentication_error_custom_message(self):
        """Test AuthenticationError with custom message."""
        from tai.core.exceptions import AuthenticationError
        
        error = AuthenticationError("alpaca", "Invalid API key")
        
        assert "Invalid API key" in str(error)
    
    def test_broker_error(self):
        """Test BrokerError."""
        from tai.core.exceptions import BrokerError
        
        error = BrokerError("alpaca", "get_quote", "API error")
        
        assert error.broker == "alpaca"
        assert error.operation == "get_quote"
        assert "alpaca" in str(error)
    
    def test_data_not_found_error(self):
        """Test DataNotFoundError."""
        from tai.core.exceptions import DataNotFoundError
        
        error = DataNotFoundError("historical", "AAPL")
        
        assert error.data_type == "historical"
        assert error.identifier == "AAPL"
        assert "AAPL" in str(error)
    
    def test_rate_limit_error(self):
        """Test RateLimitError."""
        from tai.core.exceptions import RateLimitError
        
        error = RateLimitError("fred", retry_after=60)
        
        assert error.provider == "fred"
        assert error.retry_after == 60
        assert "fred" in str(error)
    
    def test_validation_error(self):
        """Test ValidationError."""
        from tai.core.exceptions import ValidationError
        
        error = ValidationError("qty", -100)
        
        assert error.field == "qty"
        assert error.value == -100
        assert "qty" in str(error)
    
    def test_order_error(self):
        """Test OrderError."""
        from tai.core.exceptions import OrderError
        
        error = OrderError("alpaca", order_id="12345")
        
        assert error.broker == "alpaca"
        assert error.order_id == "12345"
    
    def test_connection_error(self):
        """Test ConnectionError."""
        from tai.core.exceptions import ConnectionError
        
        error = ConnectionError("ib")
        
        assert error.provider == "ib"
        assert "Connection failed" in str(error)


# ============ RATE LIMITER TESTS ============

class TestRateLimiter:
    """Tests for rate limiting utilities."""
    
    def test_rate_limit_decorator(self):
        """Test rate_limit decorator basic functionality."""
        from tai.core.rate_limiter import rate_limit
        
        call_count = [0]
        
        @rate_limit(max_calls_per_second=100)
        def test_func():
            call_count[0] += 1
            return True
        
        for _ in range(5):
            result = test_func()
            assert result is True
        
        assert call_count[0] == 5
    
    def test_rate_limit_decorator_timing(self):
        """Test rate_limit decorator enforces timing."""
        from tai.core.rate_limiter import rate_limit
        
        call_times = []
        
        @rate_limit(max_calls_per_second=5)  # 200ms between calls
        def test_func():
            call_times.append(time.time())
            return True
        
        for _ in range(3):
            test_func()
        
        # Check intervals
        if len(call_times) >= 2:
            interval = call_times[1] - call_times[0]
            assert interval >= 0.15  # At least 150ms (with some tolerance)
    
    def test_rate_limiter_class_init(self):
        """Test RateLimiter class initialization."""
        from tai.core.rate_limiter import RateLimiter
        
        limiter = RateLimiter(max_calls_per_second=10)
        
        assert limiter.max_calls_per_second == 10
        assert limiter.min_interval == 0.1
        assert limiter.last_called == 0.0
    
    def test_rate_limiter_wait(self):
        """Test RateLimiter wait method."""
        from tai.core.rate_limiter import RateLimiter
        
        limiter = RateLimiter(max_calls_per_second=10)
        
        start = time.time()
        limiter.wait()
        limiter.wait()
        elapsed = time.time() - start
        
        # Should have at least one interval delay
        assert elapsed >= 0.09
    
    def test_rate_limiter_reset(self):
        """Test RateLimiter reset method."""
        from tai.core.rate_limiter import RateLimiter
        
        limiter = RateLimiter(max_calls_per_second=10)
        limiter.wait()
        
        assert limiter.last_called > 0
        
        limiter.reset()
        
        assert limiter.last_called == 0.0


# ============ RETRY TESTS ============

class TestRetry:
    """Tests for retry utilities."""
    
    def test_create_session_with_retries_default(self):
        """Test create_session_with_retries with defaults."""
        from tai.core.retry import create_session_with_retries
        
        session = create_session_with_retries()
        
        assert isinstance(session, requests.Session)
    
    def test_create_session_with_retries_custom(self):
        """Test create_session_with_retries with custom params."""
        from tai.core.retry import create_session_with_retries
        
        session = create_session_with_retries(
            retries=5,
            backoff_factor=2.0,
            status_forcelist=(500, 502, 503),
        )
        
        assert isinstance(session, requests.Session)
    
    def test_retry_with_backoff_success(self):
        """Test retry_with_backoff decorator on successful call."""
        from tai.core.retry import retry_with_backoff
        
        call_count = [0]
        
        @retry_with_backoff(max_retries=3)
        def successful_func():
            call_count[0] += 1
            return "success"
        
        result = successful_func()
        
        assert result == "success"
        assert call_count[0] == 1  # Only called once
    
    def test_retry_with_backoff_retries(self):
        """Test retry_with_backoff decorator retries on failure."""
        from tai.core.retry import retry_with_backoff
        
        call_count = [0]
        
        @retry_with_backoff(max_retries=3, backoff_factor=0.01)
        def failing_then_success():
            call_count[0] += 1
            if call_count[0] < 3:
                raise ValueError("Temporary error")
            return "success"
        
        result = failing_then_success()
        
        assert result == "success"
        assert call_count[0] == 3  # Called 3 times
    
    def test_retry_with_backoff_max_retries_exceeded(self):
        """Test retry_with_backoff raises after max retries."""
        from tai.core.retry import retry_with_backoff
        
        call_count = [0]
        
        @retry_with_backoff(max_retries=2, backoff_factor=0.01)
        def always_fails():
            call_count[0] += 1
            raise ValueError("Always fails")
        
        with pytest.raises(ValueError, match="Always fails"):
            always_fails()
        
        assert call_count[0] == 3  # Initial + 2 retries
    
    def test_retry_with_backoff_callback(self):
        """Test retry_with_backoff calls on_retry callback."""
        from tai.core.retry import retry_with_backoff
        
        retry_calls = []
        
        def on_retry(exception, attempt):
            retry_calls.append((str(exception), attempt))
        
        @retry_with_backoff(max_retries=2, backoff_factor=0.01, on_retry=on_retry)
        def failing_func():
            raise ValueError("Test error")
        
        with pytest.raises(ValueError):
            failing_func()
        
        assert len(retry_calls) == 2
        assert retry_calls[0][1] == 1  # First retry
        assert retry_calls[1][1] == 2  # Second retry


# ============ BASE PROVIDER TESTS ============

class TestBaseProvider:
    """Tests for BaseProvider abstract class."""
    
    def test_base_provider_is_abstract(self):
        """Test that BaseProvider cannot be instantiated directly."""
        from tai.core.base import BaseProvider
        
        with pytest.raises(TypeError):
            BaseProvider()
    
    def test_base_provider_implementation(self):
        """Test that BaseProvider can be subclassed properly."""
        from tai.core.base import BaseProvider
        
        class TestProvider(BaseProvider):
            @property
            def name(self) -> str:
                return 'test'
            
            def is_authenticated(self) -> bool:
                return True
        
        provider = TestProvider()
        
        assert provider.name == 'test'
        assert provider.is_authenticated() is True
    
    def test_base_provider_health_check(self):
        """Test BaseProvider health_check method."""
        from tai.core.base import BaseProvider
        
        class TestProvider(BaseProvider):
            @property
            def name(self) -> str:
                return 'test_provider'
            
            def is_authenticated(self) -> bool:
                return True
        
        provider = TestProvider()
        health = provider.health_check()
        
        assert health['provider'] == 'test_provider'
        assert health['authenticated'] is True
    
    def test_base_provider_repr(self):
        """Test BaseProvider __repr__ method."""
        from tai.core.base import BaseProvider
        
        class TestProvider(BaseProvider):
            @property
            def name(self) -> str:
                return 'test'
            
            def is_authenticated(self) -> bool:
                return False
        
        provider = TestProvider()
        repr_str = repr(provider)
        
        assert 'TestProvider' in repr_str
        assert 'test' in repr_str


# ============ BASE AUTH TESTS ============

class TestBaseAuth:
    """Tests for BaseAuth abstract class."""
    
    def test_base_auth_is_abstract(self):
        """Test that BaseAuth cannot be instantiated directly."""
        from tai.core.auth import BaseAuth
        
        with pytest.raises(TypeError):
            BaseAuth()
    
    def test_base_auth_implementation(self):
        """Test that BaseAuth can be subclassed."""
        from tai.core.auth import BaseAuth
        
        class TestAuth(BaseAuth):
            @property
            def provider_name(self) -> str:
                return 'test'
            
            def _load_credentials(self):
                self.api_key = 'test-key'
            
            def authenticate(self):
                return Mock()
        
        auth = TestAuth()
        
        assert auth.provider_name == 'test'
        assert auth.api_key == 'test-key'
    
    def test_base_auth_get_client(self):
        """Test BaseAuth get_client method."""
        from tai.core.auth import BaseAuth
        
        mock_client = Mock()
        
        class TestAuth(BaseAuth):
            @property
            def provider_name(self) -> str:
                return 'test'
            
            def _load_credentials(self):
                pass
            
            def authenticate(self):
                return mock_client
        
        auth = TestAuth()
        
        # First call should authenticate
        client = auth.get_client()
        assert client is mock_client
        assert auth.is_authenticated is True
        
        # Second call should return cached client
        client2 = auth.get_client()
        assert client2 is mock_client
    
    def test_base_auth_reset(self):
        """Test BaseAuth reset method."""
        from tai.core.auth import BaseAuth
        
        class TestAuth(BaseAuth):
            @property
            def provider_name(self) -> str:
                return 'test'
            
            def _load_credentials(self):
                pass
            
            def authenticate(self):
                return Mock()
        
        auth = TestAuth()
        auth.get_client()  # Authenticate
        
        assert auth.is_authenticated is True
        
        auth.reset()
        
        assert auth.is_authenticated is False
        assert auth._client is None
