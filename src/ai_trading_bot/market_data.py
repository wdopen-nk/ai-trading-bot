import csv
import math
import re
from datetime import date
from pathlib import Path

import pandas as pd

CSV_COLUMNS = ("Date", "Open", "High", "Low", "Close", "Volume")
PRICE_COLUMNS = ("Open", "High", "Low", "Close")
MAX_VOLUME = 2**63 - 1


class MarketDataError(ValueError):
    """The CSV file cannot be used as daily OHLCV market data."""


def load_ohlcv_csv(path: str | Path) -> pd.DataFrame:
    """Return validated OHLCV bars indexed by UTC calendar date."""

    dates = []
    bars = []

    with Path(path).open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file, strict=True)
        header = next(reader, None)

        if header is None:
            raise MarketDataError("CSV file is empty")

        if tuple(header) != CSV_COLUMNS:
            raise MarketDataError(
                f"expected CSV columns in this order: {', '.join(CSV_COLUMNS)}"
            )

        for row in reader:
            if len(row) != len(CSV_COLUMNS):
                raise MarketDataError(
                    f"Expected {len(CSV_COLUMNS)} fields, found {len(row)}"
                )

            bar_date = parse_date(row[0])

            if dates and bar_date == dates[-1]:
                raise MarketDataError(f"Duplicate date {bar_date}")

            if dates and bar_date < dates[-1]:
                raise MarketDataError("Dates must be in ascending order")

            prices = {
                column: parse_price(value)
                for column, value in zip(PRICE_COLUMNS, row[1:5], strict=True)
            }

            if prices["High"] < max(prices["Open"], prices["Low"], prices["Close"]):
                raise MarketDataError("High price cannot be below Open, Low, or Close")

            if prices["Low"] > min(prices["Open"], prices["High"], prices["Close"]):
                raise MarketDataError("Low price cannot be above Open, High, or Close")

            dates.append(bar_date)
            bars.append({**prices, "Volume": parse_volume(row[5])})

    if not bars:
        raise MarketDataError("CSV file has no data rows")

    index = pd.DatetimeIndex(dates, tz="UTC", name="Date")

    return pd.DataFrame.from_records(bars, index=index, columns=CSV_COLUMNS[1:])


def parse_date(value: str) -> date:
    text = value.strip()

    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None:
        raise MarketDataError("Date must use YYYY-MM-DD")

    try:
        parsed_date = date.fromisoformat(text)
        
    except ValueError:
        parsed_date = None

    if parsed_date is None:
        raise MarketDataError(f"Invalid calendar date {text}")

    return parsed_date


def parse_price(value: str) -> float:
    text = value.strip()

    if not text:
        raise MarketDataError("Price is missing")

    try:
        price = float(text)

    except ValueError:
        price = None

    if price is None or not math.isfinite(price) or price <= 0:
        raise MarketDataError("Price must be a finite positive number")

    return price


def parse_volume(value: str) -> int:
    text = value.strip()

    if re.fullmatch(r"[0-9]+", text) is None:
        raise MarketDataError("Volume must be a non-negative integer")

    volume = int(text)

    if volume > MAX_VOLUME:
        raise MarketDataError("Volume exceeds int64 range")

    return volume
