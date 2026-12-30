# Writing Rules & Quality Checklist (`work-summary`)

Use these rules for every summary (`now`, `daily`, `weekly`, `monthly`) so reports stay trustworthy, scannable, and safe to share.

---

## 1. Zero Fabrication (Strict Grounding)

- **Only report verifiable facts** from actual sources: files in the workspace, git history/diffs, test/build outputs, `work-logs/daily/*.md`, `work-logs/weekly/*.md`, or notes supplied by the user.
- **Never invent numbers or progress:** Do not write "คืบหน้า 80%" or "ลดเวลาทำงาน 30%" unless that figure exists in the source data.
- **Missing data must be explicit:** If some days or metrics are missing, write `"ยังไม่พบข้อมูล"` (or `"Data not found"`) and note which dates/sources were actually read.
- **Separate facts from opinions:** Every recommendation, forecast, or assumption must carry the explicit tag:
  - Thai: `[ข้อเสนอแนะ/สมมติฐาน]`
  - English: `[Suggestion/Assumption]`

---

## 2. Plain Human Language (ภาษาคนธรรมดา)

Write for a mixed audience (Team Lead, PM, business stakeholders, engineers). Avoid unnecessary jargon and translate technical actions into plain outcomes.

| Avoid (Technical Jargon / Fluff) | Prefer (Plain Human Language) |
| :--- | :--- |
| ทำการ refactor middleware เพื่อ optimize latency ของ endpoint | ปรับปรุงระบบหลังบ้านให้หน้าเว็บโหลดข้อมูลเร็วขึ้น |
| โดยสรุปแล้วทีมมีความคืบหน้าอย่างมีนัยสำคัญในทุกมิติ | สัปดาห์นี้ส่งมอบงานหลักเสร็จ 3 จาก 4 รายการ |
| แก้ไข race condition ใน async state hydration | แก้บั๊กหน้าจอแสดงข้อมูลซ้ำเมื่อกดปุ่มติดกันเร็วๆ |
| ดำเนินการ mitigate risk และ align stakeholders | นัดคุยกับทีมที่เกี่ยวข้องเพื่อตกลงแผนสำรองแล้ว |

### Words & Clichés to Ban
- Thai fillers: *"อย่างมีนัยสำคัญ"*, *"ในภาพรวมถือว่าเป็นไปในทิศทางที่ดี"*, *"ดำเนินการเรียบร้อยสมบูรณ์แบบ"*, *"ก้าวกระโดด"* (unless backed by real numbers)
- English AI clichés: *"delve into"*, *"tapestry"*, *"leverage"*, *"robust"*, *"seamless"*, *"game-changer"*, *"synergy"*

---

## 3. Visual-First & Scannable Structure

- **Target reading time:**
  - `now`: 15–30 seconds
  - `daily`: 30–60 seconds (factual log optimized for weekly/monthly rollups)
  - `weekly` / `monthly`: 1–2 minutes, fitting cleanly in **1–2 A4 pages** when rendered to PDF.
- **When to use tables:** Whenever listing 3+ tasks, comparing before/after, or showing status across workstreams.
- **Consistent status labels:**
  - `เสร็จแล้ว` (Done)
  - `กำลังทำ` (In Progress)
  - `รอตรวจสอบ` / `รอตัดสินใจ` (Pending Review / Decision)
  - `ติดปัญหา` (Blocked)
- **When to use inline `<svg>`:** Use a simple, clean inline `<svg>` diagram in `weekly` or `monthly` reports to visualize workflow stages, status counts, or weekly milestones.
  - Keep `viewBox` width around `720` and height compact (`100`–`180`) so it fits cleanly on A4 without pushing content to page 3.
  - Use Thai-safe fonts: `font-family: 'Kanit', 'Noto Sans Thai', 'Leelawadee UI', 'Tahoma', sans-serif;`.
  - Use generous padding and short labels (under ~25 characters per box) to prevent text clipping or overlap.

---

## 4. Security & Privacy (Non-Negotiable)

Never include any of the following in any summary (`.md`, `.html`, or `.pdf`):
- Contents of `.env` files, API keys, OAuth tokens, client secrets, passwords, or private keys
- Raw GUIDs/UUIDs, internal connection strings, private IP addresses, or database credentials
- Confidential customer credentials or unredacted personal data (PII)

If a technical log mentions a secret or sensitive ID, omit it or replace it with a generic label (e.g., `ระบบยืนยันตัวตน`, `[redacted]`).

---

## 5. Pre-Delivery Checklist

Before finalizing any summary, verify:
- [ ] Every fact, date, and number traces directly to real source material.
- [ ] Missing data is explicitly marked `"ยังไม่พบข้อมูล"`.
- [ ] All suggestions/assumptions are tagged `[ข้อเสนอแนะ/สมมติฐาน]`.
- [ ] A non-technical Team Lead or PM can understand every bullet on first read.
- [ ] Zero secrets, tokens, `.env` values, or raw GUIDs appear anywhere.
- [ ] (`weekly` / `monthly` only) PDF generated via `python scripts/render_pdf.py <input.md> --output <output.pdf>` and fits cleanly in **1–2 A4 pages**.
