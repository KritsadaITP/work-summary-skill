#!/usr/bin/env python3
"""
render_pdf.py — Zero-dependency Markdown-to-A4-PDF renderer for Work Summary Skill.

Converts a Markdown summary (with optional YAML frontmatter, tables, callouts,
and raw inline <svg> diagrams) into clean executive A4 HTML and renders it to
PDF via headless Chrome or Microsoft Edge.

Usage:
    python scripts/render_pdf.py <input.md> --output <output.pdf>
    python scripts/render_pdf.py <input.md> -o <output.pdf> --html <output.html> --mode weekly
"""

from __future__ import annotations

import argparse
import html
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Console encoding safety (Windows PowerShell 5.1 friendly)
# ---------------------------------------------------------------------------
def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


# ---------------------------------------------------------------------------
# YAML Frontmatter Parser (minimal, stdlib-only)
# ---------------------------------------------------------------------------
def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Extract simple key: value YAML frontmatter if present at top of file."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if not text.startswith("---\n"):
        return {}, text

    end_idx = text.find("\n---", 4)
    if end_idx == -1:
        return {}, text

    raw_yaml = text[4:end_idx]
    rest = text[end_idx + 4 :]
    if rest.startswith("\n"):
        rest = rest[1:]

    meta: Dict[str, str] = {}
    for line in raw_yaml.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, val = stripped.split(":", 1)
        key = key.strip().lower()
        val = val.strip()
        if len(val) >= 2 and ((val[0] == val[-1] == '"') or (val[0] == val[-1] == "'")):
            val = val[1:-1]
        meta[key] = val
    return meta, rest


# ---------------------------------------------------------------------------
# Markdown -> HTML Converter (stdlib-only, preserves inline <svg> blocks)
# ---------------------------------------------------------------------------
_SVG_PATTERN = re.compile(r"<svg\b[^>]*>.*?</svg>", re.IGNORECASE | re.DOTALL)
_CODE_FENCE_RE = re.compile(r"^```([a-zA-Z0-9_-]*)\s*$")
_HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
_HR_RE = re.compile(r"^\s*(?:---+|\*\*\*+|___+)\s*$")
_UL_RE = re.compile(r"^(\s*)[-*+]\s+(.*)$")
_OL_RE = re.compile(r"^(\s*)\d+\.\s+(.*)$")
_TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$")


def _safe_url(url: str) -> str:
    cleaned = url.strip()
    lower = cleaned.lower()
    if lower.startswith(("http://", "https://", "mailto:", "#", "/")):
        return html.escape(cleaned, quote=True)
    if ":" not in cleaned:
        return html.escape(cleaned, quote=True)
    return "#"


def render_inline(text: str) -> str:
    """Render inline markdown (code, bold, italic, strike, links, assumption tags)."""
    placeholders: List[str] = []

    def _stash(fragment: str) -> str:
        idx = len(placeholders)
        placeholders.append(fragment)
        return f"\x00INL{idx}\x00"

    # Preserve inline <br> / <br/> tags commonly used in markdown tables
    text = re.sub(r"<br\s*/?>", lambda _: _stash("<br>"), text, flags=re.IGNORECASE)

    # Protect inline code spans first
    def _code_repl(match: re.Match[str]) -> str:
        return _stash(f"<code>{html.escape(match.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", _code_repl, text)

    # Escape remaining raw HTML
    text = html.escape(text)

    # Markdown links [label](url)
    def _link_repl(match: re.Match[str]) -> str:
        label = match.group(1)
        url = _safe_url(html.unescape(match.group(2)))
        return f'<a href="{url}">{label}</a>'

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_repl, text)

    # Highlight explicit assumption/suggestion tags per Zero-Fabrication rules
    text = re.sub(
        r"(\[(?:ข้อเสนอแนะ/สมมติฐาน|ข้อเสนอแนะ|สมมติฐาน|Assumption|Suggestion)\])",
        r'<span class="tag-note">\1</span>',
        text,
    )

    # Bold, strikethrough, italic
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)

    # Restore stashed fragments
    for idx, fragment in enumerate(placeholders):
        text = text.replace(f"\x00INL{idx}\x00", fragment)

    return text


