"""Constants and default configuration."""

BASE_URLS = [
    "https://api.binance.com",
    "https://api.binance.us",
]

MAJORS: dict[str, str] = {
    "BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
    "HYPE": "HYPEUSDT",
    "SOL": "SOLUSDT",
}

DEFAULT_ORDERBOOK_DEPTH = 10
DEFAULT_WATCH_INTERVAL = 2
