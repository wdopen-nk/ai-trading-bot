import pandas as pd
import pytest

from ai_trading_bot.position_sizing import max_affordable_shares
from ai_trading_bot.strategies import buy_and_hold, moving_average_crossover


def test_buy_and_hold_stays_long_from_the_first_close():
    closes = pd.Series([100.0, 90.0, 105.0], index=["day 1", "day 2", "day 3"])

    signals = buy_and_hold(closes)

    assert signals.tolist() == [1, 1, 1]
    assert signals.index.equals(closes.index)


def test_crossover_waits_for_history_and_can_return_to_flat():
    closes = pd.Series([10.0, 11.0, 12.0, 11.0, 10.0, 10.0, 10.0, 11.0])

    signals = moving_average_crossover(closes, fast_window=2, slow_window=3)

    assert signals.tolist() == [0, 0, 1, 1, 0, 0, 0, 1]
    assert signals.iloc[:4].equals(moving_average_crossover(closes.iloc[:4], 2, 3))


@pytest.mark.parametrize(("fast", "slow"), [(0, 4), (4, 4), (5, 4)])
def test_crossover_rejects_invalid_windows(fast: int, slow: int):
    with pytest.raises(ValueError, match="1 <= fast < slow"):
        moving_average_crossover(pd.Series([100.0]), fast, slow)


@pytest.mark.parametrize(
    ("price", "cash_limit", "shares"),
    [(30.0, 100.0, 3), (0.10, 0.30, 3), (101.0, 100.0, 0), (10.0, 0.0, 0)],
)
def test_position_size_respects_cash_limit(
    price: float, cash_limit: float, shares: int
):
    assert max_affordable_shares(price, cash_limit) == shares


@pytest.mark.parametrize(
    ("price", "cash_limit", "message"),
    [(0.0, 100.0, "Share price"), (10.0, -1.0, "Cash limit")],
)
def test_position_size_rejects_invalid_inputs(
    price: float, cash_limit: float, message: str
):
    with pytest.raises(ValueError, match=message):
        max_affordable_shares(price, cash_limit)
