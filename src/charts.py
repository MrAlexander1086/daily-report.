"""สร้างกราฟแนวโน้มรายตัว: ราคา + SMA20/50/200, ปริมาณซื้อขาย, RSI
ใช้ label ภาษาอังกฤษในกราฟ (ฟอนต์ระบบไม่มีไทย) ส่วนเนื้อหาไทยอยู่ในตาราง/HTML
"""
import base64
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def render_chart(symbol: str, df: pd.DataFrame, ind: dict) -> str:
    df = df.tail(252).copy()
    x = range(len(df))

    fig, (ax_p, ax_v, ax_r) = plt.subplots(
        3, 1, figsize=(8.6, 6.6), sharex=True,
        gridspec_kw={"height_ratios": [3, 1, 1.4]},
    )
    close = df["Close"].astype(float)
    ax_p.plot(x, close, color="#1f3b73", lw=1.4, label="Close")
    if ind.get("ma20") is not None:
        ax_p.plot(x, ind["ma20"].tail(252).values, color="#e8a33d", lw=1.0, label="SMA20")
    if ind.get("ma50") is not None:
        ax_p.plot(x, ind["ma50"].tail(252).values, color="#3a9d5d", lw=1.0, label="SMA50")
    if ind.get("ma200") is not None and not pd.isna(ind["ma200"].iloc[-1]):
        ax_p.plot(x, ind["ma200"].tail(252).values, color="#c0504d", lw=1.0, label="SMA200")
    ax_p.set_title(f"{symbol}  (Daily)", fontsize=11, loc="left")
    ax_p.legend(loc="upper left", fontsize=8, ncol=4)
    ax_p.grid(alpha=0.25)

    vol = df["Volume"].astype(float)
    colors = ["#3a9d5d" if c >= o else "#c0504d" for c, o in zip(df["Close"], df["Open"])]
    ax_v.bar(x, vol / 1e6, color=colors, width=0.8)
    ax_v.set_ylabel("Volume (M)", fontsize=8)
    ax_v.grid(alpha=0.25)

    rsi_series = ind["rsi_series"].tail(252)
    ax_r.plot(x, rsi_series.values, color="#6a3d9a", lw=1.0)
    ax_r.axhline(70, color="#c0504d", ls="--", lw=0.7)
    ax_r.axhline(30, color="#3a9d5d", ls="--", lw=0.7)
    ax_r.set_ylim(0, 100)
    ax_r.set_ylabel("RSI14", fontsize=8)
    ax_r.grid(alpha=0.25)

    step = max(1, len(df) // 6)
    ticks = list(range(0, len(df), step))
    labels = [str(df.index[i].date()) for i in ticks]
    ax_r.set_xticks(ticks)
    ax_r.set_xticklabels(labels, rotation=30, fontsize=7)

    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")
