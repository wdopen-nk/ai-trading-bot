# AI Trading Bot

AI Trading Bot is built using Python for developing and evaluating automated trading strategies.

## What is implemented

- An installable Python package in `src/ai_trading_bot/`.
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

The current runnable checks verify the package installation and code quality. In PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

On macOS or Linux:

```bash
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```
