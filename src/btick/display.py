"""Rich table rendering for terminal output."""

from rich.console import Console
from rich.table import Table
from rich.text import Text

from btick.models import OrderBook, TickerData

console = Console()


def _fmt_price(price: float) -> str:
    """Format a price with comma separators."""
    if price >= 1:
        return f"{price:,.2f}"
    # Show more decimals for small prices
    return f"{price:,.6f}"


def _fmt_volume(vol: float) -> str:
    """Format volume with K/M/B suffixes."""
    if vol >= 1_000_000_000:
        return f"{vol / 1_000_000_000:,.2f}B"
    if vol >= 1_000_000:
        return f"{vol / 1_000_000:,.2f}M"
    if vol >= 1_000:
        return f"{vol / 1_000:,.2f}K"
    return f"{vol:,.2f}"


def _color_change(pct: float) -> Text:
    """Color-code a percentage change green (positive) or red (negative)."""
    sign = "+" if pct >= 0 else ""
    text = f"{sign}{pct:.2f}%"
    color = "green" if pct >= 0 else "red"
    return Text(text, style=f"bold {color}")


def render_spot_table(tickers: list[TickerData]) -> None:
    """Print a rich table of spot ticker data."""
    table = Table(title="Binance Spot Prices", show_lines=True)
    table.add_column("Symbol", style="bold cyan", justify="center")
    table.add_column("Last Price", justify="right")
    table.add_column("24h Chg%", justify="right")
    table.add_column("24h High", justify="right")
    table.add_column("24h Low", justify="right")
    table.add_column("24h Volume", justify="right")

    for t in tickers:
        table.add_row(
            t.short_name,
            _fmt_price(t.last_price),
            _color_change(t.price_change_pct),
            _fmt_price(t.high_24h),
            _fmt_price(t.low_24h),
            _fmt_volume(t.volume_24h),
        )

    console.print(table)


def render_orderbook(book: OrderBook) -> None:
    """Print a rich side-by-side order book."""
    console.print(
        f"\n[bold]{book.symbol} Order Book[/bold]  "
        f"Spread: [yellow]{_fmt_price(book.spread)}[/yellow] "
        f"([yellow]{book.spread_pct:.4f}%[/yellow])\n"
    )

    table = Table(show_lines=True)
    table.add_column("Bid Price", style="green", justify="right")
    table.add_column("Bid Qty", justify="right")
    table.add_column("", width=3)  # spacer
    table.add_column("Ask Price", style="red", justify="right")
    table.add_column("Ask Qty", justify="right")

    max_rows = max(len(book.bids), len(book.asks))
    for i in range(max_rows):
        bid_price = _fmt_price(book.bids[i].price) if i < len(book.bids) else ""
        bid_qty = f"{book.bids[i].quantity:.4f}" if i < len(book.bids) else ""
        ask_price = _fmt_price(book.asks[i].price) if i < len(book.asks) else ""
        ask_qty = f"{book.asks[i].quantity:.4f}" if i < len(book.asks) else ""
        table.add_row(bid_price, bid_qty, "", ask_price, ask_qty)

    console.print(table)
