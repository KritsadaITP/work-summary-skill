---
name: work-summary
description: Summarize actual work into clear, concise, plain-language reports across 4 modes — now (สรุปงานตอนนี้ / status snapshot), daily (สรุปงานรายวัน / daily log), weekly (สรุปงานรายสัปดาห์ / weekly report + 1–2 page A4 PDF), and monthly (สรุปงานรายเดือน / monthly report + 1–2 page A4 PDF). Trigger whenever the user asks to summarize current progress, log daily work, compile a weekly or monthly work summary, or generate a PDF work report in Thai or English.
---

# Work Summary Skill (`work-summary`)

Summarize real work into concise, semi-formal, human-friendly reports tailored to the reader (Team Lead, PM, Executive, Developer, or General audience), strictly grounded in actual evidence with zero fabrication and zero secrets.

## 1. Mode Detection & Output Map

Identify the requested mode from the user's prompt. If ambiguous, ask one brief clarifying question before writing.

| Mode | Trigger Examples (TH / EN) | Inputs to Read | Output Files |
| :--- | :--- | :--- | :--- |
| **`now`** | สรุปงานตอนนี้, อัปเดตสถานะตอนนี้, status snapshot, quick update | Current session context, modified files, git diff/status, or notes provided by user | `work-logs/now/YYYY-MM-DD_HHMM_<topic>.md` (`.md` only) |
| **`daily`** | สรุปงานรายวัน, บันทึกงานวันนี้, daily log, daily summary | Today's actual work: git commits/diffs, edited files, logs, or user notes | `work-logs/daily/YYYY-MM-DD.md` (`.md` only) |
| **`weekly`** | สรุปงานรายสัปดาห์, สรุปงานวีคนี้, weekly summary, weekly report | `work-logs/daily/*.md` for the target ISO week (+ any extra files user provides) | `work-logs/weekly/YYYY-Www.md` **+** `work-logs/weekly/YYYY-Www.pdf` (1–2 A4 pages) |
| **`monthly`** | สรุปงานรายเดือน, สรุปงานเดือนนี้, monthly summary, monthly report | `work-logs/daily/*.md` and `work-logs/weekly/*.md` for the target month (+ any extra files user provides) | `work-logs/monthly/YYYY-MM.md` **+** `work-logs/monthly/YYYY-MM.pdf` (1–2 A4 pages) |

> **Filename rules:**
> - `<topic>` in `now` mode: short lowercase kebab-case slug (for example, `checkout-bugfix`, `api-migration`).
> - `YYYY-Www` in `weekly` mode: ISO 8601 week (for example, `2026-W52`).
> - Never overwrite an existing summary without confirming first, unless the user explicitly asks to update or regenerate that period's file.

## 2. Core Rules (Mandatory)

Read [references/writing-rules.md](references/writing-rules.md) before drafting. Always enforce these 5 rules:

1. **Zero Fabrication (ห้ามสร้างหรือคาดเดาข้อมูลที่ไม่มีหลักฐาน):**
   - Report ONLY what is verifiable from actual sources (files, `work-logs/daily/*.md`, `work-logs/weekly/*.md`, git history/diff, test outputs, or notes the user gave you).
   - NEVER invent metrics, percentages, dates, root causes, or completed tasks.
   - If required data is missing (for example, missing daily logs for some days of the week), explicitly state `"ยังไม่พบข้อมูล"` (or `"Data not found"`) and list which days or sources were available.
   - Any recommendation, estimate, or hypothesis MUST be explicitly labeled `[ข้อเสนอแนะ/สมมติฐาน]` (or `[Suggestion/Assumption]` in English).

2. **Reader-Tailored Natural Thai (เลือกภาษาให้เหมาะกับผู้อ่าน):**
   - Match the target reader profile defined in [references/writing-rules.md](references/writing-rules.md) (`Developer`, `Documentation`, `Business / Executive`, or `General / Customer`). Default to semi-formal Business / Team Lead Thai (or English if the user asks in English).
   - For non-technical readers, use plain Thai first and gloss technical terms once in parentheses when helpful. Keep one consistent form per term across the whole report.

