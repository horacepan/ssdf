"""CLI entry point for btick."""

import json
import sys
import time
from typing import Optional

import typer
from rich.console import Console
from rich.live import Live

from btick.api import fetch_orderbook, fetch_tickers
from btick.constants import DEFAULT_ORDERBOOK_DEPTH, DEFAULT_WATCH_INTERVAL
from btick.display import render_orderbook, render_spot_table

app = typer.Typer(
    name="btick",
    help="Terminal tool for fetching real-time Binance market data.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def spot(
    symbols: Optional[list[str]] = typer.Argument(
        None, help="Symbols to fetch (e.g. btc eth). Defaults to all majors."
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
    watch: bool = typer.Option(False, "--watch", "-w", help="Live refresh mode."),
    interval: int = typer.Option(
        DEFAULT_WATCH_INTERVAL, "--interval", "-i", help="Refresh interval in seconds."
    ),
) -> None:
    """Fetch spot prices for major assets."""
    try:
        if watch:
            _watch_spot(symbols, json_output, interval)
        else:
            tickers = fetch_tickers(symbols)
            if json_output:
                print(json.dumps([t.to_dict() for t in tickers], indent=2))
            else:
                render_spot_table(tickers)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


def _watch_spot(
    symbols: list[str] | None, json_output: bool, interval: int
) -> None:
    """Continuously refresh spot prices."""
    try:
        while True:
            # Clear screen for clean refresh
            console.clear()
            tickers = fetch_tickers(symbols)
            if json_output:
                print(json.dumps([t.to_dict() for t in tickers], indent=2))
            else:
                render_spot_table(tickers)
                console.print(
                    f"[dim]Refreshing every {interval}s. Press Ctrl+C to stop.[/dim]"
                )
            time.sleep(interval)
    except KeyboardInterrupt:
        console.print("\n[dim]Stopped.[/dim]")


@app.command()
def book(
    symbol: str = typer.Argument(..., help="Symbol to fetch (e.g. btc, eth)."),
    depth: int = typer.Option(
        DEFAULT_ORDERBOOK_DEPTH, "--depth", "-n", help="Number of price levels."
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON."),
    watch: bool = typer.Option(False, "--watch", "-w", help="Live refresh mode."),
    interval: int = typer.Option(
        DEFAULT_WATCH_INTERVAL, "--interval", "-i", help="Refresh interval in seconds."
    ),
) -> None:
    """Fetch order book for a single asset."""
    try:
        if watch:
            _watch_book(symbol, depth, json_output, interval)
        else:
            ob = fetch_orderbook(symbol, depth)
            if json_output:
                print(json.dumps(ob.to_dict(), indent=2))
            else:
                render_orderbook(ob)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


def _watch_book(
    symbol: str, depth: int, json_output: bool, interval: int
) -> None:
    """Continuously refresh order book."""
    try:
        while True:
            console.clear()
            ob = fetch_orderbook(symbol, depth)
            if json_output:
                print(json.dumps(ob.to_dict(), indent=2))
            else:
                render_orderbook(ob)
                console.print(
                    f"[dim]Refreshing every {interval}s. Press Ctrl+C to stop.[/dim]"
                )
            time.sleep(interval)
    except KeyboardInterrupt:
        console.print("\n[dim]Stopped.[/dim]")


if __name__ == "__main__":
    app()
