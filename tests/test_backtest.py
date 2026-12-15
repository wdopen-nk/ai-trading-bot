from pathlib import Path

import pandas as pd
import pytest

from ai_trading_bot.__main__ import main
from ai_trading_bot.backtest import run_baseline_backtests

SAMPLE_CSV = Path(__file__).resolve().parents[1] / "data" / "sample_ohlcv.csv"


def make_bars(opens: list[float], closes: list[float]) -> pd.DataFrame:
    dates = pd.date_range("2024-01-02", periods=len(opens), freq="D", tz="UTC")
    bars = pd.DataFrame({"Open": opens, "Close": closes}, index=dates)
    bars["High"] = bars[["Open", "Close"]].max(axis=1)
    bars["Low"] = bars[["Open", "Close"]].min(axis=1)
    return bars


def test_baselines_fill_at_next_open_and_start_with_cash():
    bars = make_bars(
        [100, 120, 99, 110, 105, 94, 95],
        [100, 100, 103, 105, 98, 97, 96],
    )
    results = run_baseline_backtests(
        bars, cash=1000, spread=0, commission=0, fast_window=1, slow_window=3
    )

    hold = results["Buy and hold"]
    trade = hold.trades.iloc[0]

    assert trade["EntryTime"] == bars.index[1]
    assert trade["EntryPrice"] == 120
    assert trade["ExitTime"] == bars.index[-1]
    assert trade["ExitPrice"] == 95
    assert hold.equity.iloc[0] == 1000
    assert hold.max_drawdown_pct == pytest.approx(20)

    crossover = results["Moving average crossover"].trades.iloc[0]

    assert crossover["EntryTime"] == bars.index[3]
    assert crossover["EntryPrice"] == 110
    assert crossover["ExitTime"] == bars.index[5]
    assert crossover["ExitPrice"] == 94


def test_spread_and_both_commissions_reduce_equity():
    bars = make_bars([100] * 4, [100] * 4)
    results = run_baseline_backtests(bars, cash=1000, spread=0.01, commission=0.01)

    hold = results["Buy and hold"]
    trade = hold.trades.iloc[0]

    assert len(hold.trades) == 1
    assert trade["Size"] == 9
    assert trade["EntryPrice"] == 101
    assert trade["ExitPrice"] == 100
    assert hold.equity.iloc[-1] == pytest.approx(972.91)
    assert hold.total_return_pct == pytest.approx(-2.709)
    assert results["Moving average crossover"].trades.empty


def test_backtest_rejects_too_few_bars():
    with pytest.raises(ValueError, match="at least three bars"):
        run_baseline_backtests(make_bars([100, 100], [100, 100]), cash=1000)


def test_cli_writes_both_baselines(tmp_path: Path):
    main(["backtest", str(SAMPLE_CSV), "--cash", "1000", "--output-dir", str(tmp_path)])

    summary = pd.read_csv(tmp_path / "summary.csv", index_col="Strategy")
    equity = pd.read_csv(tmp_path / "equity.csv", index_col="Date")
    
    assert summary.index.tolist() == ["Buy and hold", "Moving average crossover"]
    assert equity.columns.tolist() == summary.index.tolist()
    assert len(equity) == 8
    assert (tmp_path / "equity.html").is_file()
