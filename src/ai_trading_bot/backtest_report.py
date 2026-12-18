from html import escape
from itertools import cycle
from pathlib import Path

import pandas as pd
from bokeh.embed import file_html
from bokeh.layouts import column
from bokeh.models import Div
from bokeh.plotting import figure
from bokeh.resources import INLINE

from ai_trading_bot.backtest import BacktestResult


def save_backtest_report(results: dict[str, BacktestResult], output_dir: Path, *, details: str) -> pd.DataFrame:
    summary = pd.DataFrame.from_dict(
        {
            name: {
                "Total return (%)": result.total_return_pct,
                "Max drawdown (%)": result.max_drawdown_pct,
                "Trades": len(result.trades),
            }
            for name, result in results.items()
        },
        orient="index",
    )

    summary.index.name = "Strategy"
    equity = pd.DataFrame({name: result.equity for name, result in results.items()})
    chart_dates = pd.to_datetime(equity.index, utc=True).tz_localize(None)

    chart = figure(
        title="Backtest equity curves",
        x_axis_type="datetime",
        x_axis_label="Trading date (UTC)",
        y_axis_label="Portfolio value",
        height=440,
        max_width=1050,
        sizing_mode="stretch_width",
    )

    colors = cycle(("#2456A6", "#B85220", "#237254"))

    for name, values in equity.items():
        chart.line(
            chart_dates,
            values,
            legend_label=name,
            line_color=next(colors),
            line_width=3,
        )

    chart.legend.location = "top_left"
    chart.legend.click_policy = "hide"

    table = summary.to_html(float_format=lambda value: f"{value:.2f}")
    metrics = Div(text=f"<p>{escape(details)}</p>{table}", sizing_mode="stretch_width")
    report = column(metrics, chart, max_width=1050, sizing_mode="stretch_width")

    output_dir.mkdir(parents=True, exist_ok=True)

    summary.to_csv(output_dir / "summary.csv")
    equity.to_csv(output_dir / "equity.csv", index_label="Date")

    (output_dir / "equity.html").write_text(
        file_html(report, INLINE, "Backtest equity curves"), encoding="utf-8"
    )

    return summary