3. **Semi-Formal, Concise & Zero AI Patterns (กระชับ ตรงประเด็น):**
   - Lead with the bottom line, key outcome, or current status.
   - Remove AI staging, inflated hype words, padded verbs, em-dashes in Thai prose, casual slang, and decorative emojis (see full banlist in [references/writing-rules.md](references/writing-rules.md)).

4. **Visuals Over Walls of Text:**
   - Prefer comparison tables, consistent status labels (`เสร็จแล้ว`, `กำลังทำ`, `รอตรวจสอบ`, `รอตัดสินใจ`, `ติดปัญหา`), and clean inline `<svg>...</svg>` flow or progress diagrams whenever prose would exceed 3–4 lines.
   - For `weekly` and `monthly` reports, keep total length calibrated to **1–2 A4 pages** when rendered to PDF.

5. **Strict Security & Privacy:**
   - NEVER read or include contents of `.env` files, API keys, access tokens, client secrets, passwords, private keys, raw GUIDs/UUIDs, internal connection strings, or confidential client credentials.
   - Mask or omit sensitive identifiers (for example, use `[redacted]` or refer to the system by generic role).

## 3. Execution Workflow

### Step 1: Gather Real Evidence
- **`now` / `daily`:** Inspect only what the user points to or what was actually done in the workspace (git status/log for the period, changed files, or user-pasted notes). Do not inspect `.env` or secret files.
- **`weekly`:** Read all matching `work-logs/daily/YYYY-MM-DD.md` files for that ISO week (Mon–Sun) plus any user-supplied files. Note any missing days transparently.
- **`monthly`:** Read all matching `work-logs/daily/YYYY-MM-*.md` (and `work-logs/weekly/*.md` if present) for that month plus any user-supplied files. Note coverage (for example, `อ้างอิงจากบันทึก 18 วันทำงาน`).

### Step 2: Load the Matching Template & Writing Rules
Read [references/writing-rules.md](references/writing-rules.md) and the template for the selected mode before drafting:
- `now` -> [templates/now.md](templates/now.md)
- `daily` -> [templates/daily.md](templates/daily.md)
- `weekly` -> [templates/weekly.md](templates/weekly.md)
- `monthly` -> [templates/monthly.md](templates/monthly.md)

### Step 3: Draft & Save the Markdown Report
- Fill the template using only verified facts and reader-appropriate natural Thai (or English if requested).
- Use YAML frontmatter (`title`, `subtitle`, `period`, `author`) on `weekly` and `monthly` files so the PDF renderer formats the report header cleanly.
- If a visual flow, timeline, or progress summary makes the report easier to scan, include a clean, self-contained inline `<svg viewBox="0 0 720 150" ...>...</svg>` block using `'Noto Sans Thai', 'Leelawadee UI', sans-serif` (loopless Thai typography, high contrast, no overlapping text).
- Save the `.md` file to its target path under `work-logs/<mode>/`.

### Step 4: Render PDF (`weekly` and `monthly` ONLY)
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
- `scripts/render_pdf.py` uses Python 3 standard library only, styles PDFs with Google Fonts **Noto Sans Thai** (ฟอนต์ไม่มีหัว), and auto-detects headless Chrome or Edge. If no browser is installed, it saves the `.html` file and prints instructions for manual Print-to-PDF.
- After rendering, verify the PDF exists and fits cleanly within **1–2 A4 pages**. If it overflows to 3+ pages, tighten wording or table rows in the `.md` file and re-render.

### Step 5: Report Back to the User
- Share the saved file path(s) (`.md` and, for weekly/monthly, `.pdf`).
- Give a 2–3 bullet executive preview of the summary and call out any missing data (`ยังไม่พบข้อมูล`) or items needing user review.
