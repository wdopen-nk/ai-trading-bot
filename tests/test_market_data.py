from pathlib import Path

import pandas as pd
import pytest

from ai_trading_bot.__main__ import main
from ai_trading_bot.market_data import MarketDataError, load_ohlcv_csv

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data" / "sample_ohlcv.csv"
HEADER = "Date,Open,High,Low,Close,Volume\n"
VALID_ROW = "2024-01-02,100,102,99,101,1000\n"
DUPLICATE_DATES = HEADER + VALID_ROW * 2


def test_load_sample():
    bars = load_ohlcv_csv(SAMPLE_CSV)

    assert len(bars) == 8
    assert list(bars.columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert str(bars.index.tz) == "UTC"
    assert bars.index.name == "Date"
    assert bars.index[0].date().isoformat() == "2024-01-02"
    assert bars.index[-1].date().isoformat() == "2024-01-11"
    assert bars.iloc[0]["Close"] == 101.5
    assert pd.api.types.is_integer_dtype(bars["Volume"])

    pd.testing.assert_frame_equal(bars, load_ohlcv_csv(SAMPLE_CSV))


@pytest.mark.parametrize(
    ("contents", "message"),
    [
        ("", "CSV file is empty"),
        (HEADER, "no data rows"),
        ("Date,Open,High,Low,Close\n" + VALID_ROW, "expected CSV columns"),
        (HEADER + "2024-01-02,100,102,99,101\n", "Expected 6 fields"),
        (DUPLICATE_DATES, "Duplicate date"),
        (
            HEADER + "2024-01-03,100,102,99,101,1000\n" + VALID_ROW,
            "ascending order",
        ),
        (HEADER + "2024-02-30,100,102,99,101,1000\n", "Invalid calendar date"),
        (HEADER + "2024-1-02,100,102,99,101,1000\n", "YYYY-MM-DD"),
        (HEADER + "2024-01-02,,102,99,101,1000\n", "Price is missing"),
        (HEADER + "2024-01-02,abc,102,99,101,1000\n", "finite positive"),
        (HEADER + "2024-01-02,nan,102,99,101,1000\n", "finite positive"),
        (HEADER + "2024-01-02,100,inf,99,101,1000\n", "finite positive"),
        (
            HEADER + "2024-01-02,100,100,99,101,1000\n",
            "High price cannot be below Open, Low, or Close",
        ),
        (
            HEADER + "2024-01-02,100,102,101,101,1000\n",
            "Low price cannot be above Open, High, or Close",
        ),
        (HEADER + "2024-01-02,100,102,99,101,-1\n", "non-negative integer"),
        (
            HEADER + "2024-01-02,100,102,99,101,9223372036854775808\n",
            "int64 range",
        ),
    ],
)

def test_invalid_csv(tmp_path: Path, contents: str, message: str):
    csv_file = tmp_path / "bars.csv"
    csv_file.write_text(contents, encoding="utf-8")

    with pytest.raises(MarketDataError, match=message):
        load_ohlcv_csv(csv_file)


def test_cli_validates_sample():
    main(["validate-data", str(SAMPLE_CSV)])


def test_cli_handles_invalid_data(tmp_path: Path):
    csv_file = tmp_path / "bars.csv"
    csv_file.write_text(DUPLICATE_DATES, encoding="utf-8")

    main(["validate-data", str(csv_file)])


def test_cli_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        main(["validate-data", str(tmp_path / "missing.csv")])