def _split_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _parse_alignments(sep_line: str, count: int) -> List[str]:
    parts = _split_table_row(sep_line)
    aligns: List[str] = []
    for i in range(count):
        token = parts[i].strip() if i < len(parts) else "---"
        if token.startswith(":") and token.endswith(":"):
            aligns.append("center")
        elif token.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def _maybe_status_badge(raw_cell: str) -> Optional[str]:
    """Wrap short status cells in clean color-coded pill badges."""
    clean = re.sub(r"[*_`]", "", raw_cell).strip()
    if not clean or len(clean) > 34:
        return None

    lower = clean.lower()
    done_keys = ("เสร็จ", "สำเร็จ", "ผ่าน", "done", "completed", "on track", "resolved", "✅", "🟢")
    prog_keys = ("กำลังทำ", "ดำเนินการ", "รอตรวจ", "in progress", "wip", "review", "🔄", "🟡", "🔵")
    risk_keys = ("ติดปัญหา", "เสี่ยง", "ล่าช้า", "blocked", "at risk", "delayed", "fail", "🔴", "⚠️", "❌")
    plan_keys = ("รอเริ่ม", "แผนถัดไป", "ยังไม่เริ่ม", "ยังไม่พบข้อมูล", "planned", "pending", "todo", "⏳", "⚪")

    css_class = None
    if any(k in lower for k in risk_keys):
        css_class = "badge-risk"
    elif any(k in lower for k in done_keys):
        css_class = "badge-done"
    elif any(k in lower for k in prog_keys):
        css_class = "badge-progress"
    elif any(k in lower for k in plan_keys):
        css_class = "badge-planned"

    if css_class:
        return f'<span class="badge {css_class}">{render_inline(raw_cell)}</span>'
    return None


def _render_table(header_line: str, sep_line: str, body_lines: List[str]) -> str:
    headers = _split_table_row(header_line)
    aligns = _parse_alignments(sep_line, len(headers))

    out = ['<div class="table-wrap"><table><thead><tr>']
    for idx, col in enumerate(headers):
        align = aligns[idx]
        out.append(f'<th style="text-align:{align}">{render_inline(col)}</th>')
    out.append("</tr></thead><tbody>")

    for row_line in body_lines:
        cells = _split_table_row(row_line)
        out.append("<tr>")
        for idx in range(len(headers)):
            cell_raw = cells[idx] if idx < len(cells) else ""
            align = aligns[idx]
            badge = _maybe_status_badge(cell_raw)
            content = badge if badge is not None else render_inline(cell_raw)
            out.append(f'<td style="text-align:{align}">{content}</td>')
        out.append("</tr>")

    out.append("</tbody></table></div>")
    return "".join(out)


def _render_blockquote(lines: List[str]) -> str:
    if not lines:
        return ""
    first = lines[0].strip()
    callout_match = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", first, re.IGNORECASE)
    if callout_match:
        kind = callout_match.group(1).lower()
        title_extra = callout_match.group(2).strip()
        titles = {
            "note": "หมายเหตุ",
            "tip": "ข้อแนะนำ",
            "important": "สรุปสำคัญ",
            "warning": "ข้อควรระวัง",
            "caution": "ความเสี่ยงสำคัญ",
        }
        label = title_extra or titles.get(kind, kind.upper())
        body_lines = lines[1:]
        body_html = "<br>".join(render_inline(l) for l in body_lines if l.strip())
        return (
            f'<div class="callout callout-{kind}">'
            f'<div class="callout-title">{html.escape(label)}</div>'
            f'<div class="callout-body">{body_html}</div>'
            f"</div>"
        )

    paragraphs: List[str] = []
    buf: List[str] = []
    for line in lines:
        if not line.strip():
            if buf:
                paragraphs.append("<p>" + "<br>".join(render_inline(x) for x in buf) + "</p>")
                buf = []
        else:
            buf.append(line)
    if buf:
        paragraphs.append("<p>" + "<br>".join(render_inline(x) for x in buf) + "</p>")
    return f"<blockquote>{''.join(paragraphs)}</blockquote>"


