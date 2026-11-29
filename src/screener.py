"""ระบบคัดกรอง (Screener) แบ่งคะแนน 3 กลุ่ม รวมเต็ม 100 คะแนน
- เทคนิคอล 40 คะแนน (แนวโน้ม/โมเมนตัมจากราคาและปริมาณ)
- พื้นฐาน  30 คะแนน (มูลค่า/คุณภาพ/ปันผล จากข้อมูลฟรี; ถ้าขาดจะไม่หักและแจ้งให้เติมเอง)
- ผู้ใช้/นักวิเคราะห์ 30 คะแนน (เรตติ้ง ราคาเป้าหมาย upside และบันทึกที่ผู้ใช้เพิ่ม)
หมายเหตุ: คะแนนนี้เป็นตัวช่วยกรอง ไม่ใช่คำแนะนำซื้อขาย
"""
import math

TECH_MAX, FUND_MAX, ANA_MAX = 40, 30, 30


def _safe(x):
    return x if x is not None and not (isinstance(x, float) and math.isnan(x)) else None


def score_technical(ind: dict):
    score, reasons = 0, []
    close, s20, s50 = _safe(ind["last_close"]), _safe(ind["sma20"]), _safe(ind["sma50"])
    rsi, hist, hist_prev = _safe(ind["rsi14"]), _safe(ind["macd_hist"]), _safe(ind["macd_hist_prev"])
    vr = _safe(ind["vol_ratio"])

    if close and s20 and close > s20:
        score += 8; reasons.append("ราคาปิดสูงกว่า SMA20 (แนวโน้มขาขึ้นระยะสั้น)")
    elif close and s20:
        reasons.append("ราคาปิดต่ำกว่า SMA20 (แนวโน้มยังไม่ชัดเจน)")
    if close and s50 and close > s50:
        score += 8; reasons.append("ราคาปิดสูงกว่า SMA50 (ยืนเหนือแนวโน้มกลาง)")
    if s20 and s50 and s20 > s50:
        score += 6; reasons.append("SMA20 อยู่เหนือ SMA50 (แนวโน้มขาขึ้น)")
    if rsi is not None:
        if 40 <= rsi <= 70:
            score += 8; reasons.append(f"RSI {rsi:.0f} อยู่ในเขตโมเมนตัมปกติ (40-70)")
        elif 30 <= rsi < 40:
            score += 4; reasons.append(f"RSI {rsi:.0f} อ่อนตัวเข้าโซนรอสะสม")
        elif rsi > 70:
            reasons.append(f"RSI {rsi:.0f} เข้าเขตซื้อมากเกินไป (overbought) ระวังการรีบเข้า")
        elif rsi < 30:
            score += 3; reasons.append(f"RSI {rsi:.0f} เขต oversold รอดูการกลับตัว")
    if hist is not None and hist > 0:
        score += 6; reasons.append("MACD เป็นบวก (โมเมนตัมขาขึ้น)")
    elif hist_prev is not None and hist is not None and hist < 0 < hist_prev:
        reasons.append("MACD เพิ่งตัดลง (สัญญาณเตือนระยะสั้น)")
    if vr is not None and vr >= 1.2:
        score += 4; reasons.append(f"ปริมาณซื้อขาย {vr:.1f} เท่าค่าเฉลี่ย 20 วัน (มีแรงเข้าสนับสนุน)")
    return score, reasons


