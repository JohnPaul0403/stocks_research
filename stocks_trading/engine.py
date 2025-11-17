from alpaca.trading.client import TradingClient
from alpaca.trading.requests import (
    MarketOrderRequest,
)
from alpaca.trading.enums import (
    OrderSide,
    OrderType,
    TimeInForce
)
from dotenv import load_dotenv
import os

import nest_asyncio
nest_asyncio.apply()

load_dotenv()
API_KEY = os.getenv("API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
PAPER = True # Change for live trading

# Non-changable variables
trade_api_url = None
trade_api_wss = None
data_api_url = None
stream_data_wss = None

class Engine:
    def __init__(self, symbols: list[str]):
        """Pairs Trading engine"""
        # Trading Client
        self.trade_client = TradingClient(
            api_key=API_KEY, 
            secret_key=SECRET_KEY, 
            paper=PAPER, 
            url_override=trade_api_url
        )
        self.symbols = symbols
        self.quantity_a = None
        self.quantity_b = None

    def make_order_long(self, quantity, beta):
        quantity_b = abs(quantity*beta)
        self.quantity_a = quantity
        self.quantity_b = quantity_b
        req_a = MarketOrderRequest(
            symbol = self.symbols[0],
            qty = self.quantity_a,
            side = OrderSide.BUY,
            type = OrderType.MARKET,
            time_in_force = TimeInForce.DAY,
        )

        req_b = MarketOrderRequest(
            symbol = self.symbols[1],
            qty = self.quantity_b,
            side = OrderSide.SELL,
            type = OrderType.MARKET,
            time_in_force = TimeInForce.DAY,
        )

        try:
            resp_a = self.trade_client.submit_order(req_a)
            resp_b = self.trade_client.submit_order(req_b)

            return {"status": "200", "resp_a": resp_a, "resp_b": resp_b}
        except Exception as e:
            return {"error": "500", "message": e}
        
    def flat(self):
        req_a = MarketOrderRequest(
            symbol = self.symbols[0],
            qty = self.quantity_a,
            side = OrderSide.SELL,
            type = OrderType.MARKET,
            time_in_force = TimeInForce.DAY,
        )

        req_b = MarketOrderRequest(
            symbol = self.symbols[1],
            qty = self.quantity_b,
            side = OrderSide.BUY,
            type = OrderType.MARKET,
            time_in_force = TimeInForce.DAY,
        )

        try:
            resp_a = self.trade_client.submit_order(req_a)
            resp_b = self.trade_client.submit_order(req_b)

            return {"status": "200", "resp_a": resp_a, "resp_b": resp_b}
        except Exception as e:
            return {"error": "500", "message": e}
