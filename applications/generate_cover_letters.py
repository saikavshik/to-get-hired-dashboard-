#!/usr/bin/env python3
"""Generate a standard cover letter and per-job customized letters."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

ROOT = Path(__file__).resolve().parent.parent
APP = Path(__file__).resolve().parent
OUT = ROOT / "Cover Letter and Customized Cover Letters"
PORTAL_MANIFEST = APP / "portal_jobs_manifest.json"
SNAPSHOT = APP / "db_snapshot.json"
LATEST_CV = ROOT / "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
FONTS_DIR = Path(r"C:\Windows\Fonts")

pdfmetrics.registerFont(TTFont("CL-Regular", str(FONTS_DIR / "calibri.ttf")))
pdfmetrics.registerFont(TTFont("CL-Bold", str(FONTS_DIR / "calibrib.ttf")))


def _styles() -> dict[str, ParagraphStyle]:
    return {
        "body": ParagraphStyle("body", fontName="CL-Regular", fontSize=10.5, leading=14, spaceAfter=8),
        "head": ParagraphStyle("head", fontName="CL-Bold", fontSize=12, leading=15, spaceAfter=10),
    }


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")[:90]


def _letter(company: str, role: str, notes: str = "") -> str:
    fit_line = " ".join(notes.split())[:220]
    research_automation = (
        "I also bring a research automation skill set: building repeatable company, market, "
        "competitor, hiring-signal, and customer-intelligence workflows using structured web research, "
        "scraping, enrichment, CRM hygiene, and AI-assisted synthesis to support faster GTM decisions."
    )
    return f"""V. Sai Kavshik
Bangalore, India
vsaikavshik2004@gmail.com | +91 78928 48358
linkedin.com/in/v-s-kavshik

{datetime.now(timezone.utc).strftime("%B %d, %Y")}

Hiring Team
{company}

Dear Hiring Team,

I am applying for the {role} role at {company}. I bring hands-on experience across performance marketing, CRM workflows, marketing operations, and AI-enabled automation, supported by a B.Tech in Computer Science Engineering with an AI/ML specialization.

In my recent consulting work, I rebuilt paid media and lead-generation systems for real businesses, including a real-estate campaign that produced 150+ leads from a Rs. 40,000 test budget, reduced CPL by more than half, and created a Rs. 2.75 Cr+ sales pipeline in 14 days. I have also built GTM plans, CRM workflows, landing-page funnels, and AI automation systems across education, real estate, SaaS, and founder-led businesses.

{research_automation}

{fit_line}

I would bring a practical, execution-first approach to this role: strong ownership, analytical marketing judgment, comfort with tools such as Meta Ads, Google Ads, GA4, GTM, HubSpot, Zoho CRM, n8n, and AI platforms, and the ability to turn business goals into measurable campaigns and workflows.

Thank you for considering my application. I would welcome the opportunity to discuss how I can contribute to {company}.

Sincerely,
V. Sai Kavshik
"""


def _write_pdf(path: Path, text: str) -> None:
    s = _styles()
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=path.stem,
        author="V. Sai Kavshik",
    )
    story = []
    blocks = text.split("\n\n")
    for i, block in enumerate(blocks):
        style = s["head"] if i == 0 else s["body"]
        story.append(Paragraph(block.replace("\n", "<br/>"), style))
        story.append(Spacer(1, 1 * mm))
    doc.build(story)


def _load_jobs() -> list[dict]:
    if SNAPSHOT.exists():
        snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        return [
            {
                "id": j["id"],
                "co": j["company"],
                "role": j["role"],
                "notes": j.get("notes", ""),
                "source": j.get("source", ""),
                "live_status": j.get("live_status", "unknown"),
            }
            for j in snap.get("jobs", [])
        ]
    jobs = json.loads(PORTAL_MANIFEST.read_text(encoding="utf-8"))
    return jobs


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    standard = _letter("the company", "Performance Marketing, Growth Marketing, or Marketing Automation")
    (OUT / "00_Standard_Formal_Cover_Letter.md").write_text(standard, encoding="utf-8")
    _write_pdf(OUT / "00_Standard_Formal_Cover_Letter.pdf", standard)

    jobs = _load_jobs()
    for job in jobs:
        text = _letter(job["co"], job["role"], job.get("notes", ""))
        base = f"{job['id']}_{_slug(job['co'])}_{_slug(job['role'])}"
        (OUT / f"{base}.md").write_text(text, encoding="utf-8")
        _write_pdf(OUT / f"{base}.pdf", text)

    index = [
        "# Cover Letter Pack",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"Standard CV for applications: {LATEST_CV}",
        "",
        "## Files",
        "",
        "- 00_Standard_Formal_Cover_Letter.md / .pdf",
    ]
    for job in jobs:
        index.append(f"- {job['id']} - {job['co']} - {job['role']}")
    (OUT / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"Wrote {len(jobs)} customized cover letters plus standard letter to {OUT}")


if __name__ == "__main__":
    main()
