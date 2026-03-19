"""Data models for Binance API responses."""

from dataclasses import dataclass


@dataclass
class TickerData:
    """24hr ticker price change statistics."""

    symbol: str
    short_name: str
    last_price: float
    price_change_pct: float
    high_24h: float
    low_24h: float
    volume_24h: float

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "short_name": self.short_name,
            "last_price": self.last_price,
            "price_change_pct": self.price_change_pct,
            "high_24h": self.high_24h,
            "low_24h": self.low_24h,
            "volume_24h": self.volume_24h,
        }


@dataclass
class OrderBookLevel:
    """Single price level in the order book."""

    price: float
    quantity: float

    def to_dict(self) -> dict:
        return {"price": self.price, "quantity": self.quantity}


@dataclass
class OrderBook:
    """Order book snapshot."""

    symbol: str
    bids: list[OrderBookLevel]
    asks: list[OrderBookLevel]
    spread: float
    spread_pct: float

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "bids": [b.to_dict() for b in self.bids],
            "asks": [a.to_dict() for a in self.asks],
            "spread": self.spread,
            "spread_pct": self.spread_pct,
        }
