# Work Summary Skill (`work-summary`)

Cross-AI Agent Skill สำหรับสรุปงานแบบกระชับ อ่านเข้าใจง่าย ตรงประเด็น และอ้างอิงจากงานจริง 100% รองรับ **Antigravity / Gemini CLI**, **Claude Code**, **OpenAI Codex** และ **Web Chat (ChatGPT / Claude / Gemini Web)**

เปลี่ยนหลักฐานการทำงานจริงในแต่ละวัน (ไฟล์ที่แก้ไข, git diff, บันทึกการประชุม, log งาน) ให้เป็นสรุปที่ปรับภาษาให้เหมาะกับกลุ่มผู้อ่านจริง โดยถามบริบทที่จำเป็นก่อนเขียน (ผู้อ่าน, ลักษณะงาน, ขอบเขตที่ต้องการเน้น) และแปลงสรุปรายสัปดาห์หรือรายเดือนเป็น **PDF ขนาด A4 (1–2 หน้า)** ด้วยฟอนต์ไม่มีหัว **Noto Sans Thai** โดยไม่ต้องติดตั้งไลบรารีเพิ่ม

---

## Workflow Overview (ภาพรวมการทำงาน)

```mermaid
flowchart LR
    SRC["หลักฐานงานจริง (ไฟล์, git diff, บันทึกงาน)"] --> CTX["work-logs/README.md (บริบทและสารบัญงาน)"]
    CTX --> NOW["โหมด now (work-logs/now/*.md)"]
    CTX --> DAILY["โหมด daily (work-logs/daily/*.md)"]
    DAILY --> WEEKLY["โหมด weekly (work-logs/weekly/*.md)"]
    DAILY --> MONTHLY["โหมด monthly (work-logs/monthly/*.md)"]
    WEEKLY --> MONTHLY
    WEEKLY --> RENDER["scripts/render_pdf.py (Google Fonts Noto Sans Thai)"]
    MONTHLY --> RENDER
    RENDER --> PDF["ไฟล์รายงาน PDF ขนาด A4 (1-2 หน้า)"]
```

---

## 4 Summary Modes (4 โหมดสรุปงาน)

| โหมด (Mode) | ตัวอย่างคำสั่งเรียกใช้ | ผลลัพธ์ที่ได้ | ปลายทางไฟล์ | เหมาะสำหรับ |
| :--- | :--- | :--- | :--- | :--- |
| **`now`**<br>สรุปงานตอนนี้ | `สรุปงานตอนนี้`, `status snapshot`, `now summary` | `.md` เท่านั้น | `work-logs/now/YYYY-MM-DD_HHMM_<topic>.md` | อัปเดตสถานะด่วน อ่านจบใน 15–30 วินาที ก่อนส่งต่อหรือสลับงาน |
| **`daily`**<br>สรุปงานรายวัน | `สรุปงานวันนี้`, `สรุปงานรายวัน`, `daily summary` | `.md` เท่านั้น | `work-logs/daily/YYYY-MM-DD.md` | บันทึกข้อเท็จจริงรายวัน เพื่อสะสมไว้รวมยอดรายสัปดาห์และรายเดือน |
| **`weekly`**<br>สรุปงานรายสัปดาห์ | `สรุปงานสัปดาห์นี้`, `สรุปรายสัปดาห์`, `weekly report` | `.md` + **PDF (1–2 หน้า A4)** | `work-logs/weekly/YYYY-Www.md`<br>`work-logs/weekly/YYYY-Www.pdf` | รวบยอดจาก `work-logs/daily/*.md` ของสัปดาห์นั้น เพื่อรายงานความคืบหน้า |
| **`monthly`**<br>สรุปงานรายเดือน | `สรุปงานเดือนนี้`, `สรุปรายเดือน`, `monthly report` | `.md` + **PDF (1–2 หน้า A4)** | `work-logs/monthly/YYYY-MM.md`<br>`work-logs/monthly/YYYY-MM.pdf` | รวบยอดจาก `work-logs/daily/*.md` และ `weekly/*.md` เพื่อทบทวนผลงานรายเดือน / KPI |

