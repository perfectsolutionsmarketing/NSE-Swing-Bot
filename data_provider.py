import pandas as pd
import yfinance as yf

def fetch_daily(symbol: str, period: str = "2y") -> pd.DataFrame:
    """Fetch daily EOD candles for research/paper testing only."""
    ticker = symbol if symbol.endswith(".NS") else f"{symbol}.NS"
    df = yf.download(ticker, period=period, interval="1d", auto_adjust=False,
                     progress=False, threads=False)
    if df is None or df.empty:
        return pd.DataFrame()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    needed = ["Open", "High", "Low", "Close", "Volume"]
    if not set(needed).issubset(df.columns):
        return pd.DataFrame()
    df = df[needed].dropna().copy()
    df.index = pd.to_datetime(df.index)
    return df.sort_index()
