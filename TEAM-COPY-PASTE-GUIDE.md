# คู่มือติดตั้งสำหรับทีม (Copy-Paste) — Daily Thai Stock Report

วัตถุประสงค์: ตั้งค่า GitHub Actions ให้ระบบติดตามหุ้นไทยรันเองทุกวันจันทร์–ศุกร์ หลังตลาดปิด
(16:30 น. ไทย) สร้างรายงาน HTML + CSV แล้วบันทึกกลับเข้า repo เปิดดูบนแท็บเล็ต/มือถือได้เลย
ไม่ต้องติดตั้ง Python บนเครื่องผู้ใช้งาน

> ไฟล์เดียวที่ต้องวางบน GitHub เพื่อให้ Actions ทำงานคือ
> **`.github/workflows/daily-report.yml`** (เนื้อหาอยู่ท้ายคู่มือนี้ คัดลอกทั้งบล็อกไปวางได้เลย)

---

## 1. โครงไฟล์ที่ต้องมีใน repo

```
ชื่อ-repo/
├── .github/
│   └── workflows/
│       └── daily-report.yml      ← ไฟล์ workflow (คัดลอกจากท้ายเอกสารนี้)
├── config/
│   ├── watchlist.csv             # รายชื่อหุ้นที่ติดตาม (ทีมแก้เพิ่มได้)
│   └── analyst_inputs.csv         # เรตติ้ง/ราคาเป้าหมาย/บันทึกวิเคราะห์
├── src/
│   ├── main.py                   # ลำดับงานหลัก (workflow เรียก python src/main.py)
│   ├── data_fetcher.py           # ดึงราคาจริง Yahoo Finance (.BK)
│   ├── indicators.py             # SMA / EMA / RSI / MACD / ปริมาณ
│   ├── screener.py                # กฎให้คะแนนรวม 100 คะแนน
│   ├── custom_data.py             # อ่านไฟล์ watchlist.csv / analyst_inputs.csv
│   ├── charts.py                  # สร้างกราฟราคา + ปริมาณ + RSI
│   └── report.py                 # สร้างรายงาน HTML
├── output/                        # รายงานถูกสร้างอัตโนมัติ (โฟลเดอร์ว่างได้)
├── requirements.txt              # yfinance, pandas, numpy, matplotlib
├── README.md
└── GITHUB_ACTIONS_SETUP.md
```

## 2. วางไฟล์ workflow บนหน้าเว็บ GitHub (ทำตามภาพหน้าจอได้เลย)

1. เปิด repo → ปุ่ม **Add file** → **Create new file**
2. ช่องพิมพ์ชื่อไฟล์ (ด้านบนสุด) พิมพ์ **path เต็ม** นี้ทั้งบรรทัด:
   ```
   .github/workflows/daily-report.yml
   ```
   - พิมพ์เครื่องหมาย `/` แล้ว GitHub จะสร้างโฟลเดอร์ย่อย `.github` และ `workflows` ให้เองอัตโนมัติ
   - **ห้ามพิมพ์แค่ `daily-report.yml`** เด็ดขาด เพราะไฟล์ที่อยู่นอกโฟลเดอร์ `.github/workflows/` GitHub Actions จะไม่รู้จัก
3. ในช่องแก้ไขเนื้อหา ("Enter file contents here") วางโค้ด YAML จากหัวข้อที่ 4 ด้านล่างทั้งบล็อก
4. กดปุ่มสีเขียว **Commit changes...** → (ใส่ข้อความเช่น `add daily report workflow`) → **Commit changes**

## 3. ตั้งค่าที่เหลือ (ทำครั้งเดียว)

### 3.1 เปิดสิทธิ์ให้เขียนไฟล์กลับ repo
**Settings → Actions → General → Workflow permissions**
- เลือก **Read and write permissions** → **Save**
- จำเป็นเพราะ workflow ต้อง commit ไฟล์รายงานใหม่กลับเข้า repo

### 3.2 ทดสอบรันมือหนึ่งครั้ง
1. แท็บ **Actions** → เลือก workflow ชื่อ **Daily Thai Stock Report**
2. ปุ่ม **Run workflow** → **Run workflow**
3. รอ 1–3 นาที จนสถานะเป็นเครื่องหมายถูกสีเขียว
4. เปิดโฟลเดอร์ `output/` ใน repo ควรมีไฟล์ใหม่:
   - `report_YYYY-MM-DD.html` — รายงานเต็ม
   - `latest_report.html` — ชี้ไปรายงานล่าสุดเสมอ
   - `daily_results_YYYYMMDD.csv` — ตารางคะแนนเปิดใน Excel ได้

