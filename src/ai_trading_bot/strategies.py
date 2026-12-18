import pandas as pd

DEFAULT_FAST_WINDOW = 2
DEFAULT_SLOW_WINDOW = 4


def buy_and_hold(close_prices: pd.Series) -> pd.Series:
    return pd.Series(1, index=close_prices.index, dtype=int)


def moving_average_crossover(
    close_prices: pd.Series,
    fast_window: int = DEFAULT_FAST_WINDOW,
    slow_window: int = DEFAULT_SLOW_WINDOW,
) -> pd.Series:

    if not 1 <= fast_window < slow_window:
        raise ValueError("Moving average windows must satisfy 1 <= fast < slow")

    fast_average = close_prices.rolling(fast_window).mean()
    slow_average = close_prices.rolling(slow_window).mean()

    return (fast_average > slow_average).astype(int)


def baseline_targets(close_prices: pd.Series, fast_window: int, slow_window: int) -> dict[str, pd.Series]:
    return {
        "Buy and hold": buy_and_hold(close_prices),
        "Moving average crossover": moving_average_crossover(
            close_prices, fast_window, slow_window
        ),
    }
