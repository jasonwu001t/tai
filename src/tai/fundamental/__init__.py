"""
tai.fundamental - Fundamental data providers

Company fundamental data from various sources:
- SEC: SEC EDGAR filings and financial data
"""

def __getattr__(name):
    if name == "SEC":
        from tai.fundamental.sec import SEC
        return SEC
    elif name == "FundamentalProvider":
        from tai.fundamental.abc import FundamentalProvider
        return FundamentalProvider
    raise AttributeError(f"module 'tai.fundamental' has no attribute '{name}'")

__all__ = ["FundamentalProvider", "SEC"]
