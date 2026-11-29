"""Indicator functions for Thai stocks.
แนวทางคำนวณมาตรฐานใช้กับข้อมูลราคารายวัน (Close/Volume)
"""
import numpy as np
import pandas as pd


def sma(series: pd.Series, period: int) -> pd.Series:
    return series.rolling(window=period, min_periods=period).mean()


def ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, adjust=False, min_periods=period).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    macd_line = ema(close, fast) - ema(close, slow)
    signal_line = ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def volume_ratio(volume: pd.Series, period: int = 20) -> float:
    """ปริมาณวันล่าสุด เทียบกับค่าเฉลี่ยย้อนหลัง period วัน"""
    if len(volume) < period:
        return float("nan")
    avg = volume.tail(period).mean()
    if avg <= 0:
        return float("nan")
    return float(volume.iloc[-1] / avg)


def latest_indicators(df: pd.DataFrame) -> dict:
    """รับ DataFrame history (มี Open High Low Close Volume) แล้วคืนค่าอินดิเคเตอร์ล่าสุด"""
    close = df["Close"].astype(float)
    vol = df["Volume"].astype(float)
    macd_line, signal_line, hist = macd(close)
    out = {
        "last_close": float(close.iloc[-1]),
        "prev_close": float(close.iloc[-2]) if len(close) >= 2 else float("nan"),
        "sma20": float(sma(close, 20).iloc[-1]),
        "sma50": float(sma(close, 50).iloc[-1]),
        "sma200": float(sma(close, 200).iloc[-1]) if len(close) >= 200 else float("nan"),
        "rsi14": float(rsi(close, 14).iloc[-1]),
        "macd": float(macd_line.iloc[-1]),
        "macd_signal": float(signal_line.iloc[-1]),
        "macd_hist": float(hist.iloc[-1]),
        "macd_hist_prev": float(hist.iloc[-2]) if len(hist) >= 2 else float("nan"),
        "vol_ratio": volume_ratio(vol, 20),
        "ma20": sma(close, 20),
        "ma50": sma(close, 50),
        "ma200": sma(close, 200),
        "rsi_series": rsi(close, 14),
        "macd_hist_series": hist,
    }
    out["chg_pct"] = (
        (out["last_close"] / out["prev_close"] - 1) * 100
        if out["prev_close"] and not np.isnan(out["prev_close"])
        else float("nan")
    )
    return out
