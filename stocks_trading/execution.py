from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest
from alpaca.trading.enums import OrderSide, OrderType, TimeInForce, OrderStatus
from .config import API_KEY, SECRET_KEY, BASE_URL

class ExecutionHandler:
    def __init__(self):
        self.client = TradingClient(API_KEY, SECRET_KEY, paper=True, url_override=BASE_URL)

    def submit_order(self, symbol: str, qty: float, side: str):
        """
        Submit a market order.
        side: 'buy' or 'sell'
        """
        order_side = OrderSide.BUY if side.lower() == 'buy' else OrderSide.SELL
        
        req = MarketOrderRequest(
            symbol=symbol,
            qty=qty,
            side=order_side,
            type=OrderType.MARKET,
            time_in_force=TimeInForce.DAY
        )
        
        try:
            order = self.client.submit_order(req)
            return order
        except Exception as e:
            print(f"Error submitting order for {symbol}: {e}")
            return None

    def get_positions(self):
        """
        Get all open positions.
        """
        try:
            return self.client.get_all_positions()
        except Exception as e:
            print(f"Error getting positions: {e}")
            return []

    def close_all_positions(self):
        """
        Close all open positions.
        """
        try:
            self.client.close_all_positions(cancel_orders=True)
        except Exception as e:
            print(f"Error closing all positions: {e}")

    def get_account(self):
        return self.client.get_account()
