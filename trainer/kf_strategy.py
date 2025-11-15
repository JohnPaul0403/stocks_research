import backtrader as bt
from utils import RollingZ
from datetime import time
import numpy as np

class KalmanSpreadStrategy(bt.Strategy):
    params = dict(
        window=1000,
        entry_z=2.5,
        exit_z=0.5,
        kf_model=None,
        spread=None,

        rth_start=time(9, 30),
        rth_end=time(16, 0),
        skip_open_min=15,    # skip first 15 min
        skip_close_min=15,
        use_rth=True,

        max_hold=120,      # time stop in bars (e.g., 2 hours @ 1-min)
        target_leverage=1.0,  # notional target (weights scaled to sum abs <= 1)
        maker_only=False,
    )

    def __init__(self):
        self.rollz = RollingZ(self.p.window)
        self.spread = self.p.spread
        self.mnq = self.datas[1]
        self.mes = self.datas[0]
        self.kf_model = self.p.kf_model

        # Adding the spread of past bars
        for spread in self.spread:
            self.rollz.push(spread)

        self.z = 0.0
        self.alpha = 0.0
        self.beta = 0.0
        self.posdir = 0 # +1 long spread, -1 short spread, 0 flat
        self.bars_in_trade = 0
    
    def current_mid(self, data):
        # If you have bid/ask, use mid; otherwise close is our proxy
        return float(data.close[0])
    
    def target_weights(self, posdir, beta):
        """
        posdir: +1 long spread => +MNQ, -beta*MES
                -1 short spread => -MNQ, +beta*MES
        Scale weights to respect target_leverage (sum abs <= target)
        """
        w_mnq = float(posdir)
        w_mes = float(-posdir * beta)

        # normalize to target leverage (|w_mnq| + |w_mes| == target_leverage)
        scale = self.p.target_leverage / (abs(w_mnq) + abs(w_mes) + 1e-12)
        return w_mnq * scale, w_mes * scale
    
    def close_all(self):
        self.order_target_percent(data=self.mnq, target=0.0)
        self.order_target_percent(data=self.mes, target=0.0)
        self.posdir = 0
        self.bars_in_trade = 0

    def next(self):
        price_mes = self.current_mid(self.mes)
        price_mnq = self.current_mid(self.mnq)

        if np.isnan(price_mes) or np.isnan(price_mnq):
            return

        # Get the model parameters for the next candle
        data = self.kf_model.predict(
            x_new={ 'MES': np.array([price_mes]) },
            column='MES'
        )
        self.alpha = data['alpha']
        self.beta = data['beta']

        # Spread and z-score
        spread = price_mnq - (self.alpha + self.beta * price_mes)
        self.spread = spread
        self.rollz.push(spread)
        self.z = self.rollz.z(spread) if self.rollz.ready() else 0.0

        # Trading logic
        if self.posdir != 0:
            # In a trade -> manage exits / time stop
            self.bars_in_trade += 1
            exit_band = (abs(self.z) <= self.p.exit_z)
            time_stop = (self.bars_in_trade >= self.p.max_hold)

            # Exit logic for the trade
            if exit_band or time_stop:
                self.close_all()
                self.log(f'EXIT SPREAD price_mes={price_mes} price={price_mnq} z={self.z:.2f} hold={self.bars_in_trade}')
                self.log(f'Portfolio Value: {self.broker.getvalue():.2f} | Cash: {self.broker.getcash():.2f}')
                return

            # Maintain hedge ratio sizing while in trade
            w_mnq, w_mes = self.target_weights(posdir=self.posdir, beta=self.beta)
            w_mnq = np.nan_to_num(w_mnq)
            w_mes = np.nan_to_num(w_mes)
            self.order_target_percent(self.mnq, target=w_mnq)
            self.order_target_percent(self.mes, target=w_mes)

            return

        # Not in trade
        if not self.rollz.ready():
            return
            
        if self.z >= self.p.entry_z:
            # Short spread: -MNQ + beta*MES
            w_mnq, w_mes = self.target_weights(posdir=-1, beta=self.beta)
            w_mnq = np.nan_to_num(w_mnq)
            w_mes = np.nan_to_num(w_mes)
            self.order_target_percent(self.mnq, target=w_mnq)
            self.order_target_percent(self.mes, target=w_mes)
            self.posdir = -1
            self.bars_in_trade = 0
            self.log(f'ENTER SHORT SPREAD price_mes={price_mes} price={price_mnq} z={self.z:.2f} beta={self.beta:.3f}')
            self.log(f'Portfolio Value: {self.broker.getvalue():.2f} | Cash: {self.broker.getcash():.2f}')
        elif self.z <= -self.p.entry_z:
            # Long spread: +MNQ - beta*MES
            w_mnq, w_mes = self.target_weights(posdir=+1, beta=self.beta)
            w_mnq = np.nan_to_num(w_mnq)
            w_mes = np.nan_to_num(w_mes)
            self.order_target_percent(self.mnq, target=w_mnq)
            self.order_target_percent(self.mes, target=w_mes)
            self.posdir = +1
            self.bars_in_trade = 0
            self.log(f'ENTER LONG SPREAD price_mes={price_mes} price={price_mnq} z={self.z:.2f} beta={self.beta:.3f}')
            self.log(f'Portfolio Value: {self.broker.getvalue():.2f} | Cash: {self.broker.getcash():.2f}')

    def log(self, txt, dt=None):
        """Logging function for this strategy"""
        dt = dt or self.datas[0].datetime.datetime(0)
        print(f'{dt.isoformat()} {txt}')

    def stop(self):
        v = self.broker.getvalue()
        c = self.broker.getcash()
        self.log(f'Final Value {v:.2f} | Cash {c:.2f}')
