import argparse
import sys
from pathlib import Path

from ai_trading_bot.market_data import MarketDataError, load_ohlcv_csv


def main(argv: list[str] | None):
    """Validate a daily OHLCV CSV and print its date range."""
    parser = argparse.ArgumentParser(description="AI Trading Bot utilities")

    parser.add_argument("command", choices=["validate-data"])
    parser.add_argument("csv_file", type=Path)

    args = parser.parse_args(argv)

    try:
        bars = load_ohlcv_csv(args.csv_file)

    except MarketDataError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return

    first_date = bars.index[0].date()
    last_date = bars.index[-1].date()

    print(f"Validated {len(bars)} daily bars: {first_date} to {last_date} (UTC dates)")


if __name__ == "__main__":
    main(None)