def _render_list_item(text: str) -> str:
    task_match = re.match(r"^\[([ xX])\]\s+(.*)$", text)
    if task_match:
        checked = task_match.group(1).lower() == "x"
        mark = '<span class="chk chk-done">&#10003;</span>' if checked else '<span class="chk chk-open"></span>'
        return f"{mark}{render_inline(task_match.group(2))}"
    return render_inline(text)


def markdown_to_html(md_text: str, extract_first_h1: bool = True) -> Tuple[str, Optional[str]]:
    """Convert Markdown body to HTML while preserving raw inline <svg> blocks."""
    # 1. Stash raw <svg>...</svg> blocks untouched
    svg_blocks: List[str] = []

    def _stash_svg(match: re.Match[str]) -> str:
        idx = len(svg_blocks)
        svg_blocks.append(match.group(0))
        return f"\n\n@@SVG_BLOCK_{idx}@@\n\n"

    processed = _SVG_PATTERN.sub(_stash_svg, md_text)
    lines = processed.splitlines()

    html_parts: List[str] = []
    first_h1: Optional[str] = None
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line
        if not stripped:
            i += 1
            continue

        # Stashed SVG placeholder
        svg_match = re.match(r"^@@SVG_BLOCK_(\d+)@@$", stripped)
        if svg_match:
            idx = int(svg_match.group(1))
            html_parts.append(f'<div class="svg-card">{svg_blocks[idx]}</div>')
            i += 1
            continue

        # Fenced code block
        fence_match = _CODE_FENCE_RE.match(stripped)
        if fence_match:
            lang = html.escape(fence_match.group(1))
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1  # skip closing fence
            code_escaped = html.escape("\n".join(code_lines))
            lang_attr = f' class="lang-{lang}"' if lang else ""
            html_parts.append(f'<pre class="code-block"><code{lang_attr}>{code_escaped}</code></pre>')
            continue

        # Horizontal rule
        if _HR_RE.match(line):
            html_parts.append("<hr>")
            i += 1
            continue

        # Headings
        h_match = _HEADING_RE.match(stripped)
        if h_match:
            level = len(h_match.group(1))
            content = h_match.group(2).strip()
            if level == 1 and extract_first_h1 and first_h1 is None:
                first_h1 = content
            else:
                html_parts.append(f"<h{level}>{render_inline(content)}</h{level}>")
            i += 1
            continue

        # Markdown Table
        if "|" in line and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1]):
            header_line = line
            sep_line = lines[i + 1]
            body_lines: List[str] = []
            i += 2
            while i < n and lines[i].strip() and "|" in lines[i]:
                body_lines.append(lines[i])
                i += 1
            html_parts.append(_render_table(header_line, sep_line, body_lines))
            continue

        # Blockquote / Callout
        if stripped.startswith(">"):
            bq_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                content = lines[i].strip()[1:]
                if content.startswith(" "):
                    content = content[1:]
                bq_lines.append(content)
                i += 1
            html_parts.append(_render_blockquote(bq_lines))
            continue

        # Unordered or Ordered List (supports 1-level nesting)
        ul_m = _UL_RE.match(line)
        ol_m = _OL_RE.match(line)
        if ul_m or ol_m:
            list_tag = "ul" if ul_m else "ol"
            base_indent = len((ul_m or ol_m).group(1))
            items_html: List[str] = []
            while i < n:
                cur_ul = _UL_RE.match(lines[i])
                cur_ol = _OL_RE.match(lines[i])
                if not (cur_ul or cur_ol):
                    break
                cur_m = cur_ul or cur_ol
                cur_indent = len(cur_m.group(1))
                cur_tag = "ul" if cur_ul else "ol"
                if cur_indent > base_indent and items_html:
                    # Collect nested sublist
                    sub_items: List[str] = []
                    sub_tag = cur_tag
                    while i < n:
                        s_ul = _UL_RE.match(lines[i])
                        s_ol = _OL_RE.match(lines[i])
                        s_m = s_ul or s_ol
                        if not s_m or len(s_m.group(1)) <= base_indent:
                            break
                        sub_items.append(f"<li>{_render_list_item(s_m.group(2).strip())}</li>")
                        i += 1
                    items_html[-1] = items_html[-1][:-5] + f"<{sub_tag}>{''.join(sub_items)}</{sub_tag}></li>"
                elif cur_tag == list_tag and cur_indent == base_indent:
                    items_html.append(f"<li>{_render_list_item(cur_m.group(2).strip())}</li>")
                    i += 1
                else:
                    break
            html_parts.append(f"<{list_tag}>{''.join(items_html)}</{list_tag}>")
            continue

        # Paragraph (collect consecutive plain lines)
        para_lines: List[str] = []
        while i < n:
            cur = lines[i]
            cur_s = cur.strip()
            if (
                not cur_s
                or cur_s.startswith(("#", ">", "```", "@@SVG_BLOCK_"))
                or _HR_RE.match(cur)
                or _UL_RE.match(cur)
                or _OL_RE.match(cur)
                or ("|" in cur and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1]))
            ):
                break
            para_lines.append(cur_s)
            i += 1
        html_parts.append(f"<p>{'<br>'.join(render_inline(p) for p in para_lines)}</p>")

    return "\n".join(html_parts), first_h1


