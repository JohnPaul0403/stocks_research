from datetime import datetime
from zoneinfo import ZoneInfo
from alpaca.data.historical.stock import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

class AlpacaDataFetcher:
    def __init__(self, api_key: str, api_secret: str, base_url: str = None):
        self.client = StockHistoricalDataClient(api_key, api_secret, url_override=base_url)

    def fetch_historical_data(self, symbol: str, start_date: str, end_date: str='now', timeframe: str='1D') -> dict:
        """Fetch historical stock data for a given symbol and date range.
        Args:
            symbol (str): Stock symbol to fetch data for.
            start_date (str): Start date in ISO format (YYYY-MM-DD).
            end_date (str): End date in ISO format (YYYY-MM-DD) or 'now' for current date.
            timeframe (str): Timeframe for the data (e.g., '1Min', '5Min', '1H', '1D').
        Returns:
            dict: Historical stock data.
        """
        start_dt = datetime.fromisoformat(start_date).replace(tzinfo=ZoneInfo("UTC"))
        if end_date == 'now':
            end_dt = datetime.now(tz=ZoneInfo("UTC"))
        else:
            end_dt = datetime.fromisoformat(end_date).replace(tzinfo=ZoneInfo("UTC"))
        time_frame = self.part_timeframe(timeframe)

        request_params = StockBarsRequest(
            symbol_or_symbols=symbol,
            timeframe=time_frame,
            start=start_dt,
            end=end_dt
        )

        bars = self.client.get_stock_bars(request_params)
        df = bars.df.reset_index().drop('symbol', axis=1).set_index('timestamp')['close']
        return df
    
    def part_timeframe(self, tf: str='1D') -> TimeFrame:
        mapping = {
            "1Min": TimeFrame(unit=TimeFrameUnit.Minute, amount=1),
            "5Min": TimeFrame(unit=TimeFrameUnit.Minute, amount=5),
            "15Min": TimeFrame(unit=TimeFrameUnit.Minute, amount=15),
            "30Min": TimeFrame(unit=TimeFrameUnit.Minute, amount=30),
            "1H": TimeFrame(unit=TimeFrameUnit.Hour, amount=1),
            "1D": TimeFrame(unit=TimeFrameUnit.Day, amount=1),
            "1W": TimeFrame(unit=TimeFrameUnit.Week, amount=1),
            "1M": TimeFrame(unit=TimeFrameUnit.Month, amount=1),
        }
        return mapping.get(tf, TimeFrame(unit=TimeFrameUnit.Day, amount=1))