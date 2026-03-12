from pathlib import Path

from backtests.runner import run_single_asset_backtest
from data.loaders import download_yahoo_data
from reporting.save_results import (
    save_metrics_csv,
    save_metrics_json,
    save_summary_csv,
    save_timeseries_csv,
)
from strategies.buy_and_hold import BuyAndHold
from strategies.rsi_mean_reversion import RsiMeanReversion
from strategies.sma_cross import SmaCross


def main() -> None:
    tickers: list[str] = ["AAPL", "MSFT", "NVDA", "SPY"]
    start_date = "2022-01-01"
    end_date = "2024-01-01"

    strategy_runs = [
        {
            "name": BuyAndHold.__name__,
            "class": BuyAndHold,
            "kwargs": {},
            "param_tag": "",
            "param_str": "",
        },
        {
            "name": SmaCross.__name__,
            "class": SmaCross,
            "kwargs": {"fast": 5, "slow": 20},
            "param_tag": "fast5_slow20",
            "param_str": "fast=5,slow=20",
        },
        {
            "name": RsiMeanReversion.__name__,
            "class": RsiMeanReversion,
            "kwargs": {"period": 14, "oversold": 30, "overbought": 70},
            "param_tag": "rsi14_os30_ob70",
            "param_str": "period=14,oversold=30,overbought=70",
        },
    ]

    metrics_dir = Path("reports/metrics")
    timeseries_dir = Path("reports/timeseries")
    summary_dir = Path("reports/summary")
    metrics_dir.mkdir(parents=True, exist_ok=True)
    timeseries_dir.mkdir(parents=True, exist_ok=True)
    summary_dir.mkdir(parents=True, exist_ok=True)

    summary_rows: list[dict] = []
    success_count = 0
    failure_count = 0
    total_runs = len(tickers) * len(strategy_runs)

    for strategy in strategy_runs:
        for ticker in tickers:
            strategy_name = strategy["name"]
            print(f"\nRunning {strategy_name} for {ticker}...")
            try:
                df = download_yahoo_data(ticker, start_date, end_date)
                results = run_single_asset_backtest(
                    df,
                    strategy["class"],
                    ticker=ticker,
                    start_date=start_date,
                    end_date=end_date,
                    plot=False,
                    strategy_kwargs=strategy["kwargs"],
                )

                metrics = results["metrics"]
                metrics["strategy_name"] = strategy_name
                metrics["strategy_params"] = strategy["param_str"]
                timeseries = results["timeseries"]

                base_name_parts = [
                    ticker.lower(),
                    strategy_name.lower(),
                ]
                if strategy["param_tag"]:
                    base_name_parts.append(strategy["param_tag"])
                base_name_parts.append(f"{start_date}_{end_date}")
                base_name = "_".join(base_name_parts)

                metrics_json_path = metrics_dir / f"{base_name}_metrics.json"
                metrics_csv_path = metrics_dir / f"{base_name}_metrics.csv"
                timeseries_csv_path = timeseries_dir / f"{base_name}_timeseries.csv"

                save_metrics_json(metrics, str(metrics_json_path))
                save_metrics_csv(metrics, str(metrics_csv_path))
                save_timeseries_csv(timeseries, str(timeseries_csv_path))

                print(f"Saved metrics to {metrics_json_path}")
                print(f"Saved metrics to {metrics_csv_path}")
                print(f"Saved timeseries to {timeseries_csv_path}")

                summary_rows.append(metrics)
                success_count += 1
            except Exception as exc:
                failure_count += 1
                print(f"Error running {strategy_name} for {ticker}: {exc}")

    summary_path = summary_dir / f"strategy_benchmark_comparison_{start_date}_{end_date}.csv"
    if summary_rows:
        save_summary_csv(summary_rows, str(summary_path))
        print("\nStrategy benchmark summary saved:")
        print(str(summary_path))
    else:
        print("\nNo successful runs. Summary not saved.")

    print(
        f"\nBatch complete. Attempted: {total_runs}, "
        f"Succeeded: {success_count}, Failed: {failure_count}"
    )

    if summary_rows:
        valid_returns = [r for r in summary_rows if r.get("total_return") is not None]
        if valid_returns:
            best_run = max(valid_returns, key=lambda r: r["total_return"])
            worst_run = min(valid_returns, key=lambda r: r["total_return"])
            print("\nBest run overall:")
            print(
                f"{best_run['strategy_name']} {best_run['ticker']} "
                f"({best_run['total_return']:.4f})"
            )
            print("Worst run overall:")
            print(
                f"{worst_run['strategy_name']} {worst_run['ticker']} "
                f"({worst_run['total_return']:.4f})"
            )

        returns_by_strategy: dict[str, list[float]] = {}
        sharpe_by_strategy: dict[str, list[float]] = {}
        drawdown_by_strategy: dict[str, list[float]] = {}
        for row in summary_rows:
            sname = row.get("strategy_name")
            if not sname:
                continue
            total_return = row.get("total_return")
            if total_return is not None:
                returns_by_strategy.setdefault(sname, []).append(total_return)
            sharpe_ratio = row.get("sharpe_ratio")
            if sharpe_ratio is not None:
                sharpe_by_strategy.setdefault(sname, []).append(sharpe_ratio)
            max_drawdown = row.get("max_drawdown")
            if max_drawdown is not None:
                drawdown_by_strategy.setdefault(sname, []).append(max_drawdown)

        if returns_by_strategy:
            print("\nAverage total return by strategy:")
            for sname, values in returns_by_strategy.items():
                avg = sum(values) / len(values)
                print(f"{sname}: {avg:.4f}")

        if sharpe_by_strategy:
            print("\nAverage Sharpe ratio by strategy:")
            for sname, values in sharpe_by_strategy.items():
                avg = sum(values) / len(values)
                print(f"{sname}: {avg:.4f}")

        if drawdown_by_strategy:
            print("\nAverage max drawdown by strategy:")
            for sname, values in drawdown_by_strategy.items():
                avg = sum(values) / len(values)
                print(f"{sname}: {avg:.4f}%")


if __name__ == "__main__":
    main()
