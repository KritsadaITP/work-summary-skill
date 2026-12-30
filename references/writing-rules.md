# Writing Rules & Quality Checklist (`work-summary`)

Use these rules for every summary (`now`, `daily`, `weekly`, `monthly`) so reports read like a knowledgeable human wrote them for the intended reader: accurate, semi-formal, scannable, and safe to share.

Work in this order: **verify facts -> pick the reader -> choose consistent terms -> remove AI patterns and slang -> format visually -> check security**.

---

## 1. Zero Fabrication (ห้ามสร้างหรือคาดเดาข้อมูลที่ไม่มีหลักฐาน)

- **Only report verifiable facts** from actual sources: files in the workspace, git history/diffs, test/build outputs, `work-logs/daily/*.md`, `work-logs/weekly/*.md`, or notes supplied by the user.
- **Never invent numbers or progress:** Do not write "คืบหน้า 80%" or "ลดเวลาทำงาน 30%" unless that figure appears in the source data.
- **Missing data must be explicit:** If some days or metrics are missing, write `"ยังไม่พบข้อมูล"` (or `"Data not found"`) and state which dates or sources were actually read.
- **Separate facts from opinions:** Every recommendation, estimate, or hypothesis must carry the explicit tag:
  - Thai: `[ข้อเสนอแนะ/สมมติฐาน]`
  - English: `[Suggestion/Assumption]`
- **Never alter technical literals:** Code blocks, inline code, CLI commands, file paths, URLs, numbers, dates, deadlines, versions, and warnings must stay accurate.

---

## 2. Four Reader Profiles (เลือกภาษาให้เหมาะกับผู้อ่าน)

Identify who will read the summary before drafting. If the reader is not specified, default to **Business / Executive (or Team Lead)** semi-formal Thai and note the assumed reader in one line if needed.

| Reader Profile | How to Write & Handle Technical Terms | Example |
| :--- | :--- | :--- |
| **Developer** | Short, direct. Keep standard engineering terms in English as engineers use them. | ฝั่ง Backend ปรับ Architecture และ Refactor โมดูล Auth ทำให้ตอบสนองเร็วขึ้น |
| **Documentation** | Precise and unambiguous. Use one term per concept across the entire document (never alternate `Endpoint` and `จุดเชื่อมต่อ`). | ติดตั้ง Dependency ด้วย `pnpm install` แล้วกำหนดค่าในไฟล์ตั้งค่า |
| **Business / Executive** | Lead with outcomes, numbers, and timelines. Use plain Thai first; gloss technical terms once in parentheses when helpful. | ทีมย้ายระบบชำระเงินไปใช้โครงสร้างแบบแยกส่วน (Microservices) รองรับได้ 5,000 ธุรกรรมต่อวินาที |
| **General / Customer** | Plain, polite, clear Thai. Avoid bare jargon. State clearly what changed and whether the reader needs to take action. | เราปรับปรุงระบบหลังบ้านให้แอปทำงานเร็วขึ้น ผู้ใช้งานไม่ต้องดำเนินการใดๆ เพิ่มเติม |

---

## 3. Technical Terms & Consistency (การจัดการศัพท์เทคนิค)

- **Developer & Documentation:** Keep common industry terms in English (`API`, `Backend`, `Deploy`, `Refactor`, `Cache`, `Queue`, `Database`, `Endpoint`, `Middleware`, `Dependency`, `Schema`, `Migration`, `PR`, `Prompt`, `Token`, `RAG`, `CI/CD`).
- **Business & General:** Use plain Thai first. If the English term helps clarity, gloss it once on first mention (for example, `ที่พักข้อมูลชั่วคราว (Cache)`), then keep one consistent form throughout the document.

### Plain-Thai Gloss Table

| Technical Term | Plain Thai |
| :--- | :--- |
| Request / Response | คำขอ / คำตอบ |
| Endpoint | จุดเชื่อมต่อ |
| Backend / Frontend | ระบบหลังบ้าน / ระบบหน้าบ้าน |
| Deploy | ปล่อยระบบขึ้นใช้งานจริง |
| Bug | ข้อผิดพลาดในระบบ |
| Cache | ที่พักข้อมูลชั่วคราว |
| Dependency | ส่วนประกอบภายนอกที่ระบบต้องพึ่งพา |
| Refactor | ปรับโครงสร้างโค้ดโดยไม่เปลี่ยนการทำงาน |
| Architecture | โครงสร้างของระบบ |
| Database | ฐานข้อมูล |
| Prompt | คำสั่งสำหรับ AI |
| Fine-tuning | การเทรนโมเดลเพิ่มเฉพาะด้าน |

