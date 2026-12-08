# AI Trading Bot

AI Trading Bot is built with Python for developing and evaluating automated trading strategies.

## What is implemented

- An installable Python package in `src/ai_trading_bot/`.
- A CSV loader that validates daily OHLCV prices, volume, dates, and ordering, then returns a pandas DataFrame.
- A command to validate a CSV file and report its date range.
- A reproducible synthetic CSV sample in `data/sample_ohlcv.csv`.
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

Run the checks in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

On macOS or Linux:

```bash
.venv/bin/python -m ai_trading_bot validate-data data/sample_ohlcv.csv
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```
