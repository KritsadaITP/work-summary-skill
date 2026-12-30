---
name: work-summary
description: Summarize actual work into clear, concise, plain-language reports across 4 modes — now (สรุปงานตอนนี้ / status snapshot), daily (สรุปงานรายวัน / daily log), weekly (สรุปงานรายสัปดาห์ / weekly report + 1–2 page A4 PDF), and monthly (สรุปงานรายเดือน / monthly report + 1–2 page A4 PDF). Trigger whenever the user asks to summarize current progress, log daily work, compile a weekly or monthly work summary, or generate a PDF work report in Thai or English.
---

# Work Summary Skill (`work-summary`)

Summarize real work into concise, human-friendly reports that anyone (Team Lead, PM, stakeholders, or non-technical readers) can scan in seconds—strictly grounded in actual evidence with zero fabrication and zero secrets.

## 1. Mode Detection & Output Map

Identify the requested mode from the user's prompt. If ambiguous, ask one brief clarifying question before writing.

| Mode | Trigger Examples (TH / EN) | Inputs to Read | Output Files |
| :--- | :--- | :--- | :--- |
| **`now`** | สรุปงานตอนนี้, อัปเดตสถานะตอนนี้, status snapshot, quick update | Current session context, modified files, git diff/status, or notes provided by user | `work-logs/now/YYYY-MM-DD_HHMM_<topic>.md` (`.md` only) |
| **`daily`** | สรุปงานรายวัน, บันทึกงานวันนี้, daily log, daily summary | Today's actual work: git commits/diffs, edited files, logs, or user notes | `work-logs/daily/YYYY-MM-DD.md` (`.md` only) |
| **`weekly`** | สรุปงานรายสัปดาห์, สรุปงานวีคนี้, weekly summary, weekly report | `work-logs/daily/*.md` for the target ISO week (+ any extra files user provides) | `work-logs/weekly/YYYY-Www.md` **+** `work-logs/weekly/YYYY-Www.pdf` (1–2 A4 pages) |
| **`monthly`** | สรุปงานรายเดือน, สรุปงานเดือนนี้, monthly summary, monthly report | `work-logs/daily/*.md` and `work-logs/weekly/*.md` for the target month (+ any extra files user provides) | `work-logs/monthly/YYYY-MM.md` **+** `work-logs/monthly/YYYY-MM.pdf` (1–2 A4 pages) |

> **Filename rules:**
> - `<topic>` in `now` mode: short lowercase kebab-case slug (e.g., `checkout-bugfix`, `api-migration`).
> - `YYYY-Www` in `weekly` mode: ISO 8601 week (e.g., `2026-W52`).
> - Never overwrite an existing summary without confirming first, unless the user explicitly asks to update/regenerate that period's file.

## 2. Core Rules (Mandatory)

Read [references/writing-rules.md](references/writing-rules.md) for detailed examples and checklists. Always enforce these 5 rules:

1. **Zero Fabrication (Strict Grounding):**
   - Report ONLY what is verifiable from actual sources (files, `work-logs/daily/*.md`, `work-logs/weekly/*.md`, git history/diff, test outputs, or notes the user gave you).
   - NEVER invent metrics, percentages, dates, root causes, or completed tasks.
   - If required data is missing (e.g., missing daily logs for some days of the week), explicitly state `"ยังไม่พบข้อมูล"` (or `"Data not found"`) and list which days/sources were available.
   - Any recommendation, estimate, or hypothesis MUST be explicitly labeled `[ข้อเสนอแนะ/สมมติฐาน]` (or `[Suggestion/Assumption]` in English).

2. **Plain Human Language:**
   - Default to natural, plain Thai (switch to English if the user asks in English).
   - Write so a Team Lead, PM, or non-technical reader understands immediately. Avoid unnecessary jargon, raw stack traces, or internal code symbols unless essential—if a technical term is needed, add a short plain-language explanation.

3. **Concise & Zero Fluff:**
   - Cut filler, corporate buzzwords, and AI clichés (e.g., avoid *"โดยสรุปแล้วถือว่ามีความคืบหน้าอย่างมีนัยสำคัญ"*, *"delve into"*, *"leverage"*).
   - Lead with the bottom line, key outcome, or current status.

4. **Visuals Over Walls of Text:**
   - Prefer comparison tables, status badges (`เสร็จแล้ว`, `กำลังทำ`, `ติดปัญหา`, `รอตัดสินใจ`), and clean inline `<svg>...</svg>` flow/progress diagrams whenever prose would exceed 3–4 lines.
   - For `weekly` and `monthly` reports, keep total length calibrated to **1–2 A4 pages** when rendered to PDF.

5. **Strict Security & Privacy:**
   - NEVER read or include contents of `.env` files, API keys, access tokens, client secrets, passwords, private keys, raw GUIDs/UUIDs, internal connection strings, or confidential client credentials.
   - Mask or omit sensitive identifiers (e.g., use `[redacted]` or refer to the system by generic role).

## 3. Execution Workflow

