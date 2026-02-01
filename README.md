# TAI - Trading Analytics Intelligence

A comprehensive Python package for unified financial data access and trading operations across multiple brokers and data providers.

## Overview

TAI provides two main entry points:
- **`tai.atom`** - Unified data access (stocks, options, crypto, news, economic, fundamental, social)
- **`tai.trade`** - Unified trading operations (orders, positions, accounts)

```python
from tai import atom, trade

# Data is easy - vendor defaults to alpaca
quote = atom.get_quote('AAPL')
crypto = atom.get_crypto_quote('BTC/USD')
news = atom.get_news(symbols='NVDA', limit=10)

# Trading is explicit - broker is REQUIRED for safety
account = trade.get_account(broker='alpaca')
order = trade.submit_order(broker='alpaca', symbol='AAPL', qty=10, side='buy')
```

---

## Architecture

### System Design Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                   TAI Package                                    │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌──────────────────────────────┐    ┌──────────────────────────────┐           │
│  │         tai.atom             │    │         tai.trade            │           │
│  │     (Data Entry Point)       │    │    (Trading Entry Point)     │           │
│  │                              │    │                              │           │
│  │  • Stocks & Options          │    │  • Order Management          │           │
│  │  • Crypto                    │    │  • Position Management       │           │
│  │  • News & Screener           │    │  • Account Management        │           │
│  │  • Economic Data             │    │  • Trading Utilities         │           │
│  │  • Fundamental Data          │    │                              │           │
│  │  • Social Sentiment          │    │  broker param REQUIRED       │           │
│  │                              │    │                              │           │
│  │  vendor param optional       │    │                              │           │
│  └──────────────┬───────────────┘    └──────────────┬───────────────┘           │
│                 │                                   │                            │
│                 ▼                                   ▼                            │
│  ┌──────────────────────────────────────────────────────────────────┐           │
│  │                        Provider Layer                            │           │
│  ├─────────────────┬─────────────────┬─────────────────┬───────────┤           │
│  │    Brokers      │    Economic     │   Fundamental   │  Social   │           │
│  │                 │                 │                 │           │           │
│  │  • Alpaca ★     │  • FRED ★       │  • SEC ★        │  • X      │           │
│  │  • Robinhood    │  • BLS          │                 │  • Reddit │           │
│  │  • IB           │  • FOMC         │                 │           │           │
│  │  • Polygon      │  • Treasury     │                 │           │           │
│  │    (data only)  │                 │                 │           │           │
│  └─────────────────┴─────────────────┴─────────────────┴───────────┘           │
│                                    │                                             │
│                                    ▼                                             │
│  ┌──────────────────────────────────────────────────────────────────┐           │
│  │                         Core Layer                               │           │
│  │                                                                  │           │
│  │   ConfigLoader │ BaseAuth │ Cache │ RateLimiter │ Exceptions    │           │
│  └──────────────────────────────────────────────────────────────────┘           │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            External APIs                                         │
│                                                                                  │
│   Alpaca API │ Polygon API │ FRED API │ SEC EDGAR │ BLS API │ Twitter API       │
└─────────────────────────────────────────────────────────────────────────────────┘

★ = Default provider
```

### Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              DATA FLOW                                           │
└─────────────────────────────────────────────────────────────────────────────────┘

                          ┌─────────────────┐
                          │   User Code     │
                          │                 │
                          │ atom.get_quote( │
                          │   'AAPL',       │
                          │   vendor='...'  │
                          │ )               │
                          └────────┬────────┘
                                   │
                                   ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                                tai.atom                                           │
│  ┌────────────────────────────────────────────────────────────────────────────┐  │
│  │  1. Parse vendor parameter (default: 'alpaca')                             │  │
│  │  2. Get or create broker instance                                          │  │
│  │  3. Parse date parameters (string/datetime/date → 'YYYY-MM-DD')            │  │
│  │  4. Call broker method                                                      │  │
│  │  5. Normalize timestamps to UTC                                            │  │
│  │  6. Add 'vendor' to response                                               │  │
│  └────────────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────┬─────────────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                           Broker (e.g., Alpaca)                                   │
│  ┌────────────────────────────────────────────────────────────────────────────┐  │
│  │  1. Load credentials (env vars → config file → error)                      │  │
│  │  2. Create API client                                                       │  │
│  │  3. Build request object                                                    │  │
│  │  4. Execute API call                                                        │  │
│  │  5. Parse response                                                          │  │
│  │  6. Return structured data (Dict or DataFrame)                             │  │
│  └────────────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────┬─────────────────────────────────────────────┘
                                     │
                                     ▼
                          ┌─────────────────┐
                          │   External API  │
                          │                 │
                          │  Alpaca Markets │
                          │  Polygon.io     │
                          │  FRED           │
                          │  SEC EDGAR      │
                          │  ...            │
                          └─────────────────┘


┌─────────────────────────────────────────────────────────────────────────────────┐
│                             TRADING FLOW                                         │
└─────────────────────────────────────────────────────────────────────────────────┘

                          ┌─────────────────┐
                          │   User Code     │
                          │                 │
                          │ trade.submit_   │
                          │   order(        │
                          │   broker='...'  │◄─── REQUIRED
                          │   symbol='AAPL' │
                          │   qty=10        │
                          │ )               │
                          └────────┬────────┘
                                   │
                                   ▼
                          ┌─────────────────┐
                          │   Validation    │
                          │                 │
                          │ broker param    │
                          │ must be set!    │
                          └────────┬────────┘
                                   │
                                   ▼
                          ┌─────────────────┐
                          │   tai.trade     │
                          │                 │
                          │ Route to broker │
                          │ Add 'broker' to │
                          │ response        │
                          └────────┬────────┘
                                   │
                                   ▼
                          ┌─────────────────┐
                          │  Broker API     │
                          │                 │
                          │  Submit Order   │
                          │  to Exchange    │
                          └─────────────────┘
```

