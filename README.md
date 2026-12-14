# AI Trading Bot

AI Trading Bot is built with Python for developing and evaluating automated trading strategies.

## What is implemented

- An installable Python package in `src/ai_trading_bot/`.
- A CSV loader that validates daily OHLCV prices, volume, dates, and ordering, then returns a pandas DataFrame.
- A command to validate a CSV file and report its date range.
- A reproducible synthetic CSV sample in `data/sample_ohlcv.csv`.
- Buy-and-hold and moving average crossover signals with a whole-share cash limit.
- A package installation smoke test using `pytest`.
- Ruff linting and formatting checks, also configured in GitHub Actions.

## Set up

Use Python 3.11 or newer with `pip` and `venv`.

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

On macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[dev]'
```

## Run

Validate the included sample in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m ai_trading_bot validate-data data/sample_ohlcv.csv
```

The sample contains 8 fictional daily bars dated January 2–11, 2024. Dates are UTC calendar labels. Corporate-action adjustments do not apply to this synthetic data. For your own CSV, use the exact column order `Date,Open,High,Low,Close,Volume` and ISO dates (`YYYY-MM-DD`). Rows must be in ascending date order.

The validator prints a message when it finds invalid market data.

Preview both strategies in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m ai_trading_bot preview-signals data/sample_ohlcv.csv --cash-limit 1000
```

Each signal uses prices available through the displayed close. `1` means target a long position and `0` means stay flat. Buy-and-hold signals long from the first close. The crossover signals long when the fast moving average is above the slow average and stays flat while the averages are forming or the fast average is at or below the slow one.

The default windows are 2 and 4 bars to fit the sample. Change them with `--fast-window` and `--slow-window`, keeping the fast window shorter. `Max shares` is the number of whole shares the cash limit covers at each closing price, assuming no fees. The preview reports signals and estimated sizes for each row.

Run the checks in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

On macOS or Linux:

```bash
.venv/bin/python -m ai_trading_bot validate-data data/sample_ohlcv.csv
.venv/bin/python -m ai_trading_bot preview-signals data/sample_ohlcv.csv --cash-limit 1000
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```