### Step 0 — Clarify What's Missing (Only When Needed)
Do **NOT** assume every summary is for an executive (`ผู้บริหาร`). Before drafting, check whether the user's message and `work-logs/README.md` already make the context clear. If anything important is unclear, ask **at most 2–3 short, sharp questions** (skip anything already known):
1. **คนอ่าน / เป้าหมาย:** สรุปนี้เอาไว้ใช้เอง, ส่งหัวหน้า/Team Lead, ส่งต่อทีมเทคนิค, ส่งลูกค้า หรือส่งผู้บริหาร?
2. **ลักษณะงาน & ขอบเขต:** งานนี้เป็นแนวไหน (เช่น แก้ปัญหา/Incident, พัฒนาฟีเจอร์, PoC/วิจัย, ส่งมอบโครงการ, งานประจำวัน) และครอบคลุมช่วงเวลา/โปรเจกต์ไหน?
3. **จุดที่อยากเน้นหรือตัดออก:** มีอะไรที่ต้องเน้นเป็นพิเศษ (เช่น ผลลัพธ์, ปัญหาค้าง, ตัวเลข, วิธีทำ) หรือข้ามรายละเอียดส่วนไหนไหม?

*(If the prompt and workspace already give enough context, skip asking and proceed directly.)*

### Step 1 — Gather Real Evidence
- **Context first:** If `work-logs/README.md` exists, read it first to understand the project overview, current status, glossary, and existing log index before reading individual logs.
- **`now` / `daily`:** Inspect only what the user points to or what was actually done in the workspace (e.g., `git status`, `git log` for the period, changed files, or user-pasted notes). Do not inspect `.env` or secret files.
- **`weekly`:** Read all matching `work-logs/daily/YYYY-MM-DD.md` files for that ISO week (Mon–Sun) plus any user-supplied files. Note any missing days transparently.
- **`monthly`:** Read all matching `work-logs/daily/YYYY-MM-*.md` (and `work-logs/weekly/*.md` if present) for that month plus any user-supplied files. Note coverage (e.g., `อ้างอิงจากบันทึก 18 วันทำงาน`).

#### Fallback When Daily/Weekly Logs Are Missing (`weekly` / `monthly`)
- **If zero matching `work-logs/daily/*.md` (and zero `weekly/*.md` / user-supplied files) exist:** Do **NOT** generate an empty report or invent content. Stop and briefly ask the user which source(s) to use instead:
  1. Read workspace files and git history (`git log`, modified files) for that period
  2. Summarize from the current chat conversation
  3. Wait for the user to provide/paste notes, chat logs, or files
  4. Create a `daily` log first, then summarize into `weekly` / `monthly`
- **If only partial logs exist (some days missing):** Either offer to supplement the missing days from workspace files/git history/current chat, or proceed while explicitly marking missing days as `"ยังไม่พบข้อมูล"`.
- Always clearly label the actual source(s) used in the report's coverage line (`ความครอบคลุมข้อมูล`).

### Step 2 — Load the Matching Template
Read the template for the selected mode before drafting:
- `now` -> [templates/now.md](templates/now.md)
- `daily` -> [templates/daily.md](templates/daily.md)
- `weekly` -> [templates/weekly.md](templates/weekly.md)
- `monthly` -> [templates/monthly.md](templates/monthly.md)
- `work-logs/README.md` (if creating for the first time) -> [templates/work-logs-readme.md](templates/work-logs-readme.md)

### Step 3 — Draft & Save the Markdown Report
- Fill the template using only verified facts.
- Use YAML frontmatter (`title`, `subtitle`, `period`, `author`) on `weekly` and `monthly` files so the PDF renderer formats the report header cleanly.
- If a visual flow, timeline, or progress summary makes the report easier to scan, include a clean, self-contained inline `<svg viewBox="0 0 720 150" ...>...</svg>` block (readable Thai font family, high contrast, no overlapping text).
- Save the `.md` file to its target path under `work-logs/<mode>/`.
- Update `work-logs/README.md` (create from [templates/work-logs-readme.md](templates/work-logs-readme.md) if missing): refresh **Current Status** when relevant, and add/update a 1-line entry under the hierarchical **Month → Week → Day** index (plus latest `now/` link if applicable) with relative markdown links to the saved `.md` / `.pdf` files.

### Step 4 — Render PDF (`weekly` and `monthly` ONLY)
Do NOT generate PDFs for `now` or `daily` unless the user explicitly asks.

For `weekly` and `monthly`, run the bundled zero-dependency Python script (from the skill directory or using its full path):

```bash
python scripts/render_pdf.py work-logs/weekly/2026-W52.md --output work-logs/weekly/2026-W52.pdf --mode weekly
```

For `monthly`:

```bash
python scripts/render_pdf.py work-logs/monthly/2026-12.md --output work-logs/monthly/2026-12.pdf --mode monthly
```

- Optional flag: `--html <output.html>` to also keep the intermediate HTML file.
- On Windows PowerShell, set `$env:PYTHONIOENCODING="utf-8"` before running `python` if terminal encoding issues occur.
- `scripts/render_pdf.py` uses Python 3 standard library only and auto-detects headless Chrome or Edge. If no browser is installed, it saves the `.html` file and prints instructions for manual Print-to-PDF.
- After rendering, verify the PDF exists and fits cleanly within **1–2 A4 pages**. If it overflows to 3+ pages, tighten wording or table rows in the `.md` file and re-render.

### Step 5 — Report Back to the User
- Share the saved file path(s) (`.md` and, for weekly/monthly, `.pdf`).
- Give a 2–3 bullet preview of the summary tailored to the target reader/work type and call out any missing data (`ยังไม่พบข้อมูล`) or items needing user review.