### Class Hierarchy

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            CLASS HIERARCHY                                       │
└─────────────────────────────────────────────────────────────────────────────────┘

BaseProvider (core/base.py)
    │
    ├── Broker (broker/abc.py)
    │       │   - get_historical()
    │       │   - get_quote()
    │       │   - get_option_chain()
    │       │
    │       ├── TradingBroker (broker/abc.py)
    │       │       │   - submit_order()
    │       │       │   - get_positions()
    │       │       │   - get_account()
    │       │       │
    │       │       ├── Alpaca ★
    │       │       ├── Robinhood
    │       │       └── IB
    │       │
    │       └── Polygon (data-only)
    │
    ├── EconomicProvider (economic/abc.py)
    │       │   - get_series()
    │       │
    │       ├── Fred ★
    │       ├── BLS
    │       ├── FOMC
    │       └── Treasury
    │
    ├── FundamentalProvider (fundamental/abc.py)
    │       │   - get_fundamentals()
    │       │   - get_filings()
    │       │
    │       └── SEC ★
    │
    └── SocialProvider (social/abc.py)
            │   - get_mentions()
            │   - get_sentiment()
            │
            ├── X
            └── Reddit

★ = Default provider
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/jasonwu001t/tai.git
cd tai

# Install in development mode
pip install -e .

# Or install dependencies only
pip install -r requirements.txt
```

---

## Configuration

### Environment Variables (Recommended)

```bash
# Alpaca (Required for trading and market data)
export ALPACA_API_KEY="your-api-key"
export ALPACA_SECRET_KEY="your-secret-key"
export ALPACA_PAPER="true"  # Paper trading (default). Set to "false" for live.

# Polygon (Optional - data only)
export POLYGON_API_KEY="your-api-key"

# FRED (Optional - economic data)
export FRED_API_KEY="your-api-key"

# Robinhood (Optional)
export ROBINHOOD_USERNAME="your-username"
export ROBINHOOD_PASSWORD="your-password"

# Interactive Brokers (Optional)
export IB_HOST="127.0.0.1"
export IB_PORT="7497"
export IB_CLIENT_ID="1"
```

### Config File (Alternative)

Create `~/.tai/auth.ini` or `tai/core/auth.ini`:

```ini
[Alpaca]
api_key = your-api-key
secret_key = your-secret-key
paper = true

[Polygon]
api_key = your-api-key

