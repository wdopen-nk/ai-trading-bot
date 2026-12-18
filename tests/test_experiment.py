import random
from itertools import accumulate

import pandas as pd
import pytest

from ai_trading_bot.experiment import MODEL_NAME, build_features, run_model_experiment


@pytest.fixture
def history() -> pd.DataFrame:
    changes = random.Random(42).choices([-2, -1, 1, 2], k=120)
    dates = pd.date_range("2023-01-02", periods=len(changes), freq="B", tz="UTC")
    close = pd.Series(list(accumulate(changes, initial=100))[1:], index=dates)

    return pd.DataFrame(
        {"Open": close, "High": close + 1, "Low": close - 1, "Close": close}
    )


def test_features_do_not_change_when_future_rows_are_removed(history):
    features = build_features(history)
    pd.testing.assert_frame_equal(features.iloc[:20], build_features(history.iloc[:20]))


def test_experiment_uses_same_held_out_bars_for_all_strategies(history):
    result = run_model_experiment(history, cash=1000)
    test_dates = result.predictions.index
    expected_labels = history["Close"].shift(-1).gt(history["Close"]).astype(int)

    pd.testing.assert_series_equal(
        result.predictions["Actual up"],
        expected_labels.loc[test_dates],
        check_names=False,
    )

    assert set(result.backtests) == {
        MODEL_NAME,
        "Buy and hold",
        "Moving average crossover",
    }

    for backtest in result.backtests.values():
        assert backtest.equity.index.equals(history.loc[test_dates[0] :].index)
        assert backtest.equity.iloc[0] == 1000


def test_future_test_prices_cannot_change_earlier_predictions(history):
    original = run_model_experiment(history, cash=1000)
    revised = history.copy()
    revised.loc[original.predictions.index[2] :] *= 2
    changed = run_model_experiment(revised, cash=1000)

    pd.testing.assert_series_equal(
        original.classification.iloc[0], changed.classification.iloc[0]
    )
    
    pd.testing.assert_series_equal(
        original.predictions["Probability up"].iloc[:2],
        changed.predictions["Probability up"].iloc[:2],
    )


def test_experiment_rejects_short_history(history):
    with pytest.raises(ValueError, match="at least 80"):
        run_model_experiment(history.iloc[:8], cash=1000)
