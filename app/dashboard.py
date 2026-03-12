from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


REPORTS_DIR = Path("reports")
SUMMARY_DIR = REPORTS_DIR / "summary"
METRICS_DIR = REPORTS_DIR / "metrics"
TIMESERIES_DIR = REPORTS_DIR / "timeseries"


@st.cache_data(show_spinner=False)
def load_strategy_rankings(path: Path) -> Optional[pd.DataFrame]:
    if not path.exists():
        return None
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def load_ticker_rankings(path: Path) -> Optional[pd.DataFrame]:
    if not path.exists():
        return None
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def load_benchmark_relative(path: Path) -> Optional[pd.DataFrame]:
    if not path.exists():
        return None
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def load_metrics_table(metrics_dir: Path) -> pd.DataFrame:
    files = sorted(metrics_dir.glob("*_metrics.csv"))
    if not files:
        return pd.DataFrame()
    frames = []
    for path in files:
        df = pd.read_csv(path)
        df["metrics_path"] = str(path)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def _parse_param_value(param_str: str, key: str) -> Optional[str]:
    for part in param_str.split(","):
        part = part.strip()
        if part.startswith(f"{key}="):
            return part.split("=", 1)[1]
    return None


def build_param_tag(strategy_name: str, strategy_params: str) -> str:
    if not strategy_params:
        return ""

    if strategy_name == "SmaCross":
        fast = _parse_param_value(strategy_params, "fast")
        slow = _parse_param_value(strategy_params, "slow")
        if fast and slow:
            return f"fast{fast}_slow{slow}"

    if strategy_name == "RsiMeanReversion":
        period = _parse_param_value(strategy_params, "period")
        oversold = _parse_param_value(strategy_params, "oversold")
        overbought = _parse_param_value(strategy_params, "overbought")
        if period and oversold and overbought:
            return f"rsi{period}_os{oversold}_ob{overbought}"

    return ""


def build_timeseries_path(row: pd.Series) -> Path:
    ticker = str(row.get("ticker", "")).lower()
    strategy_name = str(row.get("strategy_name", "")).lower()
    start_date = str(row.get("start_date", ""))
    end_date = str(row.get("end_date", ""))
    param_tag = build_param_tag(
        str(row.get("strategy_name", "")),
        str(row.get("strategy_params", "")),
    )

    parts = [ticker, strategy_name]
    if param_tag:
        parts.append(param_tag)
    parts.append(f"{start_date}_{end_date}")
    base_name = "_".join(parts)
    return TIMESERIES_DIR / f"{base_name}_timeseries.csv"


def format_metric(value: Optional[float]) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:.4f}"


st.set_page_config(
    page_title="Trading & Portfolio Analytics",
    layout="wide",
)

st.title("Trading & Portfolio Analytics Research Platform")
st.caption("Read-only dashboard based on persisted report artifacts")

strategy_rankings = load_strategy_rankings(
    SUMMARY_DIR / "strategy_rankings_2022-01-01_2024-01-01.csv"
)
ticker_rankings = load_ticker_rankings(
    SUMMARY_DIR / "ticker_rankings_2022-01-01_2024-01-01.csv"
)
benchmark_relative = load_benchmark_relative(
    SUMMARY_DIR / "benchmark_relative_2022-01-01_2024-01-01.csv"
)
metrics_table = load_metrics_table(METRICS_DIR)

if strategy_rankings is None or ticker_rankings is None or benchmark_relative is None:
    st.warning(
        "Missing summary artifacts. Run the benchmark analysis first to generate summary CSVs."
    )

st.subheader("Executive Summary")

if strategy_rankings is not None and not strategy_rankings.empty:
    best_return = strategy_rankings.sort_values(
        "avg_total_return", ascending=False
    ).iloc[0]
    best_sharpe = strategy_rankings.sort_values(
        "avg_sharpe_ratio", ascending=False
    ).iloc[0]
    best_drawdown = strategy_rankings.sort_values(
        "avg_max_drawdown", ascending=True
    ).iloc[0]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Best Avg Total Return",
            best_return["strategy_name"],
            format_metric(best_return["avg_total_return"]),
        )
    with col2:
        st.metric(
            "Best Avg Sharpe",
            best_sharpe["strategy_name"],
            format_metric(best_sharpe["avg_sharpe_ratio"]),
        )
    with col3:
        st.metric(
            "Best Avg Max Drawdown",
            best_drawdown["strategy_name"],
            format_metric(best_drawdown["avg_max_drawdown"]),
        )
else:
    st.info("Strategy rankings not available yet.")

st.subheader("Strategy Comparison")
if strategy_rankings is not None and not strategy_rankings.empty:
    st.dataframe(strategy_rankings)
else:
    st.info("No strategy ranking data available.")

st.subheader("Ticker Winners")
if ticker_rankings is not None and not ticker_rankings.empty:
    winners = ticker_rankings[ticker_rankings["rank_within_ticker"] == 1]
    st.dataframe(winners)
else:
    st.info("No ticker ranking data available.")

st.subheader("Benchmark-Relative Comparison")
if benchmark_relative is not None and not benchmark_relative.empty:
    st.dataframe(benchmark_relative)
else:
    st.info("No benchmark-relative data available.")

st.subheader("Run Explorer")

if metrics_table.empty:
    st.info("No metrics files found in reports/metrics.")
else:
    ticker_options = sorted(metrics_table["ticker"].dropna().unique())
    strategy_options = sorted(metrics_table["strategy_name"].dropna().unique())

    with st.sidebar:
        st.header("Filters")
        selected_ticker = st.selectbox("Ticker", ticker_options)
        selected_strategy = st.selectbox("Strategy", strategy_options)

    filtered = metrics_table[
        (metrics_table["ticker"] == selected_ticker)
        & (metrics_table["strategy_name"] == selected_strategy)
    ]

    if filtered.empty:
        st.warning("No runs match the selected ticker and strategy.")
    else:
        if "strategy_params" in filtered.columns:
            param_options = [p for p in filtered["strategy_params"].unique() if pd.notna(p)]
        else:
            param_options = []

        if len(param_options) > 1:
            selected_params = st.selectbox(
                "Strategy Parameters",
                param_options,
            )
            filtered = filtered[filtered["strategy_params"] == selected_params]
        elif len(param_options) == 1:
            selected_params = param_options[0]
        else:
            selected_params = ""

        row = filtered.iloc[0]

        st.markdown("**Run Metrics**")
        metric_cols = [
            "starting_value",
            "final_value",
            "total_return",
            "sharpe_ratio",
            "max_drawdown",
            "closed_trades",
            "winning_trades",
            "losing_trades",
        ]
        metrics_display = row[metric_cols].to_frame().rename(columns={row.name: "value"})
        metrics_display.index.name = "metric"
        st.dataframe(metrics_display)

        timeseries_path = build_timeseries_path(row)
        if timeseries_path.exists():
            ts = pd.read_csv(timeseries_path)
            if "date" in ts.columns:
                ts["date"] = pd.to_datetime(ts["date"], errors="coerce")

            st.markdown("**Equity Curve**")
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(ts["date"], ts["portfolio_value"], color="#2a6f97")
            ax.set_xlabel("Date")
            ax.set_ylabel("Portfolio Value")
            ax.grid(alpha=0.3)
            st.pyplot(fig, clear_figure=True)
        else:
            st.info(f"Timeseries file not found: {timeseries_path}")
