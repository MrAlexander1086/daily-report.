# วิธีตั้งค่ารันอัตโนมัติบน GitHub Actions

ไฟล์ workflow: `.github/workflows/daily-report.yml`

**แนวคิด:** ทุกวันจันทร์–ศุกร์เวลา 16:30 น. (หลังตลาดหลักทรัพย์ปิด) GitHub จะรัน `python src/main.py` บนเซิร์ฟเวอร์ฟรีของ GitHub ดึงข้อมูลราคาล่าสุดจาก Yahoo Finance สร้างรายงาน HTML + CSV แล้ว commit กลับเข้า repository แท็บเล็ต Samsung Galaxy Tab S11 (หรือมือถือ/คอมเครื่องอื่น) แค่เปิดลิงก์รายงานใน Chrome โดยไม่ต้องติดตั้ง Python บนเครื่อง

> workflow นี้ไม่ต้องใช้ API key หรือ Secret ใด ๆ เพราะข้อมูลราคามาจาก Yahoo Finance แบบฟรี

---

## ขั้นตอนที่ 1 — Push โปรเจกต์ขึ้น GitHub

บนเครื่องที่มีโฟลเดอร์ `thai-stock-tracker` (คอมพิวเตอร์/โน้ตบุ๊ก หรือ Termux บนแท็บเล็ตก็ได้):

```bash
cd thai-stock-tracker
git init
git add .
git commit -m "initial: thai stock tracker"
git branch -M main
git remote add origin https://github.com/<USERNAME>/<REPO_NAME>.git
git push -u origin main
```

- สร้าง repository ใหม่บน GitHub ก่อน (จะเป็น Private หรือ Public ก็ได้)
- ถ้า repo ชื่อว่า `thai-stock-tracker` ตามได้เลย `<REPO_NAME>` = `thai-stock-tracker`

## ขั้นตอนที่ 2 — เปิดสิทธิ์ให้ workflow เขียนไฟล์กลับได้

บนหน้า GitHub repo: **Settings → Actions → General → Workflow permissions**

- เลือก **Read and write permissions**
- กด **Save**

(จำเป็นเพราะ workflow ต้อง commit ไฟล์รายงานใหม่กลับเข้า repo)

## ขั้นตอนที่ 3 — ทดสอบรันครั้งแรกด้วยมือ

1. แท็บ **Actions** → เลือก workflow **"Daily Thai Stock Report"**
2. ปุ่ม **Run workflow** → **Run workflow**
3. รอประมาณ 1–3 นาที จนสถานะเป็นเครื่องหมายถูกสีเขียว
4. เปิดโฟลเดอร์ `output/` ใน repo ควรมีไฟล์ `report_<วันที่>.html`, `latest_report.html` และ `daily_results_<วันที่>.csv` ใหม่ถูกเพิ่มโดย `github-actions[bot]`

หลังจากนั้นระบบจะรันอัตโนมัติตามตารางเวลาเองทุกวันทำการ

## ขั้นตอนที่ 4 (ทางเลือก) — เปิด GitHub Pages ให้เปิดด้วยลิงก์เดียวบนแท็บเล็ต

ถ้าเปิดไว้ จะได้ URL ถาวร เช่น `https://<USERNAME>.github.io/<REPO_NAME>/` เปิดใน Chrome บนแท็บเล็ตได้ทันที หน้านี้คือรายงานล่าสุดเสมอ

1. **Settings → Secrets and variables → Actions → Variables → New repository variable**
   - Name: `PAGES_ENABLED`
   - Value: `true`
   - Save
2. **Settings → Pages → Build and deployment → Source** เลือก **GitHub Actions**
3. รัน workflow อีกครั้งครั้งหนึ่ง (จากแท็บ Actions) แล้วกลับมาดูหน้า Pages ของ repo จะมี URL แสดงอยู่

ปิดใช้งานได้โดยเปลี่ยน Value เป็น `false` หรือลบ variable

## วิธีเปิดดูรายงานบนแท็บเล็ต Galaxy Tab S11 (3 ช่องทาง)

1. **Pages URL** (ถ้าเปิดขั้นตอนที่ 4) — ทับ bookmark ไว้ใน Chrome เปิดทีเดียวเจอรายงานล่าสุด
2. **ไฟล์ใน repo ตรง ๆ** — เปิด `output/latest_report.html` ผ่านแอป GitHub หรือเบราว์เซอร์ แล้วกดดู raw HTML; รายงานฝังกราฟเป็น base64 ในไฟล์เดียว เปิดออฟไลน์ได้
3. **Artifacts** — เข้าหน้า run ล่าสุดในแท็บ Actions ส่วนล่างของหน้า **Artifacts** ดาวน์โหลด zip รายงานมาเปิดได้

## ตารางเวลาและข้อควรทราบ

| เรื่อง | รายละเอียด |
|---|---|
| Cron ปัจจุบัน | `30 9 * * 1-5` = จันทร์–ศุกร์ 09:30 UTC = 16:30 น. ไทย |
| ความล่าช้าจาก GitHub | คิวงานฟรีอาจรันช้ากว่ากำหนด 5–20 นาที ไม่กระทบข้อมูลรายวัน |
| วันหยุดตลาด (นักขัตฤกษ์) | workflow ยังรันตามวันจันทร์–ศุกร์ แต่ราคาจะเป็นของวันซื้อขายล่าสุดอัตโนมัติ |
| รายการหยุดทำงานเอง | GitHub จะปิด schedule workflow ถ้าไม่มีกิจกรรมใน repo 60 วัน — แค่เข้าไปกด Run workflow หนึ่งครั้งก็ปลุกกลับมาได้ |
| ความเสถียรของ Yahoo Finance | `yfinance` เป็นแหล่งฟรี บางรอบอาจดึงข้อมูลไม่ครบบางตัว ระบบจะบันทึกแถวสถานะ error ไว้ในรายงานโดยไม่ล้มทั้งรอบ |
| เวลาในชื่อไฟล์ | workflow ตั้ง `TZ=Asia/Bangkok` แล้ว ชื่อไฟล์รายงานจึงตรงวันที่ไทย |

### ปรับเวลา/วันรัน

แก้บรรทัด `cron:` ใน `.github/workflows/daily-report.yml` (เวลาในไฟล์เป็น UTC เสมอ):

| ต้องการรันไทยเวลา | cron (UTC) |
|---|---|
| 16:30 จันทร์–ศุกร์ (ปัจจุบัน) | `30 9 * * 1-5` |
| 18:00 จันทร์–ศุกร์ | `0 11 * * 1-5` |
| เช้า 08:00 จันทร์–ศุกร์ (เช็คผลวันก่อน) | `0 1 * * 1-5` |

## ค่าใช้จ่าย

GitHub Actions ฟรีสำหรับ account ส่วนตัว: 2,000 นาที/เดือน (repo Public ไม่จำกัดนาที) รอบนี้ใช้เวลารันไม่เกิน 3 นาทีต่อวัน รายวันจันทร์–ศุกร์ เดือนละ ~22 วัน รวมไม่เกิน 70 นาที/เดือน อยู่ในโควตาฟาร์สบาย ๆ

## ลิงก์ที่เกี่ยวข้อง

- ตารางหลักเกณฑ์คะแนนและแผนงาน: `PLAN.md`
- คู่มือแก้ watchlist / analyst_inputs: `README.md` หัวข้อ "วิธีเพิ่มข้อมูลของคุณเอง"
