# Work Summary Skill (`work-summary`)

Cross-AI Agent Skill สำหรับสรุปงานแบบ **กระชับ อ่านง่าย ตรงประเด็น และอิงจากงานจริง 100%** รองรับทั้ง **Antigravity / Gemini CLI**, **Claude Code**, **OpenAI Codex** และ **Web Chat (ChatGPT / Claude / Gemini Web)**

เปลี่ยนงานที่ทำจริงในแต่ละวัน (ไฟล์ที่แก้, git diff, โน้ตประชุม, log งาน) ให้กลายเป็นสรุปที่ **ใครอ่านก็เข้าใจทันที** — โดยถามบริบทที่จำเป็นแบบเข้าประเด็น (คนอ่าน, ลักษณะงาน, ขอบเขตที่ต้องเน้น — ไม่ได้เหมารวมว่าต้องส่งผู้บริหารเสมอไป) — พร้อมแปลงสรุปรายสัปดาห์/รายเดือนเป็น **PDF ขนาด A4 1–2 หน้า** โดยไม่ต้องลงไลบรารีเพิ่ม

---

## 4 Summary Modes (4 โหมดสรุปงาน)

| โหมด (Mode) | ตัวอย่างคำสั่งเรียกใช้ | Output ที่ได้ | ปลายทางไฟล์ | เหมาะสำหรับ |
| :--- | :--- | :--- | :--- | :--- |
| **`now`**<br>สรุปงานตอนนี้ | `สรุปงานตอนนี้`, `status snapshot`, `now summary` | `.md` เท่านั้น | `work-logs/now/YYYY-MM-DD_HHMM_<topic>.md` | อัปเดตสถานะด่วน อ่านจบใน 15–30 วินาที ก่อนส่งต่อหรือสลับงาน |
| **`daily`**<br>สรุปงานรายวัน | `สรุปงานวันนี้`, `สรุปงานรายวัน`, `daily summary` | `.md` เท่านั้น | `work-logs/daily/YYYY-MM-DD.md` | บันทึกข้อเท็จจริงรายวัน เพื่อสะสมไว้รวมยอดรายสัปดาห์/รายเดือน |
| **`weekly`**<br>สรุปงานรายสัปดาห์ | `สรุปงานสัปดาห์นี้`, `สรุปรายสัปดาห์`, `weekly report` | `.md` + **PDF (1–2 หน้า A4)** | `work-logs/weekly/YYYY-Www.md`<br>`work-logs/weekly/YYYY-Www.pdf` | รวบยอดจาก `work-logs/daily/*.md` ของสัปดาห์นั้น ส่งรายงานประจำสัปดาห์ |
| **`monthly`**<br>สรุปงานรายเดือน | `สรุปงานเดือนนี้`, `สรุปรายเดือน`, `monthly report` | `.md` + **PDF (1–2 หน้า A4)** | `work-logs/monthly/YYYY-MM.md`<br>`work-logs/monthly/YYYY-MM.pdf` | รวบยอดจาก `work-logs/daily/*.md` (และ `weekly/*.md`) เพื่อรีวิวผลงานรายเดือน / KPI |

---

## Core Principles (หลักการสำคัญของ Skill นี้)

1. **กระชับ ตรงประเด็น (Concise & Zero Fluff):** ไม่มีน้ำ ไม่มีคำเกริ่นสไตล์ AI อ่านแล้วรู้ทันทีว่าเสร็จอะไร ติดอะไร และก้าวต่อไปคืออะไร
2. **ภาษาคนทั่วไปอ่านง่าย (Plain Human Language):** เขียนภาษาไทยธรรมชาติ (หรือภาษาอังกฤษหากผู้ใช้สั่ง) หลีกเลี่ยงศัพท์เทคนิคเกินจำเป็น เพื่อให้ทั้งสายเทคและ Non-Tech (Team Lead / PM / ผู้บริหาร) อ่านเข้าใจตรงกัน
3. **ใช้ภาพและตารางแทนข้อความยาว (Visual-First):** เมื่ออธิบายขั้นตอน ความคืบหน้า หรือการเปรียบเทียบ ให้ใช้ตารางสรุปหรือแผนภาพ Inline `<svg>` แทนการเขียนย่อหน้ายาวๆ
4. **ห้ามมโนข้อมูลเด็ดขาด (Strict Zero Fabrication):** สรุปจากหลักฐานงานจริงเท่านั้น (ไฟล์ในเครื่อง, log, git diff, โน้ตที่ผู้ใช้ให้) หากไม่มีข้อมูลให้ระบุชัดเจนว่า `"ยังไม่พบข้อมูล"` และหากมีความเห็นหรือคำแนะนำต้องติดป้าย `[ข้อเสนอแนะ/สมมติฐาน]` แยกจากข้อเท็จจริงเสมอ
5. **ปลอดภัย ไม่หลุดความลับ (Strict Security):** ห้ามนำเนื้อหาจาก `.env`, API keys, access tokens, passwords, raw GUIDs หรือข้อมูลลับลูกค้ามาใส่ในสรุปเด็ดขาด

