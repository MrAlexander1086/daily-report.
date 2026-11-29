"""ระบบติดตามหุ้นไทยรายวันอัตโนมัติ
วิธีรัน:  python src/main.py
ผลลัพธ์: output/report_<วันที่>.html  +  output/daily_results_<วันที่>.csv
"""
import csv
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from data_fetcher import fetch_history, fetch_fundamentals, fetch_set_index
from indicators import latest_indicators
from custom_data import load_watchlist, load_analyst_inputs
from screener import analyze
from charts import render_chart
import report as report_mod


def _f(v, nd=2):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


def main():
    cfg = ROOT / "config"
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)

    watchlist = load_watchlist(cfg / "watchlist.csv")
    analyst = load_analyst_inputs(cfg / "analyst_inputs.csv")
    print(f"[i] Watchlist {len(watchlist)} ตัว | ข้อมูลวิเคราะห์ที่บันทึก {len(analyst)} ตัว")

    set_idx = fetch_set_index()
    if set_idx:
        print(f"[i] SET {set_idx['last']:.2f} ({set_idx['chg_pct']:+.2f}%)")

    results = []
    for row in watchlist:
        sym = row["symbol"]
        print(f"[·] ประมวลผล {sym} ...")
        try:
            hist = fetch_history(sym, period="1y")
            if hist is None or len(hist) < 30:
                raise RuntimeError("ดึงราคาไม่ได้หรือข้อมูลสั้นเกินไป")
            ind = latest_indicators(hist)
            fund = fetch_fundamentals(sym)
            a_row = analyst.get(sym)
            ana = analyze(ind, fund, a_row)
            chart = render_chart(sym, hist, ind)

            target = None
            upside = None
            rating = ""
            if a_row:
                try:
                    target = float(a_row.get("target_price") or "")
                except (TypeError, ValueError):
                    target = None
                if target and ind["last_close"]:
                    upside = (target / ind["last_close"] - 1) * 100
                rating = (a_row.get("rating") or "").strip()

            results.append({
                "symbol": sym,
                "name_th": row.get("name_th", ""),
                "sector": row.get("sector", ""),
                "thesis": row.get("thesis", ""),
                "last": _f(ind["last_close"]),
                "chg_pct": _f(ind.get("chg_pct")),
                "rsi": _f(ind.get("rsi14"), 0),
                "pe": _f(fund.get("trailing_pe")),
                "roe": _f(fund.get("roe"), 4),
                "div_yield": _f(fund.get("div_yield"), 4),
                "target": _f(target),
                "upside": _f(upside, 1),
                "rating": rating,
                "source": (a_row or {}).get("source", ""),
                "t_score": ana["score_tech"],
                "f_score": ana["score_fund"],
                "a_score": ana["score_analyst"],
                "total": ana["score_total"],
                "grade": ana["grade"],
                "signals": ana["signals"],
                "chart": chart,
                "status": "ok",
            })
        except Exception as e:
            results.append({
                "symbol": sym, "name_th": row.get("name_th", ""), "sector": row.get("sector", ""),
                "thesis": row.get("thesis", ""), "last": None, "chg_pct": None, "rsi": None,
                "pe": None, "roe": None, "div_yield": None, "target": None, "upside": None,
                "rating": "", "source": "", "t_score": 0, "f_score": 0, "a_score": 0,
                "total": 0, "grade": "ดึงข้อมูลไม่สำเร็จ", "signals": [f"ข้อผิดพลาด: {e}"],
                "chart": None, "status": "error", "error": str(e),
            })
            traceback.print_exc(limit=1)

    # บันทึกตารางผลลัพธ์ CSV (utf-8-sig เปิดใน Excel ได้เลย)
    today = __import__("datetime").datetime.now().strftime("%Y%m%d")
    csv_path = out_dir / f"daily_results_{today}.csv"
    cols = ["symbol", "name_th", "sector", "last", "chg_pct", "rsi", "pe", "roe",
            "div_yield", "target", "upside", "rating", "t_score", "f_score", "a_score",
            "total", "grade", "signals"]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in results:
            rr = {k: r.get(k) for k in cols}
            rr["signals"] = " | ".join(r["signals"])
            w.writerow(rr)

    # รายงาน HTML
    report_date = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
    html_path = out_dir / f"report_{report_date}.html"
    report_mod.render(results, set_idx, list(analyst.values()), html_path)
    latest = out_dir / "latest_report.html"
    latest.write_text(html_path.read_text(encoding="utf-8"), encoding="utf-8")

    print("\n[สรุปอันดับคะแนน]")
    for r in sorted(results, key=lambda x: -x["total"]):
        print(f"  {r['symbol']:<8} {r['total']:>3}/100  {r['grade']}")
    print(f"\n[✓] รายงาน: {html_path}")
    print(f"[✓] ตาราง: {csv_path}")


if __name__ == "__main__":
    main()