# ---------------------------------------------------------------------------
# HTML Template Builder (Executive A4 Portrait, Thai-first Typography)
# ---------------------------------------------------------------------------
def build_html_document(
    body_html: str,
    meta: Dict[str, str],
    fallback_title: str,
    mode: str,
) -> str:
    resolved_mode = mode
    if resolved_mode == "auto":
        meta_mode = meta.get("mode", "").lower()
        if meta_mode in ("weekly", "monthly"):
            resolved_mode = meta_mode
        elif "month" in fallback_title.lower() or "รายเดือน" in fallback_title:
            resolved_mode = "monthly"
        else:
            resolved_mode = "weekly"

    if resolved_mode == "monthly":
        accent = "#0f766e"
        accent_soft = "#f0fdfa"
        accent_border = "#99f6e4"
        mode_label = "MONTHLY SUMMARY • สรุปงานรายเดือน"
    else:
        accent = "#1d4ed8"
        accent_soft = "#eff6ff"
        accent_border = "#bfdbfe"
        mode_label = "WEEKLY SUMMARY • สรุปงานรายสัปดาห์"

    title = meta.get("title") or fallback_title or "Work Summary"
    subtitle = meta.get("subtitle", "")
    period = meta.get("period", "")
    author = meta.get("author") or meta.get("team", "")
    doc_date = meta.get("date") or datetime.now().strftime("%Y-%m-%d")

    meta_chips: List[str] = []
    if period:
        meta_chips.append(f'<span class="meta-chip"><strong>ช่วงเวลา:</strong> {html.escape(period)}</span>')
    if author:
        meta_chips.append(f'<span class="meta-chip"><strong>ผู้จัดทำ / ทีม:</strong> {html.escape(author)}</span>')
    if doc_date:
        meta_chips.append(f'<span class="meta-chip"><strong>วันที่สรุป:</strong> {html.escape(doc_date)}</span>')

    meta_strip = f'<div class="meta-strip">{"".join(meta_chips)}</div>' if meta_chips else ""
    subtitle_html = f'<p class="doc-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""

    return f"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  @page {{
    size: A4 portrait;
    margin: 11mm 12mm 11mm 12mm;
  }}

  * {{
    box-sizing: border-box;
  }}

  body {{
    margin: 0;
    padding: 0;
    font-family: "Noto Sans Thai", "Leelawadee UI", "Segoe UI", sans-serif;
    font-size: 9.3pt;
    line-height: 1.44;
    color: #1e293b;
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  .page-shell {{
    max-width: 190mm;
    margin: 0 auto;
  }}

  /* Executive Header */
  .doc-header {{
    border-top: 4px solid {accent};
    background: linear-gradient(180deg, {accent_soft} 0%, #ffffff 100%);
    border-bottom: 1px solid #e2e8f0;
    padding: 10px 14px 9px 14px;
    border-radius: 6px 6px 0 0;
    margin-bottom: 10px;
  }}

  .mode-pill {{
    display: inline-block;
    font-size: 7.4pt;
    font-weight: 700;
    letter-spacing: 0.05em;
    color: {accent};
    background: #ffffff;
    border: 1px solid {accent_border};
    padding: 1px 8px;
    border-radius: 999px;
    margin-bottom: 5px;
  }}

  .doc-title {{
    margin: 0;
    font-size: 16pt;
    font-weight: 700;
    color: #0f172a;
    line-height: 1.22;
  }}

  .doc-subtitle {{
    margin: 3px 0 0 0;
    font-size: 9.2pt;
    color: #475569;
  }}

  .meta-strip {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px 14px;
    margin-top: 7px;
    padding-top: 6px;
    border-top: 1px dashed #cbd5e1;
    font-size: 8.3pt;
    color: #334155;
  }}

  .meta-chip strong {{
    color: #0f172a;
  }}

  /* Headings */
  h1 {{
    font-size: 13pt;
    color: #0f172a;
    margin: 12px 0 6px 0;
    break-after: avoid;
  }}

  h2 {{
    font-size: 10.8pt;
    font-weight: 700;
    color: #0f172a;
    margin: 11px 0 5px 0;
    padding: 2px 0 2px 8px;
    border-left: 3.5px solid {accent};
    background: #f8fafc;
    border-radius: 0 4px 4px 0;
    break-after: avoid;
  }}

  h3 {{
    font-size: 9.6pt;
    font-weight: 700;
    color: #1e293b;
    margin: 8px 0 4px 0;
    break-after: avoid;
  }}

  p {{
    margin: 0 0 6px 0;
  }}

  ul, ol {{
    margin: 3px 0 7px 0;
    padding-left: 18px;
  }}

  li {{
    margin-bottom: 2.5px;
  }}

  li > ul, li > ol {{
    margin-top: 2px;
    margin-bottom: 2px;
  }}

  hr {{
    border: none;
    border-top: 1px solid #e2e8f0;
    margin: 9px 0;
  }}

  a {{
    color: {accent};
    text-decoration: none;
  }}

  code {{
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 8.2pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 0.5px 4px;
    border-radius: 3px;
    border: 1px solid #e2e8f0;
  }}

  .code-block {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 7px 10px;
    overflow-x: auto;
    font-size: 8pt;
    line-height: 1.4;
    margin: 6px 0 8px 0;
    break-inside: avoid;
  }}

  .code-block code {{
    background: transparent;
    border: none;
    padding: 0;
  }}

  /* Blockquotes & Callouts */
  blockquote {{
    margin: 6px 0 8px 0;
    padding: 7px 11px;
    background: {accent_soft};
    border-left: 3.5px solid {accent};
    border-radius: 0 6px 6px 0;
    color: #1e293b;
    break-inside: avoid;
  }}

  blockquote p:last-child {{
    margin-bottom: 0;
  }}

  .callout {{
    margin: 6px 0 8px 0;
    padding: 7px 11px;
    border-radius: 6px;
    border: 1px solid #cbd5e1;
    border-left-width: 4px;
    break-inside: avoid;
  }}

  .callout-title {{
    font-weight: 700;
    font-size: 8.8pt;
    margin-bottom: 2px;
  }}

  .callout-important, .callout-note {{
    background: {accent_soft};
    border-color: {accent_border};
    border-left-color: {accent};
  }}
  .callout-important .callout-title, .callout-note .callout-title {{
    color: {accent};
  }}

  .callout-tip {{
    background: #f0fdf4;
    border-color: #bbf7d0;
    border-left-color: #15803d;
  }}
  .callout-tip .callout-title {{
    color: #15803d;
  }}

  .callout-warning, .callout-caution {{
    background: #fffbeb;
    border-color: #fde68a;
    border-left-color: #d97706;
  }}
  .callout-warning .callout-title, .callout-caution .callout-title {{
    color: #b45309;
  }}

  /* Tables */
  .table-wrap {{
    margin: 6px 0 9px 0;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.4pt;
    line-height: 1.38;
  }}

  thead {{
    display: table-header-group;
  }}

  tr {{
    break-inside: avoid;
  }}

  th {{
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
    padding: 5.5px 7px;
    border-top: 1.5px solid #cbd5e1;
    border-bottom: 1.5px solid #cbd5e1;
    border-left: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
  }}

  td {{
    padding: 5px 7px;
    border: 1px solid #e2e8f0;
    vertical-align: top;
  }}

  tbody tr:nth-child(even) {{
    background: #f8fafc;
  }}

  /* Status Badges */
  .badge {{
    display: inline-block;
    padding: 1px 7px;
    border-radius: 999px;
    font-size: 7.7pt;
    font-weight: 700;
    white-space: nowrap;
    border: 1px solid transparent;
  }}

  .badge-done {{
    background: #dcfce7;
    color: #166534;
    border-color: #bbf7d0;
  }}

  .badge-progress {{
    background: #dbeafe;
    color: #1e40af;
    border-color: #bfdbfe;
  }}

  .badge-risk {{
    background: #fee2e2;
    color: #991b1b;
    border-color: #fecaca;
  }}

  .badge-planned {{
    background: #f1f5f9;
    color: #475569;
    border-color: #cbd5e1;
  }}

  .tag-note {{
    display: inline-block;
    font-size: 7.6pt;
    font-weight: 700;
    color: #9a3412;
    background: #ffedd5;
    border: 1px solid #fed7aa;
    border-radius: 4px;
    padding: 0 4px;
  }}

  /* Task checkboxes */
  .chk {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 11px;
    height: 11px;
    border-radius: 2px;
    margin-right: 5px;
    font-size: 8pt;
    vertical-align: middle;
  }}
  .chk-done {{
    background: #16a34a;
    color: #ffffff;
  }}
  .chk-open {{
    border: 1px solid #94a3b8;
    background: #ffffff;
  }}

  /* Inline SVG Visual Container */
  .svg-card {{
    margin: 7px 0 9px 0;
    padding: 7px 9px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    text-align: center;
    break-inside: avoid;
  }}

  .svg-card svg {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
    font-family: "Noto Sans Thai", "Leelawadee UI", "Segoe UI", sans-serif;
  }}

  .doc-footer {{
    margin-top: 10px;
    padding-top: 5px;
    border-top: 1px solid #e2e8f0;
    font-size: 7.4pt;
    color: #64748b;
    display: flex;
    justify-content: space-between;
  }}