---

## Installation (วิธีติดตั้ง)

### วิธีที่ง่ายที่สุด: สั่ง AI ติดตั้งให้ (1 บรรทัดจบ)

ก๊อปข้อความนี้ไปวางในแชทของ **Antigravity**, **Gemini CLI**, **Claude Code** หรือ **OpenAI Codex** ได้เลย:

```text
ติดตั้ง skill นี้จาก https://github.com/KritsadaITP/work-summary-skill ให้หน่อย แล้วสรุปวิธีใช้งานสั้นๆ ให้ด้วย
```

### ติดตั้งเองผ่าน Terminal (เลือกตาม AI ที่ใช้)

คุณสามารถติดตั้ง Skill นี้ได้ทั้งแบบ **Global** (ใช้ได้ทุกโปรเจกต์) หรือ **Project-level** (เฉพาะโปรเจกต์นั้น) โดยใช้ `git clone`

### 1. Antigravity / Gemini CLI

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

### 2. Claude Code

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

### 3. OpenAI Codex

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

### 4. Web Chat (ChatGPT / Claude Web / Gemini Web)

หากใช้งานผ่านหน้าเว็บโดยไม่มี Agent CLI สามารถคัดลอกชุดคำสั่งสำเร็จรูปไปวางใน **ChatGPT (Custom GPT / Projects)**, **Claude (Projects)** หรือ **Gemini (Gems)** ได้ทันทีที่:

👉 **[guides/web-chat-prompts.md](guides/web-chat-prompts.md)**

---

## Quick-Start Examples (ตัวอย่างการใช้งาน)

เมื่อติดตั้งแล้ว เพียงพิมพ์สั่ง AI Agent ในโปรเจกต์ของคุณ:

- **โหมด `now` (สรุปงานตอนนี้):**
  > `สรุปงานตอนนี้ให้หน่อย เอาไว้ส่งอัปเดตให้ทีมก่อนพักเที่ยง`
- **โหมด `daily` (สรุปงานรายวัน):**
  > `สรุปงานวันนี้จากไฟล์ที่แก้และ git diff แล้วบันทึกเป็น daily log`
- **โหมด `weekly` (สรุปงานรายสัปดาห์ + PDF):**
  > `สรุปงานสัปดาห์นี้ (2026-W52) จาก work-logs/daily และสร้าง PDF 1-2 หน้าให้ด้วย`
- **โหมด `monthly` (สรุปงานรายเดือน + PDF):**
  > `สรุปงานประจำเดือน 2026-12 จาก daily และ weekly logs พร้อมไฟล์ PDF สำหรับส่งรีวิว`

ดูตัวอย่างไฟล์ผลลัพธ์จริง (ข้อมูลสมมติ) ได้ในโฟลเดอร์ [`examples/`](examples/):
- [sample-daily-2026-12-29.md](examples/sample-daily-2026-12-29.md)
- [sample-daily-2026-12-30.md](examples/sample-daily-2026-12-30.md)
- [sample-weekly-2026-W52.md](examples/sample-weekly-2026-W52.md)
- [sample-weekly-2026-W52.pdf](examples/sample-weekly-2026-W52.pdf)

---

## PDF Renderer CLI (`scripts/render_pdf.py`)

