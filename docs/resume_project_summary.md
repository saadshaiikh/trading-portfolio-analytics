# Resume Project Summary

**Resume Bullets**
- Built a modular Python backtesting pipeline (Backtrader, pandas) to evaluate 3 strategies across 4 tickers, producing metrics, time-series logs, and summary artifacts.
- Implemented benchmark-relative analytics versus BuyAndHold and ranking tables by strategy and ticker for fast comparison.
- Automated reporting outputs (CSV/JSON + Matplotlib figures) and a parameter sweep to select `SmaCross(5,20)` as best average total return (**0.0034**).
- Quantified trade-offs: `BuyAndHold` delivered the best average Sharpe (**-1.7376**), while `SmaCross(5,20)` had the lowest average max drawdown (**0.4520%**).

**Project Pitch**
A research-grade, modular backtesting platform that compares strategy families across a ticker universe, produces benchmark-relative insights, and generates publishable artifacts (rankings, summaries, and figures). The system is built for repeatable experiments and fast, evidence-based decision-making.

**What I Built Technically**
- Strategy implementations for `BuyAndHold`, `SmaCross`, and `RsiMeanReversion` with parameterized runs.
- Backtest runner with analyzers, time-series capture, and structured result persistence.
- Benchmark-relative reporting, strategy/ticker rankings, and automated figure generation.

**What I Learned**
- Strategy performance varies materially by ticker; no single rule dominates across assets.
- Benchmark-relative views are critical for judging whether an active strategy adds value.
- Clean experiment design and reproducible artifacts accelerate iteration and insight discovery.
