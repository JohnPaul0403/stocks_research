"""This module contains trainer related code.

As an example we can have both DL and clasical models trainers here. As well as backetesting trainers.
"""
from .commisions import StocksCommission, FuturesCommission
from .kf_strategy import KalmanSpreadStrategy

__all__ = ["StocksCommission", "FuturesCommission", "KalmanSpreadStrategy"]