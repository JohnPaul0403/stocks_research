import backtrader as bt
import pandas as pd
from ..trainer import KalmanSpreadStrategy, FuturesCommission

def run_backtest(
    df_mnq: pd.DataFrame,
    df_mes: pd.DataFrame,
    cash=100000.0,
    commission_per_contract=2.0,
    slip_perc=0.0,
    strategy_params=None
):
    # Ensure DateTimeIndex
    for df in (df_mnq, df_mes):
        if not isinstance(df.index, pd.DatetimeIndex):
            if 'datetime' in df.columns:
                df.index = pd.to_datetime(df['datetime'])
            else:
                raise ValueError("Provide datetime index or a 'datetime' column.")
        # Sort & align to RTH outside if needed. Here we assume already filtered/aligned 1-min RTH data.
        df.sort_index(inplace=True)

    # Align MNQ & MES to intersection of timestamps
    idx = df_mnq.index.intersection(df_mes.index)
    df_mnq = df_mnq.loc[idx]
    df_mes = df_mes.loc[idx]

    data_mnq = bt.feeds.PandasData(dataname=df_mnq)
    data_mes = bt.feeds.PandasData(dataname=df_mes)

    cerebro = bt.Cerebro()
    cerebro.broker.setcash(cash)

    # Commission/slippage
    comminfo = FuturesCommission(commission=commission_per_contract)
    cerebro.broker.addcommissioninfo(comminfo)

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
    # cerebro.plot(style='candlestick')
    return strat