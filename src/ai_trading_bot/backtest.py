import math
from dataclasses import dataclass

import pandas as pd
from backtesting import Backtest, Strategy

from ai_trading_bot.strategies import (
    DEFAULT_FAST_WINDOW,
    DEFAULT_SLOW_WINDOW,
    baseline_targets,
)

DEFAULT_SPREAD = 0.001
DEFAULT_COMMISSION = 0.001
_ENTRY_CASH_FRACTION = 0.9999


@dataclass(frozen=True)
class BacktestResult:
    equity: pd.Series
    trades: pd.DataFrame

    @property
    def total_return_pct(self) -> float:
        return float((self.equity.iloc[-1] / self.equity.iloc[0] - 1) * 100)

    @property
    def max_drawdown_pct(self) -> float:
        drawdown = 1 - self.equity / self.equity.cummax()
        return float(drawdown.max() * 100)


class LongOnlySignals(Strategy):
    def init(self):
        self.bar_count = len(self.data)

        # Backtesting.py first processes orders at the second bar's open.
        if self.data.Target[0] == 1:
            self.buy(size=_ENTRY_CASH_FRACTION)

    def next(self):
        bar = len(self.data)

        if bar == self.bar_count:
            return

        # Target cash on the penultimate close to liquidate at the final open.
        go_long = bar < self.bar_count - 1 and self.data.Target[-1] == 1

        if go_long and not self.position:
            self.buy(size=_ENTRY_CASH_FRACTION)

        elif not go_long and self.position:
            self.position.close()


def run_baseline_backtests(
    bars: pd.DataFrame,
    *,
    cash: float,
    spread: float = DEFAULT_SPREAD,
    commission: float = DEFAULT_COMMISSION,
    fast_window: int = DEFAULT_FAST_WINDOW,
    slow_window: int = DEFAULT_SLOW_WINDOW,
) -> dict[str, BacktestResult]:
    targets = baseline_targets(bars["Close"], fast_window, slow_window)
    
    return run_signal_backtests(
        bars, targets, cash=cash, spread=spread, commission=commission
    )


def run_signal_backtests(
    bars: pd.DataFrame,
    targets: dict[str, pd.Series],
    *,
    cash: float,
    spread: float = DEFAULT_SPREAD,
    commission: float = DEFAULT_COMMISSION,
) -> dict[str, BacktestResult]:
    if len(bars) < 3:
        raise ValueError("A backtest needs at least three bars")

    if not bars.index.is_monotonic_increasing or not bars.index.is_unique:
        raise ValueError("Backtests require unique bars in ascending date order")

    if not math.isfinite(cash) or cash <= 0:
        raise ValueError("Starting cash must be finite and positive")

    if not 0 <= spread < 1:
        raise ValueError("Spread must be at least 0 and below 1")

    if not 0 <= commission < 0.1:
        raise ValueError("Commission must be at least 0 and below 0.10")

    results = {}

    for name, signals in targets.items():
        if not signals.index.equals(bars.index) or not signals.isin([0, 1]).all():
            raise ValueError(f"{name} requires one long or flat target per bar")

        simulator = Backtest(
            bars.assign(Target=signals),
            LongOnlySignals,
            cash=cash,
            spread=spread,
            commission=commission,
            margin=1,
            trade_on_close=False,
        )

        stats = simulator.run()
        equity = stats["_equity_curve"]["Equity"].copy()

        # The first close precedes any fills. Restore cash before broker marking.
        equity.iloc[0] = cash
        results[name] = BacktestResult(equity=equity, trades=stats["_trades"])

    return results
