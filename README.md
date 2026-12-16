# AI Trading Bot

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A Python toolkit for previewing and backtesting trading strategies on daily price data.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Contributing](#contributing)
- [License](#license)

## Overview

AI Trading Bot compares buy-and-hold with a simple moving average crossover on daily data for one asset. Both backtests use the same starting cash, order timing, and trading costs so you can compare their return and drawdown on equal terms.

The project is for developers who want to inspect strategy signals or run reproducible historical simulations from a local CSV. The included sample has eight fictional daily bars from January 2–11, 2024, so you can try the commands immediately.

## Features

- Validate daily open, high, low, close, and volume (OHLCV) CSV data.
- Preview both strategies and estimate how many whole shares a cash budget covers.
- Backtest both strategies with fills at the next open and configurable spread and commissions.
- Compare total return, maximum drawdown, and completed trade counts.
- Export daily equity values and an interactive HTML report that opens offline.

## Installation

### Prerequisites

- Python 3.11 or newer with `pip` and `venv`.
- Git to clone the repository.

### Quick Start

```bash
git clone https://github.com/wdopen-nk/ai-trading-bot.git
cd ai-trading-bot
```

Create the environment and install the package in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

On macOS or Linux, run these commands.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[dev]'
```

## Usage

Run the examples from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m ai_trading_bot validate-data data/sample_ohlcv.csv
.\.venv\Scripts\python.exe -m ai_trading_bot preview-signals data/sample_ohlcv.csv --cash-limit 1000
.\.venv\Scripts\python.exe -m ai_trading_bot backtest data/sample_ohlcv.csv --cash 1000
```

On macOS or Linux, use the following commands.

```bash
.venv/bin/python -m ai_trading_bot validate-data data/sample_ohlcv.csv
.venv/bin/python -m ai_trading_bot preview-signals data/sample_ohlcv.csv --cash-limit 1000
.venv/bin/python -m ai_trading_bot backtest data/sample_ohlcv.csv --cash 1000
```

For your own CSV, use the column order `Date,Open,High,Low,Close,Volume` and unique dates in ascending `YYYY-MM-DD` order. The loader uses UTC calendar dates. The validator reports the date range or explains which data check failed.

In the signal preview, `1` means target a long position and `0` means stay flat. Buy-and-hold signals long from the first close. The crossover signals long when the fast moving average is above the slow average and stays flat while the averages are forming or the fast average is at or below the slow one. `Max shares` shows how many whole shares the cash limit covers at each close before fees.

Backtesting.py simulates orders for a single asset with at least three daily bars. Each signal uses information through its bar's close, and orders fill at the next bar's open. The simulator uses whole shares and reserves 0.01% of available cash when sizing each buy. Both strategies close any remaining position at the final bar's open.

The backtest prints total return, maximum drawdown as a positive percentage, and completed trade counts. It writes the following files to the report directory. Repeated runs to the same directory replace those files.

- `equity.html` contains the summary and interactive equity chart.
- `summary.csv` contains the metrics for both baselines.
- `equity.csv` contains the daily portfolio values for both baselines.

## API Reference

| Function | Module | Returns |
| --- | --- | --- |
| `load_ohlcv_csv(path)` | `ai_trading_bot.market_data` | Validated daily bars as a pandas DataFrame. |
| `buy_and_hold(close_prices)` | `ai_trading_bot.strategies` | One long signal (`1`) per close. |
| `moving_average_crossover(close_prices, fast_window=2, slow_window=4)` | `ai_trading_bot.strategies` | A series of long (`1`) or flat (`0`) signals. |
| `max_affordable_shares(price, cash_limit)` | `ai_trading_bot.position_sizing` | The number of whole shares the budget covers before fees. |
| `run_baseline_backtests(bars, *, cash, ...)` | `ai_trading_bot.backtest` | A dictionary keyed by strategy name, with equity, trades, return, and drawdown available on each result. |

```python
from ai_trading_bot.backtest import run_baseline_backtests
from ai_trading_bot.market_data import load_ohlcv_csv

bars = load_ohlcv_csv("data/sample_ohlcv.csv")
results = run_baseline_backtests(bars, cash=1000)
print(results["Buy and hold"].total_return_pct)
```

## Configuration

Set these options on the command line. The CSV commands run on local files and require no environment variables.

| Option | Commands | Default | Effect |
| --- | --- | --- | --- |
| `--cash-limit` | `preview-signals` | Required | Sets the cash budget for the share estimate. |
| `--cash` | `backtest` | Required | Sets the starting cash for each strategy. |
| `--fast-window` | `preview-signals`, `backtest` | `2` | Sets the number of bars in the fast average. |
| `--slow-window` | `preview-signals`, `backtest` | `4` | Sets the number of bars in the slow average. |
| `--spread` | `backtest` | `0.001` (0.1%) | Raises the simulated buy price by this fraction. |
| `--commission` | `backtest` | `0.001` (0.1%) | Charges this fraction at entry and exit. |
| `--output-dir` | `backtest` | `outputs/backtest/` | Sets the directory for the three report files. |

Keep the fast window at least `1` and shorter than the slow window. Set both cost rates to `0` to run a backtest without trading costs.

## Contributing

Install the development dependencies with the `[dev]` option above. Add tests for behavior changes and run the same checks as GitHub Actions before opening a pull request.

In PowerShell, run these checks.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

On macOS or Linux, run these checks.

```bash
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

## License

This project is released under the [MIT License](LICENSE).
