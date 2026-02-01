"""
tai.social - Social media data providers

Social media data and sentiment from various sources:
- X: Twitter/X mentions and sentiment
- Reddit: Reddit mentions and sentiment
"""

def __getattr__(name):
    if name == "X":
        from tai.social.x import X
        return X
    elif name == "Reddit":
        from tai.social.reddit import Reddit
        return Reddit
    elif name == "SocialProvider":
        from tai.social.abc import SocialProvider
        return SocialProvider
    raise AttributeError(f"module 'tai.social' has no attribute '{name}'")

__all__ = ["SocialProvider", "X", "Reddit"]
