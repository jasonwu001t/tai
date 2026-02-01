"""
Tests for tai.social module - Social media data providers.

Tests for X (Twitter) and Reddit providers.
Note: These providers are currently placeholders.
"""

import pytest
from unittest.mock import Mock, patch
import pandas as pd


class TestSocialProviderABC:
    """Tests for SocialProvider abstract base class."""
    
    def test_social_provider_import(self):
        """Test SocialProvider can be imported."""
        from tai.social.abc import SocialProvider
        
        assert SocialProvider is not None
    
    def test_social_provider_is_abstract(self):
        """Test that SocialProvider cannot be instantiated directly."""
        from tai.social.abc import SocialProvider
        
        with pytest.raises(TypeError):
            SocialProvider()
    
    def test_social_provider_implementation(self, mock_social_mentions, mock_sentiment_data):
        """Test that SocialProvider can be subclassed."""
        from tai.social.abc import SocialProvider
        
        class TestSocial(SocialProvider):
            @property
            def name(self) -> str:
                return 'test_social'
            
            def is_authenticated(self) -> bool:
                return True
            
            def get_mentions(self, symbol, limit=100):
                return mock_social_mentions
            
            def get_sentiment(self, symbol):
                return mock_sentiment_data
        
        provider = TestSocial()
        
        assert provider.name == 'test_social'
        
        mentions = provider.get_mentions('AAPL')
        assert len(mentions) == 3
        
        sentiment = provider.get_sentiment('AAPL')
        assert sentiment['overall_sentiment'] == 0.65


class TestXProvider:
    """Tests for X (Twitter) social data provider."""
    
    def test_x_import(self):
        """Test X can be imported."""
        from tai.social.x import X
        
        assert X is not None
    
    def test_x_name(self):
        """Test X name property."""
        from tai.social.x import X
        
        with patch.object(X, '__init__', lambda self: None):
            x = X()
            assert x.name == 'x'
    
    def test_x_inherits_social_provider(self):
        """Test X inherits from SocialProvider."""
        from tai.social.x import X
        from tai.social.abc import SocialProvider
        
        assert issubclass(X, SocialProvider)
    
    def test_x_get_mentions_not_implemented(self):
        """Test X get_mentions raises NotImplementedError (placeholder)."""
        from tai.social.x import X
        
        x = X()
        
        with pytest.raises(NotImplementedError):
            x.get_mentions('AAPL')
    
    def test_x_get_sentiment_not_implemented(self):
        """Test X get_sentiment raises NotImplementedError (placeholder)."""
        from tai.social.x import X
        
        x = X()
        
        with pytest.raises(NotImplementedError):
            x.get_sentiment('AAPL')
    
    def test_x_is_authenticated(self):
        """Test X is_authenticated returns False (not implemented)."""
        from tai.social.x import X
        
        x = X()
        
        # Placeholder implementation should return False
        assert x.is_authenticated() is False


class TestRedditProvider:
    """Tests for Reddit social data provider."""
    
    def test_reddit_import(self):
        """Test Reddit can be imported."""
        from tai.social.reddit import Reddit
        
        assert Reddit is not None
    
    def test_reddit_name(self):
        """Test Reddit name property."""
        from tai.social.reddit import Reddit
        
        with patch.object(Reddit, '__init__', lambda self: None):
            reddit = Reddit()
            assert reddit.name == 'reddit'
    
    def test_reddit_inherits_social_provider(self):
        """Test Reddit inherits from SocialProvider."""
        from tai.social.reddit import Reddit
        from tai.social.abc import SocialProvider
        
        assert issubclass(Reddit, SocialProvider)
    
    def test_reddit_get_mentions_not_implemented(self):
        """Test Reddit get_mentions raises NotImplementedError (placeholder)."""
        from tai.social.reddit import Reddit
        
        reddit = Reddit()
        
        with pytest.raises(NotImplementedError):
            reddit.get_mentions('AAPL')
    
    def test_reddit_get_sentiment_not_implemented(self):
        """Test Reddit get_sentiment raises NotImplementedError (placeholder)."""
        from tai.social.reddit import Reddit
        
        reddit = Reddit()
        
        with pytest.raises(NotImplementedError):
            reddit.get_sentiment('AAPL')
    
    def test_reddit_is_authenticated(self):
        """Test Reddit is_authenticated returns False (not implemented)."""
        from tai.social.reddit import Reddit
        
        reddit = Reddit()
        
        # Placeholder implementation should return False
        assert reddit.is_authenticated() is False


class TestSocialModuleExports:
    """Tests for social module exports."""
    
    def test_social_module_exports_provider(self):
        """Test social module exports SocialProvider."""
        from tai.social import SocialProvider
        
        assert SocialProvider is not None
    
    def test_social_module_exports_x(self):
        """Test social module exports X."""
        from tai.social import X
        
        assert X is not None
    
    def test_social_module_exports_reddit(self):
        """Test social module exports Reddit."""
        from tai.social import Reddit
        
        assert Reddit is not None
