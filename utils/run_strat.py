import backtrader as bt
import pandas as pd
from trainer import KalmanSpreadStrategy

class MinimalOHLCData(bt.feeds.PandasData):
    lines = ('open', 'high', 'low', 'close')
    params = (
        ('datetime', -1),
        ('open', 'close'),
        ('high', 'close'),
        ('low', 'close'),
        ('close', 'close'),
        ('volume', None),
        ('openinterest', None),
    )

def run_backtest(
    df_mnq: pd.Series,
    df_mes: pd.Series,
    cash=100000.0,
    commission_per_contract=2.0,
    slip_perc=0.0,
    strategy_params=None
):

    # Align MNQ & MES to intersection of timestamps
    data_mnq = MinimalOHLCData(dataname=df_mnq)
    data_mes = MinimalOHLCData(dataname=df_mes)

    cerebro = bt.Cerebro()
    cerebro.broker.setcash(cash)

    if slip_perc > 0:
        cerebro.broker.set_slippage_perc(slip_perc)  # simple percent slippage

    cerebro.adddata(data_mnq, name='MNQ')
    cerebro.adddata(data_mes, name='MES')

    params = strategy_params or {}
    cerebro.addstrategy(KalmanSpreadStrategy, **params)

    result = cerebro.run()
    strat = result[0]
    print(f'Final Portfolio Value: {cerebro.broker.getvalue():.2f}')
    # Plot if you want:
    cerebro.plot(style='candlestick')
    return strat