[Fred]
api_key = your-api-key
```

---

## API Reference

### `tai.atom` - Data Access

#### Stock Data

| Method | Description | Returns |
|--------|-------------|---------|
| `get_historical(symbol, start, end, days, timeframe, vendor)` | OHLCV bars | DataFrame |
| `get_quote(symbol, vendor)` | Latest bid/ask | Dict |
| `get_latest_trade(symbol, vendor)` | Latest trade | Dict |
| `get_snapshot(symbol, vendor)` | Quote + trade + bar | Dict |
| `get_trades(symbol, start, end, days, limit, vendor)` | Historical trades | DataFrame |
| `get_latest_price(symbol, vendor)` | Close + bid/ask/mid | Dict |

```python
# Examples
hist = atom.get_historical('AAPL', days=30)
hist = atom.get_historical('AAPL', start='2026-01-01', end='2026-01-31', timeframe='1H')
quote = atom.get_quote('SPY')
snapshot = atom.get_snapshot('NVDA')
```

#### Options Data

| Method | Description | Returns |
|--------|-------------|---------|
| `get_option_chain(symbol, expiration, vendor)` | Option chain with Greeks | DataFrame |
| `get_option_bars(symbol, start, end, days, timeframe, vendor)` | Option OHLCV | DataFrame |
| `get_option_quote(symbol, vendor)` | Option bid/ask | Dict |
| `get_option_trade(symbol, vendor)` | Option latest trade | Dict |
| `get_option_snapshot(symbol, vendor)` | Option snapshot + Greeks | Dict |

```python
# Examples
chain = atom.get_option_chain('AAPL', expiration='2026-03-21')
opt_quote = atom.get_option_quote('AAPL260321C00250000')
```

#### Crypto Data

| Method | Description | Returns |
|--------|-------------|---------|
| `get_crypto_bars(symbol, start, end, days, timeframe, vendor)` | Crypto OHLCV | DataFrame |
| `get_crypto_quote(symbol, vendor)` | Crypto bid/ask | Dict |
| `get_crypto_trade(symbol, vendor)` | Crypto latest trade | Dict |
| `get_crypto_orderbook(symbol, vendor)` | Order book depth | Dict |
| `get_crypto_snapshot(symbol, vendor)` | Crypto snapshot | Dict |

```python
# Examples
btc = atom.get_crypto_bars('BTC/USD', days=30)
eth_quote = atom.get_crypto_quote('ETH/USD')
orderbook = atom.get_crypto_orderbook('BTC/USD')
```

#### News & Screener

| Method | Description | Returns |
|--------|-------------|---------|
| `get_news(symbols, start, end, limit, include_content, vendor)` | Financial news | DataFrame |
| `get_most_active(top, by, vendor)` | Most traded stocks | DataFrame |
| `get_movers(market_type, top, vendor)` | Gainers & losers | Dict |

```python
# Examples
news = atom.get_news(symbols='AAPL', limit=20)
news = atom.get_news(symbols=['AAPL', 'NVDA', 'TSLA'], limit=50)
active = atom.get_most_active(top=10, by='volume')
movers = atom.get_movers(market_type='stocks', top=10)
```

#### Economic Data

| Method | Description | Returns |
|--------|-------------|---------|
| `get_economic(series, start, end, vendor)` | Economic time series | DataFrame |

```python
# Examples
gdp = atom.get_economic('GDP', vendor='fred')
unemployment = atom.get_economic('UNRATE', vendor='fred')
```

#### Fundamental Data

| Method | Description | Returns |
|--------|-------------|---------|
| `get_fundamentals(symbol, vendor)` | Company fundamentals | Dict |
| `get_filings(symbol, filing_type, vendor)` | SEC filings | List[Dict] |

```python
# Examples
fundamentals = atom.get_fundamentals('AAPL')
filings = atom.get_filings('AAPL', filing_type='10-K')
```

#### Streaming (Real-time)

| Method | Description | Returns |
|--------|-------------|---------|
| `get_stock_stream(vendor)` | Real-time stock data | Stream |
| `get_crypto_stream(vendor)` | Real-time crypto data | Stream |
| `get_option_stream(vendor)` | Real-time options data | Stream |
| `get_news_stream(vendor)` | Real-time news | Stream |

```python
# Example (run in script, not notebook)
stream = atom.get_stock_stream()

async def handle_quote(quote):
    print(f"{quote.symbol}: {quote.bid_price} / {quote.ask_price}")

stream.subscribe_quotes(handle_quote, 'AAPL', 'MSFT')
stream.run()
```

---

### `tai.trade` - Trading Operations

> **⚠️ IMPORTANT:** The `broker` parameter is **REQUIRED** for all trading operations to prevent accidental trades on the wrong account.

#### Account & Positions

| Method | Description | Returns |
|--------|-------------|---------|
| `get_account(broker)` | Account info | Dict |
| `get_positions(broker)` | All positions | List[Dict] |
| `get_position(broker, symbol)` | Single position | Dict |
| `close_position(broker, symbol, qty)` | Close position | Dict |
| `close_all_positions(broker, cancel_orders)` | Close all | List[Dict] |

```python
# Examples
account = trade.get_account(broker='alpaca')
positions = trade.get_positions(broker='alpaca')
trade.close_position(broker='alpaca', symbol='AAPL')
```

#### Order Management

| Method | Description | Returns |
|--------|-------------|---------|
| `submit_order(broker, symbol, qty, side, order_type, ...)` | Submit order | Dict |
| `submit_bracket_order(broker, symbol, qty, side, take_profit_price, stop_loss_price)` | Bracket order | Dict |
| `submit_oco_order(broker, symbol, qty, side, take_profit_price, stop_loss_price)` | OCO order | Dict |
| `get_order(broker, order_id)` | Get order | Dict |
| `get_orders(broker, status, limit)` | Get orders | List[Dict] |
| `cancel_order(broker, order_id)` | Cancel order | bool |
| `cancel_all_orders(broker)` | Cancel all | List[Dict] |
| `replace_order(broker, order_id, qty, limit_price, ...)` | Modify order | Dict |

**Order Types:**
- `market` - Market order
- `limit` - Limit order
- `stop` - Stop order
- `stop_limit` - Stop limit order
- `trailing_stop` - Trailing stop order

```python
# Market order
order = trade.submit_order(
    broker='alpaca',
    symbol='AAPL',
    qty=10,
    side='buy',
    order_type='market'
)