---

## Core Principles (หลักการสำคัญ)

1. **กระชับ ตรงประเด็น (Concise & Direct):** ไม่เกริ่นนำเยิ่นเย้อ ไม่ใช้สำนวนสไตล์ AI และไม่ใช้คำสแลง อ่านแล้วเห็นทันทีว่างานใดเสร็จ งานใดติดขัด และขั้นตอนถัดไปคืออะไร
2. **ปรับภาษาตามกลุ่มผู้อ่าน (`references/writing-rules.md`):** รองรับผู้อ่าน 4 กลุ่ม (Developer, Documentation, Business/Executive, General/Customer) เลือกใช้ศัพท์เทคนิคหรือคำอธิบายภาษาไทยธรรมชาติให้เหมาะกับผู้อ่านจริง
3. **ใช้ตารางและแผนภาพแทนย่อหน้ายาว (Visual-First):** สรุปความคืบหน้าหรือการเปรียบเทียบด้วยตารางและแผนภาพ Inline `<svg>` เพื่อให้สแกนข้อมูลได้เร็ว
4. **ห้ามสร้างหรือคาดเดาข้อมูลที่ไม่มีหลักฐาน (Strict Zero Fabrication):** สรุปจากหลักฐานงานจริงเท่านั้น (ไฟล์ในเครื่อง, log, git diff, บันทึกที่ผู้ใช้ให้) หากส่วนใดไม่มีข้อมูลให้ระบุว่า `"ยังไม่พบข้อมูล"` และติดป้าย `[ข้อเสนอแนะ/สมมติฐาน]` แยกจากข้อเท็จจริงเสมอ
5. **ปลอดภัย ไม่เปิดเผยข้อมูลลับ (Strict Security):** ห้ามนำเนื้อหาจาก `.env`, API keys, access tokens, passwords, raw GUIDs หรือข้อมูลลับของลูกค้ามาใส่ในสรุป

---

## Sample PDF Output (ตัวอย่างรายงาน PDF)

ตัวอย่างไฟล์ `examples/sample-weekly-2026-W52.pdf` ที่สร้างจาก `scripts/render_pdf.py` ด้วยฟอนต์ไม่มีหัว **Noto Sans Thai** (Google Fonts) ขนาดพอดี 1 หน้า A4 พร้อมตารางสถานะและแผนภาพ Inline `<svg>`:

![ตัวอย่างรายงานรายสัปดาห์ PDF (ฟอนต์ Noto Sans Thai)](examples/sample-weekly-2026-W52-preview.png)

---

## Installation (วิธีติดตั้ง)

### วิธีที่ง่ายที่สุด: สั่งให้ AI ติดตั้งใน 1 บรรทัด

คัดลอกข้อความด้านล่างไปวางในแชตของ **Antigravity**, **Gemini CLI**, **Claude Code** หรือ **OpenAI Codex**:

```text
ติดตั้ง skill นี้จาก https://github.com/KritsadaITP/work-summary-skill ให้หน่อย แล้วสรุปวิธีใช้งานสั้นๆ ให้ด้วย
```

### ติดตั้งเองผ่าน Terminal (เลือกตามเครื่องมือที่ใช้)

สามารถติดตั้งได้ทั้งแบบ **Global** (ใช้ได้ทุกโปรเจกต์) และ **Project-level** (เฉพาะโปรเจกต์นั้น) ด้วย `git clone`

#### 1. Antigravity / Gemini CLI

- **Global (แนะนำ):** `~/.agents/skills/work-summary/`
- **Project-level:** `<project-root>/.agents/skills/work-summary/`