หลังจากนั้นระบบจะรันอัตโนมัติเองทุกวันจันทร์–ศุกร์ 16:30 น. (ไทย)

### 3.3 (ทางเลือก) เปิด GitHub Pages ให้เปิดด้วยลิงก์เดียวบนแท็บเล็ต
1. **Settings → Secrets and variables → Actions → Variables → New repository variable**
   - Name: `PAGES_ENABLED`  Value: `true`  → Save
2. **Settings → Pages → Build and deployment → Source** เลือก **GitHub Actions**
3. กด **Run workflow** อีกครั้งหนึ่ง → จะได้ URL ถาวร เช่น
   `https://<username>.github.io/<repo-name>/` ทับ bookmark ใน Chrome บนแท็บเล็ตได้เลย
4. ปิดใช้งานได้โดยเปลี่ยน Value เป็น `false` หรือลบ variable

## 4. โค้ด workflow (คัดลอกทั้งบล็อกไปวางในขั้นที่ 2.3)

```yaml
name: Daily Thai Stock Report

# ============================================================
# ไฟล์ workflow สำหรับ GitHub Actions
# ตำแหน่งที่ต้องวาง: .github/workflows/daily-report.yml
# ------------------------------------------------------------
# รันอัตโนมัติ: ทุกวันจันทร์–ศุกร์ 16:30 น. เวลาไทย (Asia/Bangkok)
#               = 09:30 UTC  (GitHub Actions นับเวลาเป็น UTC เสมอ)
# ทดสอบมือได้:  แท็บ Actions → "Daily Thai Stock Report" → Run workflow
# คิวฟรีอาจล่าช้ากว่ากำหนด 5–20 นาที ไม่กระทบข้อมูลรายวัน
# ============================================================
on:
  schedule:
    - cron: "30 9 * * 1-5"
  workflow_dispatch:

# ต้องมี contents: write เพราะ workflow commit ไฟล์รายงานกลับ repo
# (บนหน้าเว็บยังต้องเปิด Settings → Actions → General →
#  Workflow permissions → Read and write permissions ด้วย)
permissions:
  contents: write

concurrency:
  group: daily-stock-report
  cancel-in-progress: false

jobs:
  run:
    name: ดึงข้อมูลและสร้างรายงานรายวัน
    runs-on: ubuntu-latest
    timeout-minutes: 15
    env:
      TZ: Asia/Bangkok
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Setup Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-file: requirements.txt

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run tracker (python src/main.py)
        run: python src/main.py

      # GitHub Pages ใช้ index.html เป็นหน้าแรก; latest_report.html คือรายงานล่าสุดเสมอ
      - name: เตรียมหน้าแรก index.html สำหรับ GitHub Pages
        if: vars.PAGES_ENABLED == 'true'
        run: cp output/latest_report.html output/index.html

      - name: Commit รายงานกลับ repository
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add output
          git commit -m "daily report $(date +%F) [skip ci]" || echo "ไม่มีข้อมูลเปลี่ยนแปลงในรอบนี้"
          git push

      - name: อัปโหลดไฟล์รายงานเป็น artifact (ดาวน์โหลดจากหน้า Actions ได้)
        if: always()
        continue-on-error: true
        uses: actions/upload-artifact@v4
        with:
          name: stock-report-${{ github.run_number }}
          path: output
          retention-days: 30

      - name: สรุปไฟล์ในรอบนี้ (แสดงในหน้า run ของ Actions)
        if: always()
        continue-on-error: true
        run: |
          echo "## รายงานรอบวัน $(date +%F)" >> "$GITHUB_STEP_SUMMARY"
          echo "ไฟล์ในโฟลเดอร์ output/:" >> "$GITHUB_STEP_SUMMARY"
          ls -1 output/ >> "$GITHUB_STEP_SUMMARY" || true

      - name: อัปโหลด artifact สำหรับ GitHub Pages
        if: vars.PAGES_ENABLED == 'true'
        uses: actions/upload-pages-artifact@v3
        with:
          path: output

  deploy-pages:
    name: เผยแพร่ GitHub Pages (เฉพาะเมื่อเปิดใช้งาน)
    if: vars.PAGES_ENABLED == 'true'
    needs: run
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deploy.outputs.page_url }}
    permissions:
      pages: write
      id-token: write
    steps:
      - name: Deploy to GitHub Pages
        id: deploy
        uses: actions/deploy-pages@v4
```

