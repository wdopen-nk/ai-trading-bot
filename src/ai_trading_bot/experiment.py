from dataclasses import dataclass

import pandas as pd
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ai_trading_bot.backtest import (
    DEFAULT_COMMISSION,
    DEFAULT_SPREAD,
    BacktestResult,
    run_signal_backtests,
)
from ai_trading_bot.strategies import (
    DEFAULT_FAST_WINDOW,
    DEFAULT_SLOW_WINDOW,
    baseline_targets,
)

MODEL_NAME = "Logistic regression"
MODEL_SEED = 42
MIN_BARS = 80


@dataclass(frozen=True)
class ExperimentResult:
    backtests: dict[str, BacktestResult]
    classification: pd.DataFrame
    predictions: pd.DataFrame
    details: str


def build_features(bars: pd.DataFrame) -> pd.DataFrame:
    """Build features using only information through each bar's close."""
    close = bars["Close"]
    daily_return = close.pct_change()
    
    return pd.DataFrame(
        {
            "return_1": daily_return,
            "return_5": close.pct_change(5),
            "intraday_return": close / bars["Open"] - 1,
            "daily_range": (bars["High"] - bars["Low"]) / close,
            "volatility_5": daily_return.rolling(5).std(),
        }
    )


def classification_scores(actual: pd.Series, predicted: pd.Series) -> dict[str, float]:
    return {
        "Accuracy": accuracy_score(actual, predicted),
        "Precision (up)": precision_score(actual, predicted, zero_division=0),
        "Recall (up)": recall_score(actual, predicted, zero_division=0),
    }


def run_model_experiment(
    bars: pd.DataFrame,
    *,
    cash: float,
    spread: float = DEFAULT_SPREAD,
    commission: float = DEFAULT_COMMISSION,
    fast_window: int = DEFAULT_FAST_WINDOW,
    slow_window: int = DEFAULT_SLOW_WINDOW,
) -> ExperimentResult:
    if len(bars) < MIN_BARS:
        raise ValueError(f"The model experiment needs at least {MIN_BARS} daily bars")
    
    if not bars.index.is_monotonic_increasing or not bars.index.is_unique:
        raise ValueError("The experiment needs unique bars in ascending date order")

    close = bars["Close"]
    features = build_features(bars).iloc[5:-1]
    has_infinity = features.isin([float("inf"), -float("inf")]).any().any()

    if features.isna().any().any() or has_infinity:
        raise ValueError("The experiment requires finite features")
    
    target = close.shift(-1).gt(close).astype(int).loc[features.index]

    train_end = len(features) * 3 // 5
    test_start = len(features) * 4 // 5

    # Omit each boundary label because it would use the next period's first close.
    train = features.iloc[: train_end - 1]
    validation = features.iloc[train_end : test_start - 1]
    test = features.iloc[test_start:]
    train_target = target.loc[train.index]

    folds = TimeSeriesSplit(n_splits=4, gap=1)
    for fit_rows, _ in folds.split(train):
        if train_target.iloc[fit_rows].nunique() < 2:
            raise ValueError("Each training fold needs both up and non-up days")

    pipeline = make_pipeline(
        StandardScaler(), LogisticRegression(random_state=MODEL_SEED)
    )
    
    search = GridSearchCV(
        pipeline,
        {"logisticregression__C": [0.1, 1.0, 10.0]},
        cv=folds,
        scoring="accuracy",
        error_score="raise",
    )

    search.fit(train, train_target)

    validation_signals = pd.Series(
        search.predict_proba(validation)[:, 1] >= 0.5, index=validation.index
    ).astype(int)

    pretest = features.iloc[: test_start - 1]
    model = clone(search.best_estimator_).fit(pretest, target.loc[pretest.index])

    probabilities = pd.Series(model.predict_proba(test)[:, 1], index=test.index)
    predictions = pd.DataFrame(
        {"Actual up": target.loc[test.index], "Probability up": probabilities}
    )

    predictions["Model signal"] = probabilities.ge(0.5).astype(int)

    # Keep one more OHLCV bar for the final fill and use the same period for all runs.
    test_bars = bars.loc[test.index[0] :]
    targets = {
        name: signals.loc[test_bars.index]
        for name, signals in baseline_targets(close, fast_window, slow_window).items()
    }

    targets[MODEL_NAME] = predictions["Model signal"].reindex(
        test_bars.index, fill_value=0
    )

    scores = {
        f"Validation - {MODEL_NAME}": classification_scores(
            target.loc[validation.index], validation_signals
        )
    }

    for name, signals in targets.items():
        scores[f"Test - {name}"] = classification_scores(
            predictions["Actual up"], signals.loc[test.index]
        )

    backtests = run_signal_backtests(
        test_bars, targets, cash=cash, spread=spread, commission=commission
    )

    model_return = backtests[MODEL_NAME].total_return_pct
    gaps = ", ".join(
        f"{model_return - result.total_return_pct:+.2f} pp vs {name}"
        for name, result in backtests.items()
        if name != MODEL_NAME
    )

    selected_c = search.best_params_["logisticregression__C"]
    details = (
        f"Train {date_range(train)} | Validation {date_range(validation)} | "
        f"Test {date_range(test)} (signal dates) | "
        f"C {selected_c:g} | 4 CV folds, gap 1 | "
        f"CV accuracy {search.best_score_:.1%} | "
        f"Threshold 0.50 | Model seed {MODEL_SEED} | After-cost return gaps {gaps}"
    )

    classification = pd.DataFrame.from_dict(scores, orient="index")

    return ExperimentResult(backtests, classification, predictions, details)


def date_range(frame: pd.DataFrame) -> str:
    return f"{frame.index[0].date()} to {frame.index[-1].date()}"
