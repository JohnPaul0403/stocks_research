import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="stocks_trading/.env")

API_KEY = os.getenv("API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
BASE_URL = "https://paper-api.alpaca.markets"  # Default to paper trading

# Trading Parameters
SYMBOLS = ["SPY", "QQQ"]  # [Lead, Follower] or [Independent, Dependent]
TIMEFRAME = "1Min"
LOOKBACK_WINDOW = 1000  # For Z-score calculation
ENTRY_THRESHOLD = 2.0
EXIT_THRESHOLD = 0.0
STOP_LOSS_THRESHOLD = 4.0

# Kalman Filter Parameters
TRANSITION_COVARIANCE = 1e-5
OBSERVATION_COVARIANCE = 2.0
INITIAL_STATE_COVARIANCE = 1e3
