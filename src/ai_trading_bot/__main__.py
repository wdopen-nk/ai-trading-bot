import argparse
import sys
from pathlib import Path

import pandas as pd

from ai_trading_bot.market_data import MarketDataError, load_ohlcv_csv
from ai_trading_bot.position_sizing import max_affordable_shares
from ai_trading_bot.strategies import (
    DEFAULT_FAST_WINDOW,
    DEFAULT_SLOW_WINDOW,
    buy_and_hold,
    moving_average_crossover,
)


def main(argv: list[str] | None):
    """Validate daily bars or preview baseline strategy signals."""

    parser = argparse.ArgumentParser(description="AI Trading Bot utilities")
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate-data", help="Validate a daily OHLCV CSV")
    validate.add_argument("csv_file", type=Path)

    preview = commands.add_parser("preview-signals", help="Compare baseline signals")

    preview.add_argument("csv_file", type=Path)
    preview.add_argument("--cash-limit", type=float, required=True)
    preview.add_argument("--fast-window", type=int, default=DEFAULT_FAST_WINDOW)
    preview.add_argument("--slow-window", type=int, default=DEFAULT_SLOW_WINDOW)

    args = parser.parse_args(argv)

    try:
        bars = load_ohlcv_csv(args.csv_file)

    except MarketDataError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return

    if args.command == "preview-signals":
        print_signal_preview(
            bars["Close"], args.cash_limit, args.fast_window, args.slow_window
        )
        return

    first_date = bars.index[0].date()
    last_date = bars.index[-1].date()

    print(f"Validated {len(bars)} daily bars: {first_date} to {last_date} (UTC dates)")


def print_signal_preview(
    close_prices: pd.Series, cash_limit: float, fast_window: int, slow_window: int
):
    hold_signals = buy_and_hold(close_prices)

    try:
        crossover_signals = moving_average_crossover(
            close_prices, fast_window, slow_window
        )
        share_limits = [
            max_affordable_shares(price, cash_limit) for price in close_prices
        ]

    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return

    print(f"Cash limit: {cash_limit} | SMA windows: {fast_window}/{slow_window} bars")
    print("Signals: 1 = long, 0 = flat")
    print(f"{'Date':10} {'Close':>8} {'Buy & hold':>10} {'SMA':>4} {'Max shares':>10}")

    for day, close, hold, crossover, shares in zip(
        close_prices.index,
        close_prices,
        hold_signals,
        crossover_signals,
        share_limits,
        strict=True,
    ):
        print(f"{day.date()} {close!s:>8} {hold:>10} {crossover:>4} {shares:>10}")


if __name__ == "__main__":
    main(None)