</style>
</head>
<body>
  <div class="page-shell">
    <header class="doc-header">
      <div class="mode-pill">{mode_label}</div>
      <h1 class="doc-title">{html.escape(title)}</h1>
      {subtitle_html}
      {meta_strip}
    </header>
    <main>
{body_html}
    </main>
    <footer class="doc-footer">
      <span>Generated by work-summary-skill (render_pdf.py)</span>
      <span>{html.escape(doc_date)}</span>
    </footer>
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Headless Chrome / Edge Auto-Detection & PDF Export
# ---------------------------------------------------------------------------
def find_browser(explicit_path: Optional[str] = None) -> Optional[str]:
    if explicit_path:
        p = Path(explicit_path)
        if p.is_file():
            return str(p)
        found = shutil.which(explicit_path)
        if found:
            return found

    system = platform.system()
    candidates: List[str] = []

    if system == "Windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates.extend(
            [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.join(local_app, r"Google\Chrome\Application\chrome.exe") if local_app else "",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                os.path.join(local_app, r"Microsoft\Edge\Application\msedge.exe") if local_app else "",
            ]
        )
        which_names = ["chrome", "msedge", "chromium"]
    elif system == "Darwin":
        candidates.extend(
            [
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                "/Applications/Chromium.app/Contents/MacOS/Chromium",
                "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            ]
        )
        which_names = ["google-chrome", "chromium", "microsoft-edge"]
    else:
        which_names = [
            "google-chrome",
            "google-chrome-stable",
            "chromium",
            "chromium-browser",
            "microsoft-edge",
            "microsoft-edge-stable",
        ]

    for path_str in candidates:
        if path_str and Path(path_str).is_file():
            return path_str

    for name in which_names:
        found = shutil.which(name)
        if found:
            return found

    return None


def render_html_to_pdf(browser_path: str, html_path: Path, pdf_path: Path) -> Tuple[bool, str]:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    file_uri = html_path.resolve().as_uri()
    cmd = [
        browser_path,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--allow-file-access-from-files",
        "--virtual-time-budget=3000",
        f"--print-to-pdf={str(pdf_path.resolve())}",
        file_uri,
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except subprocess.TimeoutExpired:
        return False, "Browser timed out while rendering PDF (60s limit)."
    except OSError as exc:
        return False, f"Failed to launch browser: {exc}"

    if proc.returncode != 0 or not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        return False, f"Browser exited with code {proc.returncode}. {detail}"

    return True, ""


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main(argv: Optional[List[str]] = None) -> int:
    _configure_stdio()

    parser = argparse.ArgumentParser(
        description="Render a Markdown work summary to an executive A4 PDF (stdlib-only + Chrome/Edge)."
    )
    parser.add_argument("input", help="Path to input Markdown (.md) file")
    parser.add_argument(
        "-o",
        "--output",
        help="Path to output PDF (.pdf) file (default: <input>.pdf)",
    )
    parser.add_argument(
        "--html",
        help="Optional path to save the intermediate rendered HTML (.html) file",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "weekly", "monthly"],
        default="auto",
        help="Summary style mode (default: auto)",
    )
    parser.add_argument(
        "--browser",
        help="Optional explicit path to Chrome/Edge/Chromium executable",
    )
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"[ERROR] Input file not found: {input_path}", file=sys.stderr)
        return 1

    output_pdf = Path(args.output) if args.output else input_path.with_suffix(".pdf")
    raw_md = input_path.read_text(encoding="utf-8")

    meta, body_md = parse_frontmatter(raw_md)
    body_html, first_h1 = markdown_to_html(body_md, extract_first_h1=("title" not in meta))
    fallback_title = first_h1 or input_path.stem
    full_html = build_html_document(body_html, meta, fallback_title, args.mode)

    browser = find_browser(args.browser)
    temp_html_path: Optional[Path] = None

    if args.html:
        html_path = Path(args.html)
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(full_html, encoding="utf-8")
    elif not browser:
        html_path = output_pdf.with_suffix(".html")
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(full_html, encoding="utf-8")
    else:
        fd, tmp_name = tempfile.mkstemp(prefix="work_summary_", suffix=".html")
        os.close(fd)
        temp_html_path = Path(tmp_name)
        temp_html_path.write_text(full_html, encoding="utf-8")
        html_path = temp_html_path

    if not browser:
        print(f"[WARN] ไม่พบ Google Chrome หรือ Microsoft Edge บนเครื่องนี้")
        print(f"[OK] บันทึกไฟล์ HTML เรียบร้อยแล้วที่: {html_path.resolve()}")
        print(
            "[TIP] วิธีสร้าง PDF แบบแมนนวล: เปิดไฟล์ .html ด้วยเบราว์เซอร์ใดก็ได้ "
            "แล้วกด Ctrl+P (หรือ Cmd+P บน macOS) -> เลือก 'Save as PDF' -> ขนาดกระดาษ A4"
        )
        return 0

    try:
        ok, err = render_html_to_pdf(browser, html_path, output_pdf)
    finally:
        if temp_html_path and temp_html_path.exists():
            try:
                temp_html_path.unlink()
            except OSError:
                pass

    if not ok:
        fallback_html = Path(args.html) if args.html else output_pdf.with_suffix(".html")
        if not fallback_html.exists():
            fallback_html.parent.mkdir(parents=True, exist_ok=True)
            fallback_html.write_text(full_html, encoding="utf-8")
        print(f"[ERROR] สร้าง PDF ไม่สำเร็จ: {err}", file=sys.stderr)
        print(f"[FALLBACK] บันทึกไฟล์ HTML ไว้ให้แล้วที่: {fallback_html.resolve()}", file=sys.stderr)
        return 2

    size_kb = output_pdf.stat().st_size / 1024.0
    print(f"[OK] Browser : {browser}")
    if args.html:
        print(f"[OK] HTML    : {Path(args.html).resolve()}")
    print(f"[OK] PDF     : {output_pdf.resolve()} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
