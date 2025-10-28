import backtrader as bt

class FuturesCommission(bt.CommInfoBase):
    params = dict(
        commission=2.00,     # per-contract, per-side ($)
        mult=1.0,            # price multiplier (keep 1.0 for percent PnL calc)
        margin=None,
        percabs=False,
    )

    def getcommission(self, size, price, pseudoexec):
        # per-side commission; Backtrader calls on each execution
        return abs(size) * self.p.commission
    
class StocksCommission(bt.CommInfoBase):
    params = dict(
        commission=0.01,     # per-contract, per-side ($)
        mult=1.0,            # price multiplier (keep 1.0 for percent PnL calc)
        margin=None,
        percabs=False,
    )

    def getcommission(self, size, price, pseudoexec):
        # per-side commission; Backtrader calls on each execution
        return abs(size) * self.p.commission