#!/usr/bin/env python3
"""Regenerate Techparks consolidated Report PDF from consolidated.md."""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Image,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "consolidated.md"
OUT = ROOT / "Reference Basis" / "Techparks & Companies consolidated Report.pdf"
DIAGRAM = ROOT / "Reference Basis" / "referral-tree.png"


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def inline_markup(text: str) -> str:
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    return text


def parse_table(lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in lines:
        if not line.strip().startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(set(c) <= {"-", ":", " "} for c in cells):
            continue
        rows.append(cells)
    return rows


def build_pdf() -> None:
    text = SRC.read_text(encoding="utf-8")
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "T",
        parent=styles["Heading1"],
        fontSize=16,
        spaceAfter=8,
        textColor=HexColor("#0f172a"),
    )
    h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=13,
        spaceBefore=10,
        spaceAfter=6,
        textColor=HexColor("#1e3a5f"),
    )
    h3 = ParagraphStyle(
        "H3",
        parent=styles["Heading3"],
        fontSize=11,
        spaceBefore=8,
        spaceAfter=4,
        textColor=HexColor("#334155"),
    )
    body = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        spaceAfter=4,
        alignment=TA_LEFT,
    )
    bullet = ParagraphStyle(
        "Bullet",
        parent=body,
        leftIndent=12,
        bulletIndent=0,
        spaceAfter=2,
    )
    mono = ParagraphStyle(
        "Mono",
        parent=body,
        fontName="Courier",
        fontSize=7.5,
        leading=9,
        leftIndent=0,
    )
    caption = ParagraphStyle(
        "Caption",
        parent=body,
        fontSize=8.5,
        textColor=HexColor("#475569"),
        spaceAfter=6,
    )

    story: list = []
    lines = text.splitlines()
    i = 0
    in_code = False
    code_buf: list[str] = []
    code_lang = ""

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_lang = stripped[3:].strip().lower()
                code_buf = []
            else:
                in_code = False
                if code_lang == "mermaid" and DIAGRAM.exists():
                    img = Image(str(DIAGRAM))
                    max_w = A4[0] - 36 * mm
                    scale = min(1.0, max_w / img.drawWidth)
                    img.drawWidth *= scale
                    img.drawHeight *= scale
                    story.append(Spacer(1, 4))
                    story.append(img)
                    story.append(
                        Paragraph(
                            "<i>Referral tree — Sriram Mama at top, tiers horizontal, companies and campuses vertical.</i>",
                            caption,
                        )
                    )
                elif code_buf:
                    story.append(Preformatted("\n".join(code_buf), mono))
                    story.append(Spacer(1, 4))
                code_buf = []
                code_lang = ""
            i += 1
            continue

        if in_code:
            code_buf.append(line)
            i += 1
            continue

        if stripped == "---":
            story.append(Spacer(1, 4))
            story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#cbd5e1")))
            story.append(Spacer(1, 4))
            i += 1
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(inline_markup(stripped[2:]), title))
            i += 1
            continue

        if stripped.startswith("## "):
            story.append(Paragraph(inline_markup(stripped[3:]), h2))
            i += 1
            continue

        if stripped.startswith("### "):
            story.append(Paragraph(inline_markup(stripped[4:]), h3))
            i += 1
            continue

        if stripped.startswith("|"):
            table_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = parse_table(table_lines)
            for row in rows:
                row_text = " &nbsp;|&nbsp; ".join(inline_markup(c) for c in row)
                story.append(Paragraph(row_text, body))
            story.append(Spacer(1, 4))
            continue

        if stripped.startswith("- "):
            story.append(Paragraph(f"• {inline_markup(stripped[2:])}", bullet))
            i += 1
            continue

        if stripped.startswith("*") and stripped.endswith("*") and not stripped.startswith("**"):
            story.append(Paragraph(f"<i>{inline_markup(stripped.strip('*'))}</i>", caption))
            i += 1
            continue

        if stripped:
            story.append(Paragraph(inline_markup(stripped), body))
        i += 1

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Techparks & Companies consolidated Report",
    )
    doc.build(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build_pdf()