## 5. ปรับแต่งที่ทีมมักต้องแก้

| ต้องการเปลี่ยน | แก้ตรงไหน |
|---|---|
| เวลารัน (เช่น 18:00 ไทย) | บรรทัด `cron:` (เวลา UTC) — 18:00 ไทย = `0 11 * * 1-5` |
| ชื่อสคริปต์หลักไม่ใช่ `src/main.py` | บรรทัด `run: python src/main.py` ให้ตรงกับไฟล์จริง |
| รายการหุ้นติดตาม | แก้ `config/watchlist.csv` เพิ่มแถวได้เลย |
| เรตติ้ง/ราคาเป้าหมายจากบทวิเคราะห์ | แก้ `config/analyst_inputs.csv` |
| เพิ่ม dependency | เพิ่มชื่อใน `requirements.txt` |

## 6. ตารางแก้ปัญหาเบื้องต้น

| อาการ | สาเหตุที่พบบ่อย | วิธีแก้ |
|---|---|---|
| แท็บ Actions ไม่มีชื่อ workflow เลย | path ไฟล์ผิด ไม่ได้อยู่ใน `.github/workflows/` | ตรวจช่องชื่อไฟล์ต้องเป็น `.github/workflows/daily-report.yml` |
| ขั้น Commit / git push แดง | ยังไม่เปิด Read and write permissions | ทำขั้น 3.1 แล้วกด Run workflow ซ้ำ |
| รันเขียว แต่ไม่มีไฟล์ใน `output/` | ชื่อสคริปต์ใน workflow ไม่ตรงกับไฟล์จริง / pip install ไม่ผ่าน | เปิดดู log ในแท็บ Actions แต่ละขั้น |
| บางหุ้นขึ้นสถานะดึงข้อมูลไม่สำเร็จ | Yahoo Finance ตอบไม่ทัน/ไม่มีข้อมูลตัวนั้น | รอบถัดไปมักหาย; บันทึกข้อมูลพื้นฐานเพิ่มเองใน analyst_inputs.csv ได้ |
| workflow หยุดรันเอง | GitHub ปิด schedule ที่ไม่มีกิจกรรม 60 วัน | เข้าแท็บ Actions กด Run workflow หนึ่งครั้งก็ปลุกกลับมา |

**โควตาฟรี:** รันรอบละไม่เกิน ~3 นาที × ~22 วัน/เดือน ≈ 66 นาที/เดือน
repo Private แผนฟรีมี 2,000 นาที/เดือน; repo Public ใช้ Actions ได้ไม่จำกัดนาที

## 7. ข้อควรระวังด้านข้อมูลและกฎหมาย (อ่านก่อนเผยแพร่ภายนอก)

- ใช้ข้อมูลราคาสาธารณะที่แหล่งเปิดเผย (Yahoo Finance ดีเลย์ ~15 นาที) เพื่อติดตาม/วิเคราะห์ส่วนตัวหรือภายในหน่วยงาน
- **ห้าม**ใช้งานกับข้อมูลส่วนบุคคล (ชื่อ-เบอร์-ที่อยู่ของบุคคล) โดยไม่มีฐานตามกฎหมาย PDPA; **ห้าม**ล็อกอินข้ามสิทธิ์ ข้าม Captcha หรือระบบป้องกันการเข้าถึงของเว็บปลายทาง
- ก่อนดึงเนื้อหาจากแหล่งใดอัตโนมัติ ให้ตรวจ Terms of Service และ `robots.txt` ของแหล่งนั้น; ข้อมูลบทวิเคราะห์/บทความมีลิขสิทธิ์ ห้ามนำไปเผยแพร่หรือใช้เชิงพาณิชย์โดยไม่ได้รับอนุญาต
- รายงานนี้เป็นเครื่องมือช่วยกรองข้อมูล **ไม่ใช่คำแนะนำซื้อขายหลักทรัพย์** ควรยืนยันราคากับแพลตฟอร์มซื้อขายจริงก่อนทุกครั้ง
