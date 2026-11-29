"""สร้างรายงาน HTML รายวัน: ภาพรวมตลาด + ตารางสรุปคะแนน + กราฟรายตัว + ข้อมูลที่ผู้ใช้เพิ่ม"""
import html
from datetime import datetime


def _f(v, fmt="{:.2f}", dash="–"):
    if v is None:
        return dash
    try:
        return fmt.format(v)
    except (ValueError, TypeError):
        return dash


GRADE_COLOR = {
    "น่าสนใจ – ศึกษาเพิ่มรอจังหวะ": "#1a7f37",
    "อยู่ในข่ายติดตาม": "#b7791f",
    "สัญญาณอ่อน รอการยืนยัน": "#9a6700",
    "ยังไม่ผ่านเกณฑ์": "#b42318",
}


def render(results: list, set_idx: dict, analyst_rows: list, out_path):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows_html = []
    for r in sorted(results, key=lambda x: -x["total"]):
        chip = GRADE_COLOR.get(r["grade"], "#555")
        rows_html.append(f"""
        <tr>
          <td><b>{html.escape(r['symbol'])}</b></td>
          <td>{html.escape(r['name_th'])}</td>
          <td>{html.escape(r['sector'])}</td>
          <td class="num">{_f(r['last'])}</td>
          <td class="num {'up' if (r['chg_pct'] or 0) >= 0 else 'down'}">{_f(r['chg_pct'], '{:+.2f}%')}</td>
          <td class="num">{_f(r['rsi'], '{:.0f}')}</td>
          <td class="num"><b>{r['total']}</b>/100</td>
          <td><span class="chip" style="background:{chip}1a;color:{chip}">{html.escape(r['grade'])}</span></td>
          <td class="num">{_f(r['target'])}</td>
          <td class="num">{_f(r['upside'], '{:+.1f}%')}</td>
          <td>{html.escape(r['rating'] or '–')}</td>
        </tr>""")

    cards_html = []
    for r in sorted(results, key=lambda x: -x["total"]):
        signals = "".join(f"<li>{html.escape(s)}</li>" for s in r["signals"])
        chart = (
            f'<img src="data:image/png;base64,{r["chart"]}" alt="{r["symbol"]}">'
            if r["chart"] else f'<p class="err">ไม่สามารถสร้างกราฟได้: {html.escape(r.get("error",""))}</p>'
        )
        thesis = f"<p class='note'><b>มุมมองที่บันทึกไว้:</b> {html.escape(r['thesis'])}</p>" if r["thesis"] else ""
        cards_html.append(f"""
        <div class="card">
          <div class="card-head">
            <h3>{html.escape(r['symbol'])} <span class="sub">{html.escape(r['name_th'])}</span></h3>
            <div class="scores">
              <span>เทคนิคอล {r['t_score']}/40</span>
              <span>พื้นฐาน {r['f_score']}/30</span>
              <span>นักวิเคราะห์/ผู้ใช้ {r['a_score']}/30</span>
              <span class="tot">รวม {r['total']}/100</span>
            </div>
          </div>
          {chart}
          <ul class="signals">{signals}</ul>
          {thesis}
        </div>""")

    ana_rows = []
    for a in analyst_rows:
        ana_rows.append(f"""
        <tr>
          <td><b>{html.escape(a['symbol'])}</b></td>
          <td>{html.escape(a.get('source',''))}</td>
          <td>{html.escape(a.get('rating',''))}</td>
          <td class="num">{_f(_to_float(a.get('target_price')), '{:.2f}')}</td>
          <td>{html.escape(a.get('report_date',''))}</td>
          <td>{html.escape(a.get('note',''))}</td>
        </tr>""")

    set_line = ""
    if set_idx:
        set_line = (
            f"ดัชนี SET ปัจจุบัน <b>{set_idx['last']:.2f}</b> "
            f"<span class='{'up' if (set_idx['chg_pct'] or 0) >= 0 else 'down'}'>"
            f"({set_idx['chg_pct']:+.2f}%)</span> เมื่อ {set_idx['date']}"
        )

    page = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8">
