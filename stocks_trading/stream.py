import asyncio
from alpaca.data.live import StockDataStream
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from .config import API_KEY, SECRET_KEY, SYMBOLS

class DataStream:
    def __init__(self, on_bar_callback):
        self.stream = StockDataStream(API_KEY, SECRET_KEY)
        self.on_bar_callback = on_bar_callback
        self.symbols = SYMBOLS
        
        # Buffer to store latest bars for synchronization
        # We need both symbols to be updated before processing
        self.latest_bars = {}

    async def handle_bar(self, bar):
        """
        Callback for WebSocket bar data.
        """
        symbol = bar.symbol
        self.latest_bars[symbol] = bar
        
        # Check if we have data for both symbols
        if all(s in self.latest_bars for s in self.symbols):
            # Ensure timestamps match (or are close enough)
            # For simplicity in this MVP, we process as soon as we have the latest for both
            # In production, we might want strictly aligned timestamps
            
            # Extract close prices (or returns if needed)
            # Strategy expects returns? Notebook calculated returns.
            # Let's assume we pass raw bars and let strategy/engine handle return calculation
            # to keep stream simple.
            
            await self.on_bar_callback(self.latest_bars)
            
            # Optional: Clear buffer or keep latest? 
            # Keeping latest allows processing if one asset updates faster than other (e.g. liquid vs illiquid)
            # But for SPY/QQQ they should be very liquid.

    def start(self):
        """
        Start the WebSocket stream.
        """
        # Subscribe to bars
        self.stream.subscribe_bars(self.handle_bar, *self.symbols)
        
        # Run the stream
        self.stream.run()