**macOS / Linux:**
```bash
git clone https://github.com/KritsadaITP/work-summary-skill.git ~/.agents/skills/work-summary
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/KritsadaITP/work-summary-skill.git "$HOME\.agents\skills\work-summary"
```

#### 2. Claude Code

- **Global (แนะนำ):** `~/.claude/skills/work-summary/`
- **Project-level:** `<project-root>/.claude/skills/work-summary/`

**macOS / Linux:**
```bash
git clone https://github.com/KritsadaITP/work-summary-skill.git ~/.claude/skills/work-summary
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/KritsadaITP/work-summary-skill.git "$HOME\.claude\skills\work-summary"
```

#### 3. OpenAI Codex

- **Global (แนะนำ):** `~/.codex/skills/work-summary/` (หรือ `~/.agents/skills/work-summary/`)
- **Project-level:** `<project-root>/.agents/skills/work-summary/`

**macOS / Linux:**
```bash
git clone https://github.com/KritsadaITP/work-summary-skill.git ~/.codex/skills/work-summary
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/KritsadaITP/work-summary-skill.git "$HOME\.codex\skills\work-summary"
```

#### 4. Web Chat (ChatGPT / Claude Web / Gemini Web)

สำหรับการใช้งานผ่านหน้าเว็บโดยไม่มี Agent CLI สามารถคัดลอกชุดคำสั่งสำเร็จรูปสำหรับ **ChatGPT (Custom GPT / Projects)**, **Claude (Projects)** และ **Gemini (Gems)** ได้ที่ [guides/web-chat-prompts.md](guides/web-chat-prompts.md)

---

## Quick-Start Examples (ตัวอย่างการใช้งาน)

หลังติดตั้งแล้ว สามารถพิมพ์สั่ง AI Agent ในโปรเจกต์ได้ทันที:

- **โหมด `now` (สรุปงานตอนนี้):**
  > `สรุปงานตอนนี้เพื่อส่งอัปเดตให้ทีมก่อนพักเที่ยง`
- **โหมด `daily` (สรุปงานรายวัน):**
  > `สรุปงานวันนี้จากไฟล์ที่แก้และ git diff แล้วบันทึกเป็น daily log`
- **โหมด `weekly` (สรุปงานรายสัปดาห์ + PDF):**
  > `สรุปงานสัปดาห์นี้ (2026-W52) จาก work-logs/daily และสร้าง PDF 1-2 หน้า`
- **โหมด `monthly` (สรุปงานรายเดือน + PDF):**
  > `สรุปงานประจำเดือน 2026-12 จาก daily และ weekly logs พร้อมไฟล์ PDF สำหรับส่งทบทวนผลงาน`

ดูตัวอย่างไฟล์ผลลัพธ์ (ข้อมูลสมมติ) ในโฟลเดอร์ [`examples/`](examples/):
- [sample-daily-2026-12-29.md](examples/sample-daily-2026-12-29.md)
- [sample-daily-2026-12-30.md](examples/sample-daily-2026-12-30.md)
- [sample-weekly-2026-W52.md](examples/sample-weekly-2026-W52.md)
- [sample-weekly-2026-W52.pdf](examples/sample-weekly-2026-W52.pdf)

---

## PDF Renderer CLI (`scripts/render_pdf.py`)

สคริปต์แปลง Markdown เป็น PDF ขนาด A4 (1–2 หน้า) ใช้ **Python 3 Standard Library เท่านั้น (Zero `pip install`)** จัดหน้าด้วยฟอนต์ไม่มีหัว **Noto Sans Thai** จาก Google Fonts (รองรับ fallback เป็น `Leelawadee UI` และ `Segoe UI` เมื่อไม่มีอินเทอร์เน็ต) โดยตรวจหา **Google Chrome** หรือ **Microsoft Edge** ในเครื่องและสั่งพิมพ์แบบ Headless อัตโนมัติ (หากไม่พบเบราว์เซอร์ สคริปต์จะบันทึกไฟล์ `.html` พร้อมวิธีสั่ง Print-to-PDF ให้แทน)

