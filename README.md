# Trading & Portfolio Analytics Research Platform

A modular Python backtesting and analytics platform for comparing trading strategies across a ticker universe with batch experiments, parameter sweeps, benchmark-relative analysis, and automated reporting artifacts.

**Overview**
This project runs repeatable backtests across multiple assets, summarizes performance, and produces benchmark-relative rankings and figures. The current pipeline covers single-asset strategy evaluation (independent capital per run), strategy comparisons, parameter sweeps, and post-processing reports.

**Problem Statement**
Manual backtesting is slow, inconsistent, and hard to compare across assets. The goal is a repeatable pipeline that produces comparable metrics, benchmark-relative insights, and clean artifacts for decision-making.

**Motivation**
Create a clean, auditable workflow to compare strategies across assets and extract evidence-based insights.

**Architecture**
- `src/data/` downloads price data from Yahoo Finance.
- `src/strategies/` contains strategy implementations.
- `src/backtests/` runs Backtrader experiments and extracts analyzers.
- `src/reporting/` saves metrics, builds benchmark-relative summaries, and generates figures.
- `reports/` stores metrics, time series, summary CSVs, and figures.

**Strategies Implemented**
- `BuyAndHold`
- `SmaCross` (best config from sweep: `fast=5`, `slow=20`)
- `RsiMeanReversion` (`period=14`, `oversold=30`, `overbought=70`)

**Ticker Universe**
- `AAPL`, `MSFT`, `NVDA`, `SPY`

**Experiment Design**
- Date range: `2022-01-01` to `2024-01-01`
- Starting cash: `10000`
- Commission: `0.001`
- Each run is independent (no shared capital across tickers or strategies)

**Experiment Workflow**
- Download data for the ticker universe.
- Run backtests for the selected strategy set and parameters.
- Save metrics/time series per run.
- Build benchmark-relative summaries and rankings.
- Generate figures for visual review.

**Tech Stack**
- Python
- Backtrader
- Pandas
- Matplotlib
- Streamlit
- yfinance

**Results Summary (from `reports/summary/strategy_rankings_2022-01-01_2024-01-01.csv`)**
- Best average total return: `SmaCross(5,20)` at **0.0034**
- Best average Sharpe ratio: `BuyAndHold` at **-1.7376**
- Best average max drawdown (lowest): `SmaCross(5,20)` at **0.4520%**

**Per-Ticker Winners (from `reports/summary/ticker_rankings_2022-01-01_2024-01-01.csv`)**
- `AAPL`: `SmaCross` (**0.0037**)
- `MSFT`: `RsiMeanReversion` (**0.0078**)
- `NVDA`: `BuyAndHold` (**0.0019**)
- `SPY`: `SmaCross` (**0.0065**)

**Figures**
- `reports/figures/avg_total_return_by_strategy.png`
- `reports/figures/avg_sharpe_by_strategy.png`
- `reports/figures/avg_drawdown_by_strategy.png`
- `reports/figures/per_ticker_winners.png`
- `reports/figures/excess_return_vs_buyhold.png`

**Dashboard Screenshots**
Executive Summary + Strategy Comparison:
![Executive Summary](docs/images/dashboard_executive_summary.png)

Ticker Winners + Benchmark-Relative Comparison:
![Ticker Winners](docs/images/dashboard_ticker_winners.png)

Run Explorer + Equity Curve:
![Run Explorer](docs/images/dashboard_run_explorer.png)

**Sample Artifacts**
- Summary CSV: [reports/summary/strategy_rankings_2022-01-01_2024-01-01.csv](reports/summary/strategy_rankings_2022-01-01_2024-01-01.csv)
- Figure: [reports/figures/avg_total_return_by_strategy.png](reports/figures/avg_total_return_by_strategy.png)
- Dashboard screenshot: [docs/images/dashboard_executive_summary.png](docs/images/dashboard_executive_summary.png)

**Sample Outputs**
Example summary rows (from `reports/summary/strategy_benchmark_comparison_2022-01-01_2024-01-01.csv`):

```csv
run_timestamp,ticker,start_date,end_date,starting_value,final_value,total_return,sharpe_ratio,max_drawdown,closed_trades,winning_trades,losing_trades,strategy_name,strategy_params
2026-03-12T04:40:33Z,AAPL,2022-01-01,2024-01-01,10000.0,10009.717363891601,0.0009712645589934296,-1.6401078162379583,0.5779263824462941,0,0,0,BuyAndHold,
2026-03-12T04:40:35Z,AAPL,2022-01-01,2024-01-01,10000.0,10036.562766113282,0.0036496086802566287,-3.171209374156877,0.2855006755090177,11,5,6,SmaCross,"fast=5,slow=20"
```

**Repo Structure**
```
trading-portfolio-analytics/
├── src/
├── reports/
│   ├── metrics/
│   ├── timeseries/
│   ├── summary/
│   └── figures/
├── docs/
├── tests/
└── notebooks/
```

**How To Run**
1. Install dependencies:
```bash
python3 -m pip install -r requirements.txt
```

2. Run the strategy benchmark experiment:
```bash
python3 src/main.py
```

3. Build benchmark-relative summaries:
```bash
python3 src/reporting/benchmark_analysis.py
```

4. Generate figures:
```bash
python3 src/reporting/generate_figures.py
```

**Demo**
```bash
python3 -m pip install -r requirements.txt
streamlit run app/dashboard.py
```
The Streamlit app is read-only and loads persisted artifacts from `reports/`.

**Limitations**
- No slippage modeling or transaction cost sensitivity analysis.
- No portfolio-level capital allocation across assets.
- Short evaluation window and single data source.
- Strategies are intentionally simple baselines.

**Future Work**
1. Walk-forward validation and out-of-sample testing.
2. Transaction-cost and slippage sensitivity analysis for more realistic research.
3. Portfolio-level allocation and risk budgeting across assets.
