import datetime as dt
from typing import Any, Dict, List, Optional

import backtrader as bt


class PortfolioValueAnalyzer(bt.Analyzer):
    def __init__(self):
        self.rows: List[Dict[str, Any]] = []
        self._prev_value: Optional[float] = None

    def next(self):
        value = float(self.strategy.broker.getvalue())
        cash = float(self.strategy.broker.getcash())
        position_value = value - cash

        bar_dt = self.strategy.data.datetime.date(0)
        date_str = bar_dt.isoformat() if bar_dt else None

        daily_return = None
        if self._prev_value is not None and self._prev_value != 0:
            daily_return = (value / self._prev_value) - 1.0

        self.rows.append(
            {
                "date": date_str,
                "portfolio_value": value,
                "cash": cash,
                "position_value": position_value,
                "daily_return": daily_return,
            }
        )

        self._prev_value = value

    def get_analysis(self):
        return self.rows


def run_single_asset_backtest(
    dataframe,
    strategy_class,
    cash: float = 10000.0,
    commission: float = 0.001,
    ticker: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    plot: bool = True,
    strategy_kwargs: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    data = bt.feeds.PandasData(dataname=dataframe)

    cerebro = bt.Cerebro()
    strategy_kwargs = strategy_kwargs or {}
    cerebro.addstrategy(strategy_class, **strategy_kwargs)
    cerebro.adddata(data)
    cerebro.broker.setcash(cash)
    cerebro.broker.setcommission(commission=commission)

    cerebro.addanalyzer(bt.analyzers.Returns, _name="returns")
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name="sharpe")
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="drawdown")
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")
    cerebro.addanalyzer(PortfolioValueAnalyzer, _name="portfolio")

    starting_value = float(cerebro.broker.getvalue())

    print(f"Starting Portfolio Value: {starting_value:.2f}")
    results = cerebro.run()
    final_value = float(cerebro.broker.getvalue())
    print(f"Final Portfolio Value: {final_value:.2f}")

    strat = results[0]

    returns = strat.analyzers.returns.get_analysis()
    sharpe = strat.analyzers.sharpe.get_analysis()
    drawdown = strat.analyzers.drawdown.get_analysis()
    trades = strat.analyzers.trades.get_analysis()
    timeseries = strat.analyzers.portfolio.get_analysis()

    total_return = returns.get("rtot", None)
    if total_return is None and starting_value:
        total_return = (final_value / starting_value) - 1.0

    sharpe_ratio = sharpe.get("sharperatio", None)
    max_drawdown = drawdown.get("max", {}).get("drawdown", None)

    total_trades = trades.get("total", {}).get("closed", 0)
    won_trades = trades.get("won", {}).get("total", 0)
    lost_trades = trades.get("lost", {}).get("total", 0)

    print("\n===== Backtest Metrics =====")
    print(f"Total Return: {total_return:.4f}" if total_return is not None else "Total Return: N/A")
    print(f"Sharpe Ratio: {sharpe_ratio:.4f}" if sharpe_ratio is not None else "Sharpe Ratio: N/A")
    print(f"Max Drawdown: {max_drawdown:.4f}%" if max_drawdown is not None else "Max Drawdown: N/A")
    print(f"Closed Trades: {total_trades}")
    print(f"Winning Trades: {won_trades}")
    print(f"Losing Trades: {lost_trades}")

    metrics = {
        "run_timestamp": dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z",
        "ticker": ticker,
        "start_date": start_date,
        "end_date": end_date,
        "starting_value": starting_value,
        "final_value": final_value,
        "total_return": total_return,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown,
        "closed_trades": total_trades,
        "winning_trades": won_trades,
        "losing_trades": lost_trades,
    }

    if plot:
        cerebro.plot()

    return {"metrics": metrics, "timeseries": timeseries}