# Limit order
order = trade.submit_order(
    broker='alpaca',
    symbol='AAPL',
    qty=10,
    side='buy',
    order_type='limit',
    limit_price=150.00
)

# Stop loss
order = trade.submit_order(
    broker='alpaca',
    symbol='AAPL',
    qty=10,
    side='sell',
    order_type='stop',
    stop_price=145.00
)

# Trailing stop
order = trade.submit_order(
    broker='alpaca',
    symbol='AAPL',
    qty=10,
    side='sell',
    order_type='trailing_stop',
    trail_percent=5.0
)

# Bracket order (entry + take profit + stop loss)
order = trade.submit_bracket_order(
    broker='alpaca',
    symbol='AAPL',
    qty=10,
    side='buy',
    take_profit_price=160.00,
    stop_loss_price=145.00
)
```

#### Trading Utilities

| Method | Description | Returns |
|--------|-------------|---------|
| `get_assets(broker, status, asset_class)` | Available assets | DataFrame |
| `get_asset(broker, symbol)` | Asset info | Dict |
| `get_calendar(broker, start, end)` | Market calendar | DataFrame |
| `get_clock(broker)` | Market open/close | Dict |
| `get_portfolio_history(broker, period, timeframe)` | Portfolio history | DataFrame |

```python
# Examples
clock = trade.get_clock(broker='alpaca')
print(f"Market open: {clock['is_open']}")

calendar = trade.get_calendar(broker='alpaca', start='2026-01-01', end='2026-01-31')
history = trade.get_portfolio_history(broker='alpaca', period='1M')
```

#### Watchlists

| Method | Description | Returns |
|--------|-------------|---------|
| `get_watchlists(broker)` | All watchlists | List[Dict] |
| `get_watchlist(broker, watchlist_id)` | Single watchlist | Dict |
| `create_watchlist(broker, name, symbols)` | Create watchlist | Dict |
| `delete_watchlist(broker, watchlist_id)` | Delete watchlist | bool |

```python
# Examples
watchlists = trade.get_watchlists(broker='alpaca')
new_watchlist = trade.create_watchlist(
    broker='alpaca',
    name='Tech Giants',
    symbols=['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META']
)
```

#### Trading Stream

| Method | Description | Returns |
|--------|-------------|---------|
| `get_trading_stream(broker)` | Real-time order updates | Stream |

```python
# Example
stream = trade.get_trading_stream(broker='alpaca')

async def handle_update(update):
    print(f"Order {update.order.id}: {update.event}")

stream.subscribe_trade_updates(handle_update)
stream.run()
```

---

## Date Input Flexibility

TAI accepts multiple date formats for convenience:

```python
from datetime import datetime, date

# All of these work:
hist = atom.get_historical('AAPL', start='2026-01-01', end='2026-01-31')
hist = atom.get_historical('AAPL', start=datetime(2026, 1, 1), end=datetime(2026, 1, 31))
hist = atom.get_historical('AAPL', start=date(2026, 1, 1), end=date(2026, 1, 31))
hist = atom.get_historical('AAPL', days=30)  # Last 30 days
```

**Supported string formats:**
- `'2026-01-01'` (ISO format)
- `'2026/01/01'`
- `'01/01/2026'`
- `'Jan 01, 2026'`
- `'20260101'`

---

## Vendor Tracking

All responses include a `vendor` field to identify the data source:

```python
quote = atom.get_quote('AAPL')
print(quote['vendor'])  # 'alpaca'

hist = atom.get_historical('AAPL', days=30)
print(hist['vendor'].iloc[0])  # 'alpaca'

