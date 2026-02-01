"""
tai - Trading Analytics Intelligence

A focused Python package for financial data access and trading.
Provides unified interfaces for market data, economic data, fundamental data,
and trading operations across multiple brokers and data providers.

Main entry points:
- tai.atom: Unified data access (stocks, options, economic, fundamental, social)
- tai.trade: Unified trading interface (orders, positions, accounts)

Usage:
    import tai
    
    # Market data
    quote = tai.atom.get_quote('AAPL')
    hist = tai.atom.get_historical('AAPL', days=30)
    
    # Trading (broker required)
    account = tai.trade.get_account(broker='alpaca')
    positions = tai.trade.get_positions(broker='alpaca')
"""

__version__ = "0.1.0"
__author__ = "Jason Wu"

# Import singletons directly to avoid submodule conflicts
from tai.atom import atom
from tai.trade import trade

__all__ = ["atom", "trade", "__version__"]
