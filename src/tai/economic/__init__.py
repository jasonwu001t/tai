"""
tai.economic - Economic data providers

Economic data from various sources:
- Fred: Federal Reserve Economic Data
- BLS: Bureau of Labor Statistics
- FOMC: Federal Open Market Committee
- Treasury: Treasury bond data
"""

def __getattr__(name):
    if name == "Fred":
        from tai.economic.fred import Fred
        return Fred
    elif name == "BLS":
        from tai.economic.bls import BLS
        return BLS
    elif name == "FOMC":
        from tai.economic.fomc import FOMC
        return FOMC
    elif name == "Treasury":
        from tai.economic.treasury import Treasury
        return Treasury
    elif name == "EconomicProvider":
        from tai.economic.abc import EconomicProvider
        return EconomicProvider
    raise AttributeError(f"module 'tai.economic' has no attribute '{name}'")

__all__ = ["EconomicProvider", "Fred", "BLS", "FOMC", "Treasury"]
