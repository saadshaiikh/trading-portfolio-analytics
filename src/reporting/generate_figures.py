from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def _ensure_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _save_figure(fig: plt.Figure, path: Path) -> None:
    _ensure_dir(path)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(str(path))


def _bar_chart(series: pd.Series, title: str, ylabel: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(7, 4))
    series.plot(kind="bar", ax=ax, color="#2a6f97")
    ax.set_title(title)
    ax.set_xlabel("Strategy")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.3)
    return fig


def main() -> None:
    summary_path = Path(
        "reports/summary/strategy_benchmark_comparison_2022-01-01_2024-01-01.csv"
    )
    strategy_rankings_path = Path(
        "reports/summary/strategy_rankings_2022-01-01_2024-01-01.csv"
    )
    ticker_rankings_path = Path(
        "reports/summary/ticker_rankings_2022-01-01_2024-01-01.csv"
    )
    benchmark_relative_path = Path(
        "reports/summary/benchmark_relative_2022-01-01_2024-01-01.csv"
    )

    figures_dir = Path("reports/figures")
    figures_dir.mkdir(parents=True, exist_ok=True)

    strategy_rankings = pd.read_csv(strategy_rankings_path)
    ticker_rankings = pd.read_csv(ticker_rankings_path)
    benchmark_relative = pd.read_csv(benchmark_relative_path)

    # Average total return by strategy
    avg_return = (
        strategy_rankings.set_index("strategy_name")["avg_total_return"]
        .sort_values(ascending=False)
    )
    fig = _bar_chart(
        avg_return,
        "Average Total Return by Strategy",
        "Average Total Return",
    )
    _save_figure(fig, figures_dir / "avg_total_return_by_strategy.png")

    # Average Sharpe ratio by strategy
    avg_sharpe = (
        strategy_rankings.set_index("strategy_name")["avg_sharpe_ratio"]
        .sort_values(ascending=False)
    )
    fig = _bar_chart(
        avg_sharpe,
        "Average Sharpe Ratio by Strategy",
        "Average Sharpe Ratio",
    )
    _save_figure(fig, figures_dir / "avg_sharpe_by_strategy.png")

    # Average max drawdown by strategy
    avg_drawdown = (
        strategy_rankings.set_index("strategy_name")["avg_max_drawdown"]
        .sort_values(ascending=True)
    )
    fig = _bar_chart(
        avg_drawdown,
        "Average Max Drawdown by Strategy",
        "Average Max Drawdown (%)",
    )
    _save_figure(fig, figures_dir / "avg_drawdown_by_strategy.png")

    # Per-ticker winning strategy
    winners = ticker_rankings[ticker_rankings["rank_within_ticker"] == 1].copy()
    winners = winners.sort_values("ticker")
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(
        winners["ticker"],
        winners["total_return"],
        color="#3a7ca5",
    )
    ax.set_title("Per-Ticker Winning Strategy")
    ax.set_xlabel("Ticker")
    ax.set_ylabel("Total Return")
    ax.grid(axis="y", alpha=0.3)

    for bar, strategy in zip(bars, winners["strategy_name"], strict=False):
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            strategy,
            ha="center",
            va="bottom",
            fontsize=8,
            rotation=0,
        )

    _save_figure(fig, figures_dir / "per_ticker_winners.png")

    # Excess return vs BuyAndHold by strategy and ticker
    pivot = benchmark_relative.pivot_table(
        index="ticker",
        columns="strategy_name",
        values="excess_total_return_vs_buyhold",
        aggfunc="mean",
    )
    pivot = pivot.reindex(sorted(pivot.index))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    pivot.plot(kind="bar", ax=ax)
    ax.set_title("Excess Return vs BuyAndHold")
    ax.set_xlabel("Ticker")
    ax.set_ylabel("Excess Total Return")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(title="Strategy", fontsize=8)

    _save_figure(fig, figures_dir / "excess_return_vs_buyhold.png")


if __name__ == "__main__":
    main()
