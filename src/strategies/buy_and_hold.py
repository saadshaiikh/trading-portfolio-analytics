import backtrader as bt


class BuyAndHold(bt.Strategy):
    def next(self) -> None:
        if not self.position:
            self.buy()
