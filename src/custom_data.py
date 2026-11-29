"""โหลดข้อมูลที่ผู้ใช้เพิ่มเองได้:
1) watchlist.csv   - รายชื่อหุ้นที่ต้องการติดตาม + เหตุผลส่วนตัว
2) analyst_inputs.csv - เรตติ้ง / ราคาเป้าหมาย / บันทึกวิเคราะห์ที่ผู้ใช้นำเข้าเอง
   (เช่น คัดลอกมาจากรายงานโบรก, บทวิเคราะห์น่าเชื่อถือ, หรือมุมมองส่วนตัว)
"""
import csv
from datetime import date, datetime
from pathlib import Path


def _parse_date(s: str):
    s = (s or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def load_watchlist(path: Path) -> list:
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            sym = (r.get("symbol") or "").strip().upper()
            if not sym:
                continue
            rows.append(
                {
                    "symbol": sym,
                    "name_th": (r.get("name_th") or "").strip(),
                    "sector": (r.get("sector") or "").strip(),
                    "priority": (r.get("priority") or "medium").strip().lower(),
                    "thesis": (r.get("thesis") or "").strip(),
                    "added_date": (r.get("added_date") or "").strip(),
                }
            )
    return rows


def load_analyst_inputs(path: Path) -> dict:
    """คืน dict: symbol -> แถวล่าสุด (เรียงตาม report_date)"""
    latest: dict = {}
    if not path.exists():
        return latest
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            sym = (r.get("symbol") or "").strip().upper()
            if not sym:
                continue
            r["_date"] = _parse_date(r.get("report_date", "")) or date.min
            prev = latest.get(sym)
            if prev is None or r["_date"] >= prev["_date"]:
                latest[sym] = r
    return latest