account = trade.get_account(broker='alpaca')
print(account['broker'])  # 'alpaca'
```

---

## Package Structure

```
tai/
├── src/
│   └── tai/
│       ├── __init__.py              # from tai import atom, trade
│       ├── atom/                    # DATA entry point
│       │   ├── __init__.py          # Atom class + singleton
│       │   ├── market.py            # Market data helpers
│       │   ├── economic.py          # Economic data helpers
│       │   ├── fundamental.py       # Fundamental data helpers
│       │   ├── social.py            # Social data helpers
│       │   └── news.py              # News helpers
│       ├── trade/                   # TRADING entry point
│       │   ├── __init__.py          # Trade class + singleton
│       │   ├── orders.py            # Order helpers
│       │   └── portfolio.py         # Portfolio helpers
│       ├── broker/                  # Broker implementations
│       │   ├── abc.py               # Broker, TradingBroker base classes
│       │   ├── alpaca/              # Alpaca (trading + data)
│       │   ├── robinhood/           # Robinhood (trading + data)
│       │   ├── ib/                  # Interactive Brokers (trading + data)
│       │   └── polygon/             # Polygon.io (data only)
│       ├── economic/                # Economic data providers
│       │   ├── abc.py               # EconomicProvider base class
│       │   ├── fred.py              # Federal Reserve (FRED)
│       │   ├── bls.py               # Bureau of Labor Statistics
│       │   ├── fomc.py              # Federal Open Market Committee
│       │   └── treasury.py          # Treasury data
│       ├── fundamental/             # Fundamental data providers
│       │   ├── abc.py               # FundamentalProvider base class
│       │   └── sec.py               # SEC EDGAR
│       ├── social/                  # Social media providers
│       │   ├── abc.py               # SocialProvider base class
│       │   ├── x.py                 # X (Twitter)
│       │   └── reddit.py            # Reddit
│       └── core/                    # Shared utilities
│           ├── base.py              # BaseProvider
│           ├── config.py            # ConfigLoader
│           ├── auth.py              # BaseAuth
│           ├── cache.py             # TTL cache
│           ├── rate_limiter.py      # Rate limiting
│           ├── retry.py             # Retry with backoff
│           └── exceptions.py        # Exception hierarchy
├── tests/                           # Test suite
├── notebooks/                       # Tutorial notebooks
├── pyproject.toml                   # Package configuration
└── README.md                        # This file
```

---

## Supported Providers

### Trading Brokers

| Broker | Trading | Stocks | Options | Crypto | News | Status |
|--------|---------|--------|---------|--------|------|--------|
| **Alpaca** | ✅ | ✅ | ✅ | ✅ | ✅ | **Fully Implemented** |
| Robinhood | ✅ | ✅ | ✅ | ✅ | ❌ | Planned |
| Interactive Brokers | ✅ | ✅ | ✅ | ❌ | ❌ | Planned |

### Data-Only Providers

| Provider | Stocks | Options | Crypto | News | Status |
|----------|--------|---------|--------|------|--------|
| Polygon.io | ✅ | ✅ | ✅ | ✅ | Planned |

### Economic Data

| Provider | Description | Status |
|----------|-------------|--------|
| **FRED** | Federal Reserve Economic Data | Implemented |
| BLS | Bureau of Labor Statistics | Implemented |
| FOMC | Federal Reserve meeting data | Implemented |
| Treasury | Treasury rates and yields | Implemented |

### Fundamental Data

| Provider | Description | Status |
|----------|-------------|--------|
| **SEC** | EDGAR filings, company financials | Implemented |

### Social Data

| Provider | Description | Status |
|----------|-------------|--------|
| X (Twitter) | Social mentions, sentiment | Planned |
| Reddit | r/wallstreetbets, etc. | Planned |

---

## Examples

See the `notebooks/` directory for comprehensive tutorials:

- **`alpaca_tutorial.ipynb`** - Complete Alpaca integration guide
- **`atom_alpaca_data_test.ipynb`** - Test all data functions

---

## Requirements

- Python 3.9+
- See `requirements.txt` for dependencies

Key dependencies:
- `pandas` - Data manipulation
- `requests` - HTTP client
- `alpaca-py` - Alpaca SDK (for Alpaca broker)

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-provider`)
3. Make your changes
4. Add tests
5. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## License

MIT License - see [LICENSE](LICENSE) for details.

---

## Disclaimer

⚠️ **This software is for educational and informational purposes only.**

Trading involves risk, and you should only trade with money you can afford to lose. The authors are not responsible for any financial losses incurred through the use of this software.

- Always use paper trading first to test your strategies
- Never store API keys in source code
- Review all trades before execution
- The default Alpaca setting is paper trading for safety