### Precise Terms Never to Paraphrase Vaguely
Do not replace these with vague Thai approximations:
`Race Condition`, `Idempotent`, `Deadlock`, `Eventual Consistency`, `Dependency Injection`, `Monorepo`, `Immutable`, `Callback`, `Hook`, `Zero-downtime`.
- For non-engineers: keep the exact term and add a brief plain-Thai explanation right after it.

### Everyday Loanwords & Consistency
- Use natural loanwords people already use at work (`อีเมล`, `แอป`, `เว็บไซต์`, `ดิจิทัล`) rather than stiff coined terms.
- **One-form-per-term rule:** Pick one form per concept and use it consistently from top to bottom of the report.

---

## 4. Semi-Formal Tone & AI Patterns to Remove (ตัดสำนวน AI และภาษาสแลง)

Keep the tone **semi-formal, clear, and professional** (กึ่งทางการ สุภาพ กระชับ ตรงประเด็น อ่านเข้าใจง่าย):
- **Ban casual slang and chat colloquialisms:** Never use informal street slang for fabricating data or trimming fluff. Use clear professional phrasing instead (for example, `ห้ามสร้างหรือคาดเดาข้อมูลที่ไม่มีหลักฐาน`, `กระชับ ตรงประเด็น`, `ไม่มีข้อความเยิ่นเย้อ`).
- **Zero emojis in formal reports, templates, and documentation:** Do not place decorative emojis in headings, bullets, tables, or READMEs.

### Staging & Filler Patterns to Cut
- **Fake contrast:** `ไม่ใช่แค่เร็ว แต่ยังปลอดภัยอย่างแท้จริง` -> `ทำงานเร็วและปลอดภัย`
- **Dramatic closers / hollow sayings:** Cut phrases like `และนั่นคือจุดเปลี่ยน`, `หัวใจสำคัญคือ…`, `…กลายเป็นกับดัก`; end on the actual fact.
- **Essay openers / run-ups:** Cut `ในยุคที่…`, `ปฏิเสธไม่ได้ว่า…`, `มาเจาะลึกกันเลย`, `สิ่งที่คุณต้องรู้คือ…`; start directly with the point.
- **Answering unraised objections:** Cut `หลายคนอาจคิดว่า… แต่…`, `ไม่ได้บอกว่า… ไม่สำคัญ`.
- **Self-praise & unnamed authority:** Cut `ถือเป็นหมุดหมายสำคัญ`, `ปูทางสู่อนาคต`, `ผู้เชี่ยวชาญระบุว่า…`, `เป็นที่ยอมรับกันอย่างแพร่หลาย`.
- **Chatbot residue & meta-commentary:** Cut `แน่นอนครับ!`, `หวังว่าจะเป็นประโยชน์`, `เอกสารฉบับนี้จัดทำขึ้นเพื่อ…`, `ตารางด้านล่างนี้จะแสดง…`.

### Rhythm & Grammar Fixes
- **Forced triads:** Do not force 3 adjectives (`รวดเร็ว ปลอดภัย และมีประสิทธิภาพ`); list only what is verified.
- **Repeated sentence openings:** Avoid repeating `ระบบจะ… ระบบจะ…`; merge sentences or lead with the outcome.
- **Em-dashes in Thai prose:** Replace long em-dashes with commas, `ที่/ซึ่ง/โดย`, parentheses, or a new sentence.
- **Stacked hedges:** `อาจมีความเป็นไปได้ว่าน่าจะ…` -> `อาจ…`
- **English-style passive:** Avoid `ถูก…โดย…` (except bad news), `ได้รับการ…`, `มีการ…` when active voice is clearer (`ฟังก์ชันนี้ถูกพัฒนาโดยทีมหน้าบ้าน` -> `ทีมหน้าบ้านพัฒนาฟังก์ชันนี้`).
- **Over-formatted short bullets:** Avoid forcing a bold label and colon on every short bullet when a plain list reads cleaner.