### คำสั่งพื้นฐาน

```bash
python scripts/render_pdf.py <input.md> --output <output.pdf>
```

### ตัวเลือกเพิ่มเติม (Optional Flags)

- `--html <output.html>` : บันทึกไฟล์ HTML ที่สร้างขึ้นไว้ตรวจสอบหรือปรับแต่งต่อ
- `--mode weekly|monthly` : กำหนดรูปแบบหัวเอกสารสำหรับรายงานรายสัปดาห์หรือรายเดือน

### ตัวอย่างการรันทดสอบ

**Windows (PowerShell):**
```powershell
$env:PYTHONIOENCODING="utf-8"; python scripts/render_pdf.py examples/sample-weekly-2026-W52.md --output examples/sample-weekly-2026-W52.pdf --mode weekly
```

**macOS / Linux:**
```bash
python3 scripts/render_pdf.py examples/sample-weekly-2026-W52.md --output examples/sample-weekly-2026-W52.pdf --mode weekly
```

---

## Repository Structure (โครงสร้างโฟลเดอร์)

```text
work-summary-skill/
├── SKILL.md                              # นิยาม Skill หลัก (YAML frontmatter + กฎและขั้นตอนทั้ง 4 โหมด)
├── README.md                             # คู่มือการใช้งานและวิธีติดตั้ง (ไฟล์นี้)
├── .gitignore                            # กันไม่ให้ commit โฟลเดอร์ work-logs/ และไฟล์ความลับ
├── templates/
│   ├── now.md                            # เทมเพลตสรุปงานตอนนี้ (.md)
│   ├── daily.md                          # เทมเพลตสรุปงานรายวัน (.md)
│   ├── weekly.md                         # เทมเพลตสรุปงานรายสัปดาห์ (.md + PDF)
│   ├── monthly.md                        # เทมเพลตสรุปงานรายเดือน (.md + PDF)
│   └── work-logs-readme.md               # เทมเพลตสารบัญและบริบทงานสำหรับ work-logs/ (เดือน -> สัปดาห์ -> วัน)
├── references/
│   └── writing-rules.md                  # กฎการเขียนตามกลุ่มผู้อ่าน 4 กลุ่ม, ภาษาไทยธรรมชาติ, Zero Fabrication และความปลอดภัย
├── scripts/
│   └── render_pdf.py                     # สคริปต์แปลง Markdown + Inline SVG เป็น A4 PDF ฟอนต์ Noto Sans Thai (Zero pip install)
├── guides/
│   └── web-chat-prompts.md               # ชุดคำสั่ง Copy-Paste สำหรับ ChatGPT, Claude Web และ Gemini Gems
└── examples/
    ├── sample-daily-2026-12-29.md        # ตัวอย่างสรุปรายวัน (ข้อมูลสมมติ)
    ├── sample-daily-2026-12-30.md        # ตัวอย่างสรุปรายวัน (ข้อมูลสมมติ)
    ├── sample-weekly-2026-W52.md         # ตัวอย่างสรุปรายสัปดาห์ พร้อมตารางและแผนภาพ SVG
    ├── sample-weekly-2026-W52.html       # ตัวอย่าง HTML ที่สร้างจาก render_pdf.py
    ├── sample-weekly-2026-W52.pdf        # ตัวอย่าง PDF ขนาด A4 (1-2 หน้า)
    └── sample-weekly-2026-W52-preview.png # ภาพตัวอย่างหน้า 1 ของรายงาน PDF
```

---

## Privacy & Git Safety

ไฟล์ `.gitignore` ตั้งค่าไม่ให้ Git ติดตามโฟลเดอร์ `work-logs/` และไฟล์ `.env*` โดยอัตโนมัติ เพื่อให้บันทึกงานส่วนตัวอยู่ในเครื่องเท่านั้นและไม่ถูกส่งขึ้น Public GitHub Repository
