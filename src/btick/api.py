"""Binance public REST API client."""

import httpx

from btick.constants import BASE_URLS, MAJORS
from btick.models import OrderBook, OrderBookLevel, TickerData


def _resolve_symbol(name: str) -> tuple[str, str]:
    """Resolve a user-provided name to (short_name, BINANCE_SYMBOL).

    Accepts either a short name like 'btc' or a full symbol like 'BTCUSDT'.
    """
    upper = name.upper()
    if upper in MAJORS:
        return upper, MAJORS[upper]
    # Assume it's already a full Binance symbol
    if upper.endswith("USDT"):
        short = upper.removesuffix("USDT")
        return short, upper
    # Fallback: append USDT
    return upper, f"{upper}USDT"


def _get(path: str, params: dict) -> dict:
    """Make a GET request, trying each base URL until one succeeds."""
    last_exc: Exception | None = None
    for base_url in BASE_URLS:
        try:
            with httpx.Client(base_url=base_url, timeout=10) as client:
                resp = client.get(path, params=params)
                resp.raise_for_status()
                return resp.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (451, 403):
                last_exc = e
                continue
            raise
        except httpx.ConnectError as e:
            last_exc = e
            continue
    raise RuntimeError(
        f"All Binance API endpoints failed. Last error: {last_exc}"
    )


def fetch_tickers(symbols: list[str] | None = None) -> list[TickerData]:
    """Fetch 24hr ticker data for the given symbols (or all majors)."""
    if not symbols:
        pairs = list(MAJORS.items())
    else:
        pairs = [_resolve_symbol(s) for s in symbols]

    results: list[TickerData] = []
    for short_name, binance_symbol in pairs:
        data = _get("/api/v3/ticker/24hr", {"symbol": binance_symbol})
        results.append(
            TickerData(
                symbol=binance_symbol,
                short_name=short_name,
                last_price=float(data["lastPrice"]),
                price_change_pct=float(data["priceChangePercent"]),
                high_24h=float(data["highPrice"]),
                low_24h=float(data["lowPrice"]),
                volume_24h=float(data["volume"]),
            )
        )
    return results


def fetch_orderbook(symbol: str, depth: int = 10) -> OrderBook:
    """Fetch order book for a single symbol."""
    short_name, binance_symbol = _resolve_symbol(symbol)

    # Binance only accepts specific limit values; pick the smallest that covers depth
    valid_limits = [5, 10, 20, 50, 100, 500, 1000, 5000]
    limit = next((v for v in valid_limits if v >= depth), valid_limits[-1])

    data = _get("/api/v3/depth", {"symbol": binance_symbol, "limit": limit})

    bids = [OrderBookLevel(float(p), float(q)) for p, q in data["bids"][:depth]]
    asks = [OrderBookLevel(float(p), float(q)) for p, q in data["asks"][:depth]]

    best_bid = bids[0].price if bids else 0.0
    best_ask = asks[0].price if asks else 0.0
    spread = best_ask - best_bid
    spread_pct = (spread / best_ask * 100) if best_ask else 0.0

    return OrderBook(
        symbol=binance_symbol,
        bids=bids,
        asks=asks,
        spread=spread,
        spread_pct=spread_pct,
    )
