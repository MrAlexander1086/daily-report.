"""ดึงข้อมูลราคาจริงของหุ้นไทยจาก Yahoo Finance (รหัส <SYMBOL>.BK)
แหล่งฟรี ดีเลย์ประมาณ 15 นาที เหมาะกับงานรายวันหลังปิดตลาด
แหล่งทางการสำรอง: SET Marketplace API (ต้องขอ API key) ดูรายละเอียดใน PLAN.md
"""
import math
import numpy as np
import yfinance as yf


def to_bk(symbol: str) -> str:
    symbol = symbol.strip().upper()
    return symbol if symbol.endswith(".BK") else f"{symbol}.BK"


def _num(x):
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return v


def _pct(x):
    """แปลงค่าที่อาจเป็นทั้งเศษส่วน (0.03) และเปอร์เซ็นต์ (3.19) ให้เป็นเศษส่วน"""
    v = _num(x)
    if v is None:
        return None
    return v / 100.0 if v > 1.0 else v


def fetch_history(symbol: str, period: str = "1y", interval: str = "1d"):
    """คืน DataFrame (Open High Low Close Volume) หรือ None ถ้าดึงไม่สำเร็จ"""
    ticker = yf.Ticker(to_bk(symbol))
    df = ticker.history(period=period, interval=interval, auto_adjust=True)
    if df is None or df.empty:
        return None
    df = df.dropna(subset=["Close"])
    return df if not df.empty else None


def fetch_fundamentals(symbol: str) -> dict:
    """ข้อมูลพื้นฐานที่มีใน yfinance; ช่องไหนหาไม่เจอจะเป็น None (ไม่หักคะแนน)"""
    t = yf.Ticker(to_bk(symbol))
    info = {}
    try:
        info = t.info or {}
    except Exception:
        info = {}
    return {
        "trailing_pe": _num(info.get("trailingPE")),
        "forward_pe": _num(info.get("forwardPE")),
        "pb": _num(info.get("priceToBook")),
        "roe": _pct(info.get("returnOnEquity")),
        "div_yield": _pct(info.get("dividendYield")),
        "de_ratio": _num(info.get("debtToEquity")),
        "market_cap": _num(info.get("marketCap")),
        "beta": _num(info.get("beta")),
        "high52": _num(info.get("fiftyTwoWeekHigh")),
        "low52": _num(info.get("fiftyTwoWeekLow")),
        "name": info.get("shortName") or info.get("longName"),
        "currency": info.get("currency", "THB"),
    }


def fetch_set_index() -> dict:
    """ดัชนี SET (^SET.BK) สรุปภาพตลาด"""
    try:
        df = yf.Ticker("^SET.BK").history(period="5d")
        if df is None or df.empty:
            return {}
        close = df["Close"].astype(float)
        last, prev = float(close.iloc[-1]), float(close.iloc[-2])
        return {
            "last": last,
            "chg_pct": (last / prev - 1) * 100 if prev else None,
            "date": str(df.index[-1].date()),
        }
    except Exception:
        return {}
