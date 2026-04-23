import yfinance as yf
import pandas as pd

def get_stock_data(ticker, period="1y"):
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        if df.empty:
            raise ValueError(f"No data found for ticker: {ticker}")
        return df
    except Exception as e:
        raise RuntimeError(f"Failed to fetch stock data: {e}")