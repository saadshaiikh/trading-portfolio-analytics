# Case Study: Strategy Benchmarking Across a Ticker Universe

**Objective**
Build a repeatable research workflow to compare multiple trading strategies across a small ticker universe, quantify performance, and produce benchmark-relative insights that are easy to interpret and share.

**Methodology**
- Download daily OHLCV data for `AAPL`, `MSFT`, `NVDA`, `SPY`.
- Run independent single-asset backtests in Backtrader with consistent starting cash and commission assumptions.
- Compare three strategies: `BuyAndHold`, `SmaCross(5,20)`, `RsiMeanReversion(14,30,70)`.
- Generate CSV/JSON metrics, time-series logs, benchmark-relative summaries, and figures.

**Tools Used**
- Python, Backtrader, yfinance, pandas, matplotlib

**Results**
- Best average total return: `SmaCross(5,20)` at **0.0034**.
- Best average Sharpe ratio: `BuyAndHold` at **-1.7376**.
- Lowest average max drawdown: `SmaCross(5,20)` at **0.4520%**.
- Per-ticker winner: `AAPL` — `SmaCross` (**0.0037**)
- Per-ticker winner: `MSFT` — `RsiMeanReversion` (**0.0078**)
- Per-ticker winner: `NVDA` — `BuyAndHold` (**0.0019**)
- Per-ticker winner: `SPY` — `SmaCross` (**0.0065**)

**Insights**
- A single trend-following configuration (`SmaCross(5,20)`) outperformed on average, but did not dominate every ticker.
- A mean-reversion strategy won on `MSFT`, highlighting the value of strategy diversity.
- Benchmark-relative summaries make it clear when a strategy adds value versus a passive baseline.

**Limitations**
- No slippage or transaction-cost sensitivity.
- No shared capital across tickers (not a portfolio-level allocation).
- Short evaluation period and simple strategy universe.

**Next Steps**
- Add a Streamlit dashboard for interactive exploration and decision support.
- Introduce transaction-cost and slippage stress tests.
- Expand to walk-forward validation and parameter stability analysis.