def score_fundamental(fund: dict):
    score, reasons, missing = 0, [], []
    pe, pb = _safe(fund.get("trailing_pe")), _safe(fund.get("pb"))
    roe, div, de = _safe(fund.get("roe")), _safe(fund.get("div_yield")), _safe(fund.get("de_ratio"))

    if pe is not None and pe > 0:
        if pe < 15:
            score += 8; reasons.append(f"P/E {pe:.1f} ต่ำ (มูลค่าสมเหตุสมผล)")
        elif pe < 25:
            score += 5; reasons.append(f"P/E {pe:.1f} อยู่ในระดับปานกลาง")
        elif pe < 35:
            score += 2; reasons.append(f"P/E {pe:.1f} ค่อนข้างสูง ต้องยืนยันการเติบโต")
        else:
            reasons.append(f"P/E {pe:.1f} สูงมาก ระวังความคาดหวังสูง")
    else:
        missing.append("P/E")

    if roe is not None:
        if roe >= 0.15:
            score += 8; reasons.append(f"ROE {roe*100:.1f}% สูง (ใช้ทุนทำกำไรดี)")
        elif roe >= 0.10:
            score += 5; reasons.append(f"ROE {roe*100:.1f}% ปานกลาง")
        elif roe >= 0.05:
            score += 2; reasons.append(f"ROE {roe*100:.1f}% ต่ำ")
    else:
        missing.append("ROE")

    if div is not None:
        if div >= 0.04:
            score += 7; reasons.append(f"เงินปันผลผลตอบแทน {div*100:.1f}% สูง")
        elif div >= 0.02:
            score += 4; reasons.append(f"เงินปันผลผลตอบแทน {div*100:.1f}% ปานกลาง")
        elif div >= 0.01:
            score += 2; reasons.append(f"เงินปันผลผลตอบแทน {div*100:.1f}% ต่ำ")
    else:
        missing.append("Dividend Yield")

    if de is not None:
        if de < 50:
            score += 7; reasons.append("หนี้สิน/ทุนต่ำ งบดุลปลอดภัย")
        elif de < 100:
            score += 4; reasons.append("หนี้สิน/ทุนระดับปานกลาง")
        elif de < 150:
            score += 2; reasons.append("หนี้สิน/ทุนค่อนข้างสูง")
    else:
        missing.append("D/E")

    if missing:
        reasons.append(f"ข้อมูล {', '.join(missing)} ไม่ครบจากแหล่งฟรี: เพิ่มได้เองใน analyst_inputs.csv")
    return score, reasons


def score_analyst(row: dict | None, last_price: float | None):
    score, reasons = 0, []
    if not row:
        reasons.append("ยังไม่มีข้อมูลเรตติ้ง/ราคาเป้าหมายที่เพิ่มเอง (ดูวิธีเพิ่มใน README)")
        return score, reasons

    rating = (row.get("rating") or "").strip().lower()
    if "buy" in rating or "ซื้อ" in rating:
        score += 15; reasons.append("เรตติ้ง: ซื้อ (จากข้อมูลที่ผู้ใช้เพิ่ม)")
    elif "hold" in rating or "neutral" in rating or "ถือ" in rating:
        score += 8; reasons.append("เรตติ้ง: ถือ/รอติดตาม")
    elif "sell" in rating or "ขาย" in rating:
        reasons.append("เรตติ้ง: ขาย/ลดน้ำหนัก (ควรระวัง)")
    else:
        reasons.append("เรตติ้งยังไม่ระบุค่า (Buy/Hold/Sell)")

    try:
        target = float(row.get("target_price") or "")
    except (TypeError, ValueError):
        target = None
    if target and last_price:
        upside = (target / last_price - 1) * 100
        if upside >= 20:
            score += 10; reasons.append(f"ราคาเป้าหมายสูงกว่าราคาปัจจุบัน {upside:.1f}%")
        elif upside >= 10:
            score += 6; reasons.append(f"ราคาเป้าหมายสูงกว่าราคาปัจจุบัน {upside:.1f}% (upside ปานกลาง)")
        elif upside > 0:
            score += 3; reasons.append(f"ราคาเป้าหมายสูงกว่าราคาปัจจุบันเพียง {upside:.1f}%")
        else:
            reasons.append(f"ราคาเป้าหมายต่ำกว่าราคาปัจจุบัน {upside:.1f}%")

    note = (row.get("note") or "").strip()
    rdate = row.get("_date")
    if note:
        if rdate and rdate.toordinal() != 1 and (date_today_diff(rdate) <= 45):
            score += 5; reasons.append("บันทึกวิเคราะห์มีอายุไม่เกิน 45 วัน")
        elif note:
            score += 2; reasons.append("มีบันทึกวิเคราะห์ประกอบ (ควรอัปเดตให้เป็นปัจจุบัน)")
    return score, reasons


def date_today_diff(d):
    from datetime import date as _date
    return (_date.today() - d).days


def grade(total: int) -> str:
    if total >= 70:
        return "น่าสนใจ – ศึกษาเพิ่มรอจังหวะ"
    if total >= 50:
        return "อยู่ในข่ายติดตาม"
    if total >= 35:
        return "สัญญาณอ่อน รอการยืนยัน"
    return "ยังไม่ผ่านเกณฑ์"


def analyze(ind: dict | None, fund: dict, analyst_row: dict | None):
    t, rt = score_technical(ind) if ind else (0, ["ดึงข้อมูลราคาไม่สำเร็จ"])
    f, rf = score_fundamental(fund)
    a, ra = score_analyst(analyst_row, ind["last_close"] if ind else None)
    total = t + f + a
    return {
        "score_tech": t, "score_fund": f, "score_analyst": a,
        "score_total": total, "grade": grade(total),
        "signals": rt + rf + ra,
    }
