# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2024-02-01

### Added

- Initial release of `tai` package
- **Core Module**
  - `BaseProvider` abstract base class for all providers
  - `ConfigLoader` for environment variables and config file support
  - `Cache` with TTL-based caching
  - `rate_limit` decorator for API rate limiting
  - `create_session_with_retries` for resilient HTTP requests
  - Exception hierarchy (`TaiError`, `BrokerError`, `AuthenticationError`, etc.)

- **Data Entry Point (`tai.atom`)**
  - Unified interface for all data access
  - Market data: `get_historical()`, `get_quote()`, `get_option_chain()`
  - Economic data: `get_economic()`
  - Fundamental data: `get_fundamentals()`, `get_filings()`
  - Social data: `get_social()`, `get_sentiment()`
  - Optional `vendor` parameter with sensible defaults

- **Trading Entry Point (`tai.trade`)**
  - Unified interface for trading operations
  - Account: `get_account()`, `get_positions()`
  - Orders: `submit_order()`, `cancel_order()`, `get_orders()`
  - Required `broker` parameter for safety

- **Broker Implementations**
  - `Alpaca` - Trading and market data via Alpaca Markets
  - `Robinhood` - Trading and market data via robin_stocks
  - `IB` - Trading and market data via Interactive Brokers (ib_insync)
  - `Polygon` - Market data only via Polygon.io

- **Economic Data Providers**
  - `Fred` - Federal Reserve Economic Data
  - `BLS` - Bureau of Labor Statistics
  - `FOMC` - Federal Open Market Committee
  - `Treasury` - Treasury rates and yields

- **Fundamental Data Providers**
  - `SEC` - SEC EDGAR filings and company financials

- **Social Data Providers** (placeholders)
  - `X` - Twitter/X integration (coming soon)
  - `Reddit` - Reddit integration (coming soon)

### Architecture

- Abstract base classes for extensibility:
  - `Broker` for market data providers
  - `TradingBroker` extends `Broker` for trading capabilities
  - `EconomicProvider` for economic data
  - `FundamentalProvider` for fundamental data
  - `SocialProvider` for social media data

- Standardized data schemas across all providers
- Lazy loading for optimal import performance
- Singleton pattern for `atom` and `trade` instances

---

## Future Releases

### [0.2.0] - Planned

- Social media integrations (X, Reddit)
- News data providers
- Additional economic indicators
- Improved caching strategies
- WebSocket support for real-time data

### [0.3.0] - Planned

- Options analytics
- Portfolio analytics
- Backtesting utilities
- Strategy framework integration
