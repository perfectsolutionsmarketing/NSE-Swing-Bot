import pandas as pd
from config import RSI_MIN, RSI_MAX, VOLUME_MULTIPLE, ATR_STOP_MULTIPLE, RISK_REWARD

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    close = out["Close"].astype(float)
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = gain / loss.replace(0, pd.NA)
    out["RSI"] = 100 - (100 / (1 + rs))
    out["EMA9"] = close.ewm(span=9, adjust=False).mean()
    out["EMA21"] = close.ewm(span=21, adjust=False).mean()
    out["EMA50"] = close.ewm(span=50, adjust=False).mean()
    prev_close = close.shift(1)
    tr = pd.concat([
        out["High"] - out["Low"],
        (out["High"] - prev_close).abs(),
        (out["Low"] - prev_close).abs()
    ], axis=1).max(axis=1)
    out["ATR"] = tr.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    out["VolumeAvg20"] = out["Volume"].rolling(20).mean()
    out["VolumeRatio"] = out["Volume"] / out["VolumeAvg20"]
    out["Prior20High"] = out["High"].shift(1).rolling(20).max()
    return out

def make_signal(df: pd.DataFrame) -> dict:
    """Long-only daily swing setup. Signal is based on the latest completed candle."""
    if len(df) < 60:
        return {"side": "WAIT", "reason": "Not enough history"}
    x = df.iloc[-1]
    required = ["RSI", "EMA9", "EMA21", "EMA50", "ATR", "VolumeRatio", "Prior20High"]
    if any(pd.isna(x[k]) for k in required):
        return {"side": "WAIT", "reason": "Indicator warm-up"}
    checks = [
        x["EMA9"] > x["EMA21"] > x["EMA50"],
        RSI_MIN <= x["RSI"] <= RSI_MAX,
        x["VolumeRatio"] >= VOLUME_MULTIPLE,
        x["Close"] > x["Prior20High"],
    ]
    if all(checks):
        entry_ref = float(x["Close"])
        stop = entry_ref - ATR_STOP_MULTIPLE * float(x["ATR"])
        risk = entry_ref - stop
        target = entry_ref + RISK_REWARD * risk
        return {"side": "BUY", "reason": "EMA trend + RSI + volume + 20D breakout",
                "stop": stop, "target": target}
    return {"side": "WAIT", "reason": "Conditions not fully aligned"}