<title>รายงานติดตามหุ้นไทย {now}</title>
<style>
body{{font-family:-apple-system,'Segoe UI',Tahoma,sans-serif;margin:0;background:#f5f6f8;color:#1d2433}}
header{{background:#1f3b73;color:#fff;padding:22px 28px}}
header h1{{margin:0 0 6px;font-size:22px}}
header .meta{{font-size:13px;opacity:.92}}
.wrap{{max-width:1180px;margin:0 auto;padding:22px}}
.panel{{background:#fff;border:1px solid #e3e6ec;border-radius:10px;padding:18px 20px;margin-bottom:22px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{padding:8px 10px;border-bottom:1px solid #eceef3;text-align:left}}
th{{background:#f0f3f8;color:#33415c;position:sticky;top:0}}
td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums}}
.up{{color:#1a7f37;font-weight:600}} .down{{color:#b42318;font-weight:600}}
.chip{{padding:3px 9px;border-radius:20px;font-size:12px;font-weight:600}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.card{{background:#fff;border:1px solid #e3e6ec;border-radius:10px;padding:16px}}
.card-head{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;align-items:baseline}}
.card h3{{margin:0 0 4px;font-size:16px}} .sub{{font-size:12px;color:#5a6478;font-weight:400}}
.scores{{font-size:12px;color:#33415c;display:flex;gap:10px;flex-wrap:wrap}}
.scores .tot{{font-weight:700;color:#1f3b73}}
.card img{{width:100%;margin-top:10px;border:1px solid #eee;border-radius:6px}}
.signals{{margin:10px 0 0;padding-left:18px;font-size:12.5px;color:#33415c}}
.signals li{{margin:3px 0}}
.note{{font-size:12.5px;background:#fff8e8;border-left:3px solid #e8a33d;padding:8px 10px;border-radius:4px}}
.err{{color:#b42318;font-size:13px}}
.legend{{font-size:12.5px;line-height:1.7}}
.legend b{{color:#1f3b73}}
footer{{font-size:11.5px;color:#667085;padding:18px 28px;border-top:1px solid #e3e6ec}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<header>
  <h1>ระบบติดตามหุ้นไทยรายวันอัตโนมัติ</h1>
  <div class="meta">สรุป ณ วัน {now} &nbsp;|&nbsp; {set_line or 'ข้อมูลดัชนี SET ไม่พร้อมใช้งานในรอบนี้'}</div>
</header>
<div class="wrap">
  <div class="panel">
    <h2 style="margin-top:0">ตารางสรุปคะแนนตาม Watchlist (เรียงคะแนนสูงสุด)</h2>
    <table>
      <thead><tr><th>สัญลักษณ์</th><th>ชื่อ</th><th>กลุ่ม</th><th class="num">ราคาล่าสุด</th>
      <th class="num">เปลี่ยนแปลง</th><th class="num">RSI</th><th class="num">คะแนนรวม</th><th>ระดับสัญญาณ</th>
      <th class="num">เป้าหมาย</th><th class="num">Upside</th><th>เรตติ้งที่บันทึก</th></tr></thead>
      <tbody>{''.join(rows_html)}</tbody>
    </table>
  </div>
  <div class="panel">
    <h2 style="margin-top:0">กราฟแนวโน้มและสัญญาณรายตัว</h2>
    <div class="grid">{''.join(cards_html)}</div>
  </div>
  <div class="panel">
    <h2 style="margin-top:0">ข้อมูลวิเคราะห์ที่เพิ่มเอง (analyst_inputs.csv)</h2>
    <table><thead><tr><th>สัญลักษณ์</th><th>แหล่งที่มา</th><th>เรตติ้ง</th>
    <th class="num">ราคาเป้าหมาย</th><th>วันที่รายงาน</th><th>บันทึก</th></tr></thead>
    <tbody>{''.join(ana_rows) or '<tr><td colspan="6">ยังไม่มีข้อมูล — ดูวิธีเพิ่มใน README.md</td></tr>'}</tbody></table>
  </div>
  <div class="panel legend">
    <h2 style="margin-top:0">วิธีให้คะแนนและแหล่งข้อมูล</h2>
    <b>เทคนิคอล 40 คะแนน:</b> ราคา vs SMA20/SMA50, แนวโน้มเส้นค่าเฉลี่ย, RSI14 เขตโมเมนตัม, MACD histogram, ปริมาณเทียบค่าเฉลี่ย 20 วัน<br>
    <b>พื้นฐาน 30 คะแนน:</b> P/E, ROE, เงินปันผลผลตอบแทน, หนี้สิน/ทุน (แหล่งฟรี yfinance; รายการที่ขาดให้เติมเองได้)<br>
    <b>นักวิเคราะห์/ผู้ใช้ 30 คะแนน:</b> เรตติ้ง Buy/Hold/Sell, ราคาเป้าหมายเทียบราคาปัจจุบัน (upside), ความใหม่ของบันทึกวิเคราะห์<br>
    <b>แหล่งข้อมูลจริง:</b> ราคารายวัน Yahoo Finance (สัญลักษณ์ .BK, ดีเลย์ ~15 นาที); ข้อมูลพื้นฐานเสริม; รายงานวิจัยและข่าวน่าเชื่อถือนำเข้าด้วยตนเอง (SET, รายงานโบรก SCBS / Krungsri / Bualuang / Finansia / Tisco ฯลฯ) — ดูรายชื่อแหล่งใน PLAN.md
  </div>
</div>
<footer>
  ข้อความนี้เป็นระบบช่วยกรองและติดตามข้อมูล ไม่ใช่คำแนะนำในการซื้อหรือขายหลักทรัพย์ การลงทุนมีความเสี่ยง ควรศึกษาข้อมูลครบถ้วนและพิจารณาความเหมาะสมกับตนเองก่อนตัดสินใจ.<br>
  ข้อมูลราคามาจากแหล่งสาธารณะ (Yahoo Finance) อาจมีความล่าช้าหรือคลาดเคลื่อน ควรตรวจสอบราคาจากแพลตฟอร์มซื้อขายจริงก่อนสั่งซื้อทุกครั้ง.
</footer>
</body></html>"""
    out_path.write_text(page, encoding="utf-8")
    return out_path


def _to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None
