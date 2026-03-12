from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd


BENCHMARK_STRATEGY = "BuyAndHold"


def load_summary_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    for col in ["total_return", "sharpe_ratio", "max_drawdown"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def _build_benchmark_maps(df: pd.DataFrame) -> Tuple[Dict[str, float], Dict[str, float], Dict[str, float]]:
    benchmark = df[df["strategy_name"] == BENCHMARK_STRATEGY]
    total_return_map = benchmark.set_index("ticker")["total_return"].to_dict()
    sharpe_map = benchmark.set_index("ticker")["sharpe_ratio"].to_dict()
    drawdown_map = benchmark.set_index("ticker")["max_drawdown"].to_dict()
    return total_return_map, sharpe_map, drawdown_map


def build_benchmark_relative_table(df: pd.DataFrame) -> pd.DataFrame:
    total_return_map, sharpe_map, drawdown_map = _build_benchmark_maps(df)

    relative = df.copy()
    relative["benchmark_total_return"] = relative["ticker"].map(total_return_map)
    relative["benchmark_sharpe_ratio"] = relative["ticker"].map(sharpe_map)
    relative["benchmark_max_drawdown"] = relative["ticker"].map(drawdown_map)

    relative["excess_total_return_vs_buyhold"] = (
        relative["total_return"] - relative["benchmark_total_return"]
    )
    relative["sharpe_diff_vs_buyhold"] = (
        relative["sharpe_ratio"] - relative["benchmark_sharpe_ratio"]
    )
    relative["max_drawdown_diff_vs_buyhold"] = (
        relative["max_drawdown"] - relative["benchmark_max_drawdown"]
    )

    mask = relative["strategy_name"] == BENCHMARK_STRATEGY
    relative.loc[mask, "excess_total_return_vs_buyhold"] = 0.0
    relative.loc[mask, "sharpe_diff_vs_buyhold"] = 0.0
    relative.loc[mask, "max_drawdown_diff_vs_buyhold"] = 0.0

    return relative


def build_strategy_rankings(df: pd.DataFrame) -> pd.DataFrame:
    total_return_map, _, _ = _build_benchmark_maps(df)

    grouped = df.groupby("strategy_name", dropna=False)
    rankings = grouped.agg(
        avg_total_return=("total_return", "mean"),
        median_total_return=("total_return", "median"),
        avg_sharpe_ratio=("sharpe_ratio", "mean"),
        avg_max_drawdown=("max_drawdown", "mean"),
    ).reset_index()

    # Count winning tickers by total return (ties count for all winners)
    max_returns = df.groupby("ticker")["total_return"].transform("max")
    df_with_wins = df.copy()
    df_with_wins["is_best"] = df_with_wins["total_return"] == max_returns
    win_counts = (
        df_with_wins.groupby("strategy_name")["is_best"].sum().reset_index()
    )
    rankings = rankings.merge(win_counts, on="strategy_name", how="left")
    rankings = rankings.rename(columns={"is_best": "winning_tickers"})

    # Count times beat BuyAndHold by total return
    df_vs = df.copy()
    df_vs["benchmark_total_return"] = df_vs["ticker"].map(total_return_map)
    df_vs["beat_buyhold"] = df_vs["total_return"] > df_vs["benchmark_total_return"]
    beat_counts = (
        df_vs.groupby("strategy_name")["beat_buyhold"].sum().reset_index()
    )
    rankings = rankings.merge(beat_counts, on="strategy_name", how="left")

    rankings = rankings.rename(columns={"beat_buyhold": "beat_buyhold_count"})

    rankings = rankings.sort_values(
        by=["avg_total_return", "avg_sharpe_ratio", "avg_max_drawdown"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
    rankings["rank"] = rankings.index + 1

    return rankings


def build_ticker_rankings(df: pd.DataFrame) -> pd.DataFrame:
    ranked = df.copy()
    ranked = ranked.sort_values(
        by=["ticker", "total_return", "sharpe_ratio", "max_drawdown"],
        ascending=[True, False, False, True],
    )
    ranked["rank_within_ticker"] = (
        ranked.groupby("ticker").cumcount() + 1
    )
    return ranked


def save_dataframe_csv(df: pd.DataFrame, path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def _extract_date_range(input_path: Path) -> str:
    stem = input_path.stem
    prefix = "strategy_benchmark_comparison_"
    if stem.startswith(prefix):
        return stem[len(prefix) :]
    return "unknown_range"


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark analysis for strategy runs")
    parser.add_argument(
        "--input",
        default="reports/summary/strategy_benchmark_comparison_2022-01-01_2024-01-01.csv",
        help="Path to strategy benchmark summary CSV",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    date_range = _extract_date_range(input_path)

    df = load_summary_csv(str(input_path))

    benchmark_relative = build_benchmark_relative_table(df)
    strategy_rankings = build_strategy_rankings(df)
    ticker_rankings = build_ticker_rankings(df)

    base_dir = input_path.parent
    benchmark_path = base_dir / f"benchmark_relative_{date_range}.csv"
    strategy_path = base_dir / f"strategy_rankings_{date_range}.csv"
    ticker_path = base_dir / f"ticker_rankings_{date_range}.csv"

    save_dataframe_csv(benchmark_relative, str(benchmark_path))
    save_dataframe_csv(strategy_rankings, str(strategy_path))
    save_dataframe_csv(ticker_rankings, str(ticker_path))

    print("Generated summary files:")
    print(str(benchmark_path))
    print(str(strategy_path))
    print(str(ticker_path))

    if not strategy_rankings.empty:
        best_return = strategy_rankings.sort_values(
            by="avg_total_return", ascending=False
        ).iloc[0]
        best_sharpe = strategy_rankings.sort_values(
            by="avg_sharpe_ratio", ascending=False
        ).iloc[0]
        best_drawdown = strategy_rankings.sort_values(
            by="avg_max_drawdown", ascending=True
        ).iloc[0]

        print("\nBest strategy by average total return:")
        print(f"{best_return['strategy_name']} ({best_return['avg_total_return']:.4f})")
        print("Best strategy by average Sharpe:")
        print(f"{best_sharpe['strategy_name']} ({best_sharpe['avg_sharpe_ratio']:.4f})")
        print("Best strategy by average max drawdown:")
        print(
            f"{best_drawdown['strategy_name']} ({best_drawdown['avg_max_drawdown']:.4f}%)"
        )

        print("\nTimes beat BuyAndHold:")
        for _, row in strategy_rankings.iterrows():
            print(f"{row['strategy_name']}: {int(row['beat_buyhold_count'])}")

    if not ticker_rankings.empty:
        winners = ticker_rankings[ticker_rankings["rank_within_ticker"] == 1]
        print("\nPer-ticker winners:")
        for _, row in winners.iterrows():
            print(
                f"{row['ticker']}: {row['strategy_name']} "
                f"({row['total_return']:.4f})"
            )


if __name__ == "__main__":
    main()