สคริปต์แปลง Markdown เป็น PDF ขนาด A4 (1–2 หน้า) ใช้ **Python 3 Standard Library เท่านั้น (Zero `pip install`)** โดยจะตรวจหา **Google Chrome** หรือ **Microsoft Edge** ในเครื่องและสั่งพิมพ์แบบ Headless อัตโนมัติ (หากไม่พบเบราว์เซอร์ สคริปต์จะสร้างไฟล์ `.html` พร้อมวิธีสั่ง Print-to-PDF ให้แทน)

### คำสั่งพื้นฐาน

```bash
python scripts/render_pdf.py <input.md> --output <output.pdf>
```

### ตัวเลือกเพิ่มเติม (Optional Flags)

- `--html <output.html>` — บันทึกไฟล์ HTML ที่สร้างขึ้นไว้ดูหรือปรับแต่งต่อ
- `--mode weekly|monthly` — ปรับสไตล์หัวเอกสารให้เหมาะกับรายงานรายสัปดาห์หรือรายเดือน

### ตัวอย่างการรันทดสอบ

**Windows (PowerShell):**
```powershell
$env:PYTHONIOENCODING="utf-8"; python scripts/render_pdf.py examples/sample-weekly-2026-W52.md --output examples/sample-weekly-2026-W52.pdf
```

**macOS / Linux:**
```bash
python3 scripts/render_pdf.py examples/sample-weekly-2026-W52.md --output examples/sample-weekly-2026-W52.pdf
```

---

## Repository Structure (โครงสร้างโฟลเดอร์)

```text
work-summary-skill/
├── SKILL.md                          # นิยาม Skill หลัก (YAML frontmatter + กฎและขั้นตอนทั้ง 4 โหมด)
├── README.md                         # คู่มือการใช้งานและวิธีติดตั้ง (ไฟล์นี้)
├── .gitignore                        # กันไม่ให้เผลอ commit โฟลเดอร์ work-logs/ และไฟล์ความลับ
├── templates/
│   ├── now.md                        # เทมเพลตสรุปงานตอนนี้ (.md)
│   ├── daily.md                      # เทมเพลตสรุปงานรายวัน (.md)
│   ├── weekly.md                     # เทมเพลตสรุปงานรายสัปดาห์ (.md + PDF)
│   ├── monthly.md                    # เทมเพลตสรุปงานรายเดือน (.md + PDF)
│   └── work-logs-readme.md           # เทมเพลต README/สารบัญรวมบริบทสำหรับ work-logs/ (เดือน → สัปดาห์ → วัน)
├── references/
│   └── writing-rules.md              # กฎการเขียนภาษาคนทั่วไป, การใช้ภาพ/ตาราง, Zero Fabrication และความปลอดภัย
├── scripts/
│   └── render_pdf.py                 # สคริปต์แปลง Markdown + Inline SVG เป็น A4 PDF (Zero pip install)
├── guides/
│   └── web-chat-prompts.md           # ชุดคำสั่ง Copy-Paste สำหรับ ChatGPT, Claude Web และ Gemini Gems
└── examples/
    ├── sample-daily-2026-12-29.md    # ตัวอย่างสรุปรายวัน (ข้อมูลสมมติ)
    ├── sample-daily-2026-12-30.md    # ตัวอย่างสรุปรายวัน (ข้อมูลสมมติ)
    ├── sample-weekly-2026-W52.md     # ตัวอย่างสรุปรายสัปดาห์ พร้อมตารางและแผนภาพ SVG
    ├── sample-weekly-2026-W52.html   # ตัวอย่าง HTML ที่สร้างจาก render_pdf.py
    └── sample-weekly-2026-W52.pdf    # ตัวอย่าง PDF ขนาด A4 (1–2 หน้า)
```

---

## Privacy & Git Safety

ไฟล์ `.gitignore` ของโปรเจกต์นี้ตั้งค่าไม่ให้ติดตามโฟลเดอร์ `work-logs/` และไฟล์ `.env*` โดยอัตโนมัติ เพื่อให้บันทึกงานส่วนตัวของคุณอยู่ในเครื่องเท่านั้น ไม่เผลอ push ขึ้น Public GitHub Repository
