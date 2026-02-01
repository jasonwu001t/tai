"""
tai.broker - Broker implementations

All market data and trading brokers:
- Alpaca: Trading + market data
- Robinhood: Trading + market data
- IB (Interactive Brokers): Trading + market data
- Polygon: Market data only
"""

# Lazy imports to avoid loading all brokers at once
def __getattr__(name):
    if name == "Alpaca":
        from tai.broker.alpaca import Alpaca
        return Alpaca
    elif name == "AlpacaAuth":
        from tai.broker.alpaca import AlpacaAuth
        return AlpacaAuth
    elif name == "Robinhood":
        from tai.broker.robinhood import Robinhood
        return Robinhood
    elif name == "RobinhoodAuth":
        from tai.broker.robinhood import RobinhoodAuth
        return RobinhoodAuth
    elif name == "IB":
        from tai.broker.ib import IB
        return IB
    elif name == "IBAuth":
        from tai.broker.ib import IBAuth
        return IBAuth
    elif name == "Polygon":
        from tai.broker.polygon import Polygon
        return Polygon
    elif name == "PolygonAuth":
        from tai.broker.polygon import PolygonAuth
        return PolygonAuth
    elif name == "Broker":
        from tai.broker.abc import Broker
        return Broker
    elif name == "TradingBroker":
        from tai.broker.abc import TradingBroker
        return TradingBroker
    raise AttributeError(f"module 'tai.broker' has no attribute '{name}'")


__all__ = [
    "Broker",
    "TradingBroker",
    "Alpaca",
    "AlpacaAuth",
    "Robinhood",
    "RobinhoodAuth",
    "IB",
    "IBAuth",
    "Polygon",
    "PolygonAuth",
]