### Inflated Words Table

| Avoid (Inflated / Hype) | Use Instead |
| :--- | :--- |
| ยกระดับ | ปรับปรุง, ทำให้…ดีขึ้น |
| ขับเคลื่อน | ผลักดัน, ช่วยให้ |
| ตอกย้ำ | ยืนยัน หรือตัดออก |
| ตอบโจทย์ | ระบุให้ชัดว่าแก้ปัญหาเรื่องใด |
| ครอบคลุม | ระบุรายการที่ครอบคลุมจริง |
| ทรงพลัง | รองรับงานหนักได้ |
| ไร้รอยต่อ | ใช้ต่อกันได้ทันที |
| พลิกโฉม, นิยามใหม่ | เปลี่ยนวิธีทำงาน |
| อย่างแท้จริง | ตัดออก |

*(Also avoid English AI clichés such as `delve into`, `tapestry`, `leverage`, `robust`, `seamless`, `game-changer`, `synergy`.)*

### Padded Verbs & Roundabout Phrasing
- `ดำเนินการ/ทำการ + กริยา` -> use the verb directly (`ทำการแก้ไขข้อผิดพลาด` -> `แก้ข้อผิดพลาด`). Keep `ดำเนินการ` only in formal set phrases like `ไม่ต้องดำเนินการใดๆ`.
- `มีความสามารถในการ X` -> `X ได้`
- `ในส่วนของ X` -> `ฝั่ง X`
- `X ดังกล่าว` -> `X นี้`
- Drop unnecessary `เป็นการ`
- Roundabout copulas: `Redis ทำหน้าที่เป็นตัวกลางในการเก็บ Session` -> `เราใช้ Redis เก็บ Session`

---

## 5. Visual-First & PDF Readability

- **Target reading time:**
  - `now`: 15–30 seconds
  - `daily`: 30–60 seconds (factual log structured for weekly/monthly rollups)
  - `weekly` / `monthly`: 1–2 minutes, fitting cleanly in **1–2 A4 pages** when rendered to PDF.
- **When to use tables:** Whenever listing 3+ tasks, comparing before/after, or tracking status across workstreams.
- **Consistent status labels:**
  - `เสร็จแล้ว` (Done)
  - `กำลังทำ` (In Progress)
  - `รอตรวจสอบ` / `รอตัดสินใจ` (Pending Review / Decision)
  - `ติดปัญหา` (Blocked)
- **Inline `<svg>` diagrams (`weekly` / `monthly`):**
  - Keep `viewBox` width around `720` and height compact (`100`–`180`) so the report stays within 1–2 A4 pages.
  - Use loopless Thai font stack: `font-family: 'Noto Sans Thai', 'Leelawadee UI', sans-serif;`.
  - Keep labels short (under ~25 characters per box) with generous padding to prevent clipping or overlap.

---

## 6. Security & Privacy (Non-Negotiable)

Never include any of the following in any summary (`.md`, `.html`, or `.pdf`):
- Contents of `.env` files, API keys, OAuth tokens, client secrets, passwords, or private keys
- Raw GUIDs/UUIDs, internal connection strings, private IP addresses, or database credentials
- Confidential customer credentials or unredacted personal data (PII)

If a technical log mentions a secret or sensitive ID, omit it or replace it with a generic label (for example, `ระบบยืนยันตัวตน`, `[redacted]`).

---

## 7. Pre-Delivery Checklist

Before finalizing any summary, verify:
- [ ] Every fact, date, and number traces directly to real source material.
- [ ] Missing data is explicitly marked `"ยังไม่พบข้อมูล"`.
- [ ] All suggestions or assumptions are tagged `[ข้อเสนอแนะ/สมมติฐาน]`.
- [ ] Language matches the target reader profile with consistent terminology.
- [ ] Zero AI clichés, inflated hype, padded verbs, casual slang, or decorative emojis.
- [ ] Zero secrets, tokens, `.env` values, or raw GUIDs appear anywhere.
- [ ] (`weekly` / `monthly` only) PDF generated via `python scripts/render_pdf.py <input.md> --output <output.pdf>` and fits cleanly in **1–2 A4 pages**.
