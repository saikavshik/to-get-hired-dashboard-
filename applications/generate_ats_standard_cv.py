#!/usr/bin/env python3
"""Regenerate the canonical ATS CV from cv_template.py (matches Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
REPORT = ROOT / "Latest_CV_ATS_Readability_Report.md"

import sys

sys.path.insert(0, str(ROOT))
from applications.cv_template import build_master_cv  # noqa: E402


def _extract(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def main() -> None:
    build_master_cv(OUT)

    try:
        text = _extract(OUT)
        chars = len(text)
        email = "vsaikavshik2004@gmail.com" in text
        phone = "78928" in text
        linkedin = "linkedin" in text.lower()
    except Exception:
        chars = 0
        email = phone = linkedin = False

    report = [
        "# Latest CV ATS Readability Report",
        "",
        f"Source reference: `{OUT.name}` (July 2026)",
        f"Extracted characters: {chars}",
        f"Email detected: {email}",
        f"Phone detected: {phone}",
        f"LinkedIn detected: {linkedin}",
        "",
        "**Decision:** Use `Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf` as the canonical CV for applications, apply-bot, sync, and dashboard artifacts.",
        "",
        "**Profile version:** `ai-gtm-product-growth-operator-v4`",
        "**Headline:** AI GTM & Product Growth Operator | Performance Marketing, CRM Automation & LLM Workflows",
        "",
    ]
    REPORT.write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote canonical CV: {OUT}")
    print(f"Wrote report: {REPORT}")


if __name__ == "__main__":
    main()
