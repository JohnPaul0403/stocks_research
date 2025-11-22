import asyncio
import numpy as np
from .config import SYMBOLS, ENTRY_THRESHOLD, EXIT_THRESHOLD, STOP_LOSS_THRESHOLD
from .strategy.kalman import SignalGenerator
from .execution import ExecutionHandler
from .stream import DataStream
from .utils.logger import setup_logger

logger = setup_logger("trading_engine")

class TradingEngine:
    def __init__(self):
        self.symbols = SYMBOLS
        self.lead_symbol = SYMBOLS[0]
        self.follower_symbol = SYMBOLS[1]
        
        self.signal_generator = SignalGenerator(
            entry_threshold=ENTRY_THRESHOLD,
            exit_threshold=EXIT_THRESHOLD
        )
        self.execution = ExecutionHandler()
        self.stream = DataStream(self.on_bar)
        
        self.prev_prices = {sym: None for sym in self.symbols}
        self.current_position = None  # 'LONG', 'SHORT', or None

    async def on_bar(self, bars):
        """
        Callback when new bars are received for both symbols.
        """
        try:
            # Extract close prices
            prices = {sym: bars[sym].close for sym in self.symbols}
            
            # Calculate returns
            returns = {}
            for sym in self.symbols:
                if self.prev_prices[sym] is None:
                    self.prev_prices[sym] = prices[sym]
                    return  # Need at least two data points
                
                # Log return: ln(Pt / Pt-1)
                returns[sym] = np.log(prices[sym] / self.prev_prices[sym])
                self.prev_prices[sym] = prices[sym]
            
            # Generate signal
            # Strategy expects: x (lead), y (follower)
            x_ret = returns[self.lead_symbol]
            y_ret = returns[self.follower_symbol]
            
            signal, metadata = self.signal_generator.on_bar(x_ret, y_ret)
            
            if signal:
                logger.info(f"Signal: {signal} | Z-Score: {metadata.get('z_score', 0):.4f} | Spread: {metadata.get('spread', 0):.6f}")
                await self.execute_signal(signal)
                
        except Exception as e:
            logger.error(f"Error in on_bar: {e}")

    async def execute_signal(self, signal):
        """
        Execute orders based on signal.
        LONG: Buy Follower, Sell Lead (Betting on spread narrowing if Spread = Y - beta*X is low)
              Wait, if Z < -2, Spread is too low. We expect Spread to increase.
              Spread = Y - beta*X. To increase spread, Y should go up, X should go down.
              So Buy Y (Follower), Sell X (Lead).
        SHORT: Sell Follower, Buy Lead (Betting on spread narrowing if Spread is high)
               Z > 2. Spread is too high. Expect decrease.
               Sell Y, Buy X.
        FLAT: Close positions.
        """
        if signal == self.current_position:
            return

        logger.info(f"Executing {signal} (Current: {self.current_position})")
        
        # Close existing positions first (simple mode)
        if self.current_position:
            self.execution.close_all_positions()
            
        if signal == "FLAT":
            self.current_position = None
            return

        # Calculate quantities (simplified for MVP: fixed dollar amount)
        # In production, use beta to hedge: Qty_Y = 1, Qty_X = beta * Price_Y / Price_X
        # For now, let's just trade equal dollar amounts for simplicity or fixed qty
        # Let's use a fixed notional amount, e.g., $10,000
        notional = 10000
        
        # We need current prices to calculate qty. 
        # We have them in prev_prices (which are actually current now)
        price_lead = self.prev_prices[self.lead_symbol]
        price_follower = self.prev_prices[self.follower_symbol]
        
        qty_lead = int(notional / price_lead)
        qty_follower = int(notional / price_follower)
        
        if signal == "LONG":
            # Buy Follower, Sell Lead
            self.execution.submit_order(self.follower_symbol, qty_follower, "buy")
            self.execution.submit_order(self.lead_symbol, qty_lead, "sell")
            self.current_position = "LONG"
            
        elif signal == "SHORT":
            # Sell Follower, Buy Lead
            self.execution.submit_order(self.follower_symbol, qty_follower, "sell")
            self.execution.submit_order(self.lead_symbol, qty_lead, "buy")
            self.current_position = "SHORT"

    def run(self):
        """
        Start the trading engine.
        """
        logger.info("Starting Trading Engine...")
        self.stream.start()
