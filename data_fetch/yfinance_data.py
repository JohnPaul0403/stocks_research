import yfinance as yf

class YFinanceDataFetcher:
    def __init__(self, ticker):
        self.ticker = ticker
        self.stock = yf.Ticker(ticker)

    def get_historical_data(self, period="1y", interval="1d"):
        """
        Fetch historical market data for the given ticker.

        :param period: The period over which to fetch data (e.g., "1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max").
        :param interval: The data interval (e.g., "1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h", "1d", "5d", "1wk", "1mo", "3mo").
        :return: A DataFrame containing the historical market data.
        """
        return self.stock.history(period=period, interval=interval)

    def get_info(self):
        """
        Fetch general information about the stock.

        :return: A dictionary containing stock information.
        """
        return self.stock.info

    def get_dividends(self):
        """
        Fetch dividend history for the stock.

        :return: A Series containing dividend history.
        """
        return self.stock.dividends

    def get_splits(self):
        """
        Fetch stock split history.

        :return: A Series containing stock split history.
        """
        return self.stock.splits