"""
tai.broker.polygon - Polygon.io broker implementation

Polygon.io API for market data (data-only, no trading).
https://polygon.io/
"""

from tai.broker.polygon.auth import PolygonAuth
from tai.broker.polygon.broker import Polygon

__all__ = ["Polygon", "PolygonAuth"]
