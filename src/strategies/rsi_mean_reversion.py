import backtrader as bt


class RsiMeanReversion(bt.Strategy):
    params = (
        ("period", 14),
        ("oversold", 30),
        ("overbought", 70),
    )

    def __init__(self) -> None:
        self.rsi = bt.indicators.RSI_SMA(self.data.close, period=self.params.period)

    def next(self) -> None:
        if not self.position:
            if self.rsi < self.params.oversold:
                self.buy()
        elif self.rsi > self.params.overbought:
            self.sell()
