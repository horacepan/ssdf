# btick

Terminal tool for fetching real-time Binance market data.

## Install

```bash
# Clone and install with uv
git clone <repo-url> && cd btick
uv sync
```

## Usage

### Spot Prices

```bash
# All majors (BTC, ETH, HYPE, SOL)
uv run btick spot

# Specific symbols
uv run btick spot btc eth

# JSON output
uv run btick spot --json

# Live refresh (every 2s by default)
uv run btick spot --watch

# Custom interval
uv run btick spot --watch -i 5
```

### Order Book

```bash
# Default 10 levels
uv run btick book btc

# Custom depth
uv run btick book eth -n 20

# JSON output
uv run btick book sol --json

# Live refresh
uv run btick book btc --watch
```

## Supported Assets

BTC, ETH, HYPE, SOL (USDT pairs). Arbitrary symbols also accepted (e.g. `uv run btick spot doge`).

## Stack

- **Python 3.12+** / **uv**
- **typer** — CLI framework
- **rich** — terminal tables & colors
- **httpx** — HTTP client
