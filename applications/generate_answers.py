#!/usr/bin/env python3
"""Generate application screening answers as MD + PDF."""

from __future__ import annotations

import json
import re
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = Path(r"C:\Windows\Fonts")

pdfmetrics.registerFont(TTFont("AA-Regular", str(FONTS_DIR / "calibri.ttf")))
pdfmetrics.registerFont(TTFont("AA-Bold", str(FONTS_DIR / "calibrib.ttf")))

NAVY = HexColor("#1B2D4F")
DARK = HexColor("#1A1A1A")
MID = HexColor("#555555")
LINE = HexColor("#DDDDDD")


def _styles() -> dict:
    return {
        "title": ParagraphStyle("title", fontName="AA-Bold", fontSize=16,
                                leading=20, textColor=NAVY, spaceAfter=6),
        "sub": ParagraphStyle("sub", fontName="AA-Regular", fontSize=10,
                              leading=13, textColor=MID, spaceAfter=8),
        "q": ParagraphStyle("q", fontName="AA-Bold", fontSize=10,
                            leading=13, textColor=DARK, spaceBefore=6, spaceAfter=2),
        "a": ParagraphStyle("a", fontName="AA-Regular", fontSize=9.5,
                            leading=13, textColor=DARK, leftIndent=8,
                            spaceAfter=4, alignment=TA_JUSTIFY),
    }


def _consulting_extra(company: str) -> list[tuple[str, str]]:
    if not any(x in company.lower() for x in ("mckinsey", "bcg", "deloitte", "accenture", "publicis", "ibm")):
        return []
    return [
        (
            "Case interview / problem-solving example",
            "For Netri Academy (STEAM EdTech), I ran a 12-step market analysis: TAM/SAM/SOM for "
            "parents of 8-18 year olds in Yelahanka, competitor mapping, unit economics, and a "
            "phased GTM roadmap from zero digital footprint to enrollment targets.",
        ),
        (
            "Client impact example",
            "Indium Group real estate: Rs. 40,000 test budget, Rs. 2.75 Cr+ pipeline on Rs. 40K test spend, Rs. 2.75 Cr+ pipeline, "
            "51% lead qualification vs. 7-15% industry average -- delivered as external growth consultant.",
        ),
    ]


def build_answers(job: dict, meta: dict, jd_text: str) -> list[tuple[str, str]]:
    company = job.get("co", meta.get("company", ""))
    role = job.get("role", meta.get("role", ""))
    notes = job.get("notes", "")
    sal = job.get("sal", meta.get("salary", ""))
    loc = job.get("loc", "")

    answers: list[tuple[str, str]] = [
        (
            "Why do you want to work at " + company + "?",
            f"As an AI GTM & Product Growth Operator applying for {role}, I combine B.Tech AI/ML depth "
            f"with hands-on deployment of LLM workflows, MarTech stacks, and performance marketing "
            f"for measurable GTM outcomes. {notes[:350]}",
        ),
        (
            "Describe yourself / professional summary",
            "AI GTM & Product Growth Operator and performance marketer with 0-2 years experience "
            "deploying Generative AI pipelines (n8n, LangChain, HubSpot), full-funnel paid media, "
            "and client GTM programs -- including Rs. 2.75 Cr+ pipeline on Rs. 40K test spend on a Rs. 40,000 real estate test budget.",
        ),
        (
            "What do you bring to the table?",
            "I bring the rare mix of a fresher's learning speed and roughly two years of hands-on "
            "execution built during graduation. I have already worked across performance marketing, "
            "GTM planning, CRM automation, founder-led operations, AI workflow design, and research "
            "automation. That means I can support strategy, build the operating system behind it, "
            "and measure whether it is working instead of staying limited to one narrow function.",
        ),
        (
            "Why should we hire you as a fresher?",
            "Because I am not starting from zero. While completing my B.Tech in AI/ML, I built and "
            "ran real business and client systems: paid campaigns, lead funnels, CRM workflows, "
            "market research, AI automation, and founder-led GTM projects. I can learn the company's "
            "context quickly, take ownership of ambiguous work, and convert ideas into measurable "
            "experiments, dashboards, and execution loops.",
        ),
        (
            "Research automation experience",
            "I build repeatable research workflows for company intelligence, market mapping, "
            "competitor scans, hiring signals, lead enrichment, customer pain-point synthesis, "
            "and GTM prioritization. I combine structured web research, scraping, CRM hygiene, "
            "AI-assisted synthesis, and dashboarding so GTM teams can make faster, better-informed "
            "decisions.",
        ),
        (
            "Years of professional experience",
            "0-2 years. Founder of QD Prints LLP and QD & Co (2023-present) plus Marga Consultancy "
            "client engagements in performance marketing, demand generation, and GTM strategy.",
        ),
        (
            "Education",
            "B.Tech Computer Science Engineering (AI/ML Specialization), Presidency University, "
            "Bangalore -- graduating 2026.",
        ),
        (
            "Describe your most measurable marketing result",
            "Indium Group (real estate): Rs. 2.75 Cr+ pipeline on Rs. 40K test spend on Rs. 40,000 test spend in 14 days; "
            "Rs. 2.75 Crore+ revenue pipeline; CPL Rs. 266 vs. Rs. 580 prior agency (54% lower); "
            "27 qualified site visits at Rs. 1,482 vs. Rs. 14,816 previously.",
        ),
        (
            "Describe a technical / AI project",
            "Jarvis: autonomous multi-agent AI system (TypeScript/Bun + Python) with LLM integration "
            "(Anthropic, OpenAI, Groq, Gemini), 40+ workflow automation nodes, and voice interface. "
            "Iris: Electron desktop assistant with TensorFlow.js facial recognition and multimodal control.",
        ),
        (
            "Tools and platforms",
            "Meta Ads Manager, Google Ads, GA4, GTM, LinkedIn Ads, HubSpot CRM, Zoho CRM, "
            "n8n/Zapier/Make.com, Semrush, Ahrefs, WhatsApp Business API.",
        ),
        (
            "Work authorization",
            "Indian citizen. Based in Bangalore. "
            + ("Open to international relocation and visa sponsorship." if loc == "ABROAD"
               else "Open to remote, hybrid, or onsite in Bangalore/India."),
        ),
        (
            "Salary expectation",
            f"Targeting the top of the stated band ({sal}) based on documented commercial impact "
            "(Rs. 2.75 Cr+ pipeline on Rs. 40K test spend, Rs. 2.75 Cr+ sales pipeline, 500+ clients scaled at QD Prints).",
        ),
        (
            "Notice period",
            "Available immediately upon graduation (2026). Can start as per company onboarding schedule.",
        ),
        (
            "LinkedIn / portfolio",
            "LinkedIn: linkedin.com/in/v-s-kavshik | Email: vsaikavshik2004@gmail.com | "
            "Personal: vsaikavshik2004@gmail.com | QD Prints: qdprints01@gmail.com | QD & Co: qdnco01@gmail.com | Websites: qdprints.com | qdnco.com",
        ),
    ]

    if meta.get("screening_questions"):
        for item in meta["screening_questions"]:
            q, a = item.get("question", ""), item.get("answer", "")
            if q and not any(q.lower() in x[0].lower() for x in answers):
                answers.append((q, a))

    answers.extend(_consulting_extra(company))

    # JD-specific keyword hook
    jd_lower = jd_text.lower()
    if "crm" in jd_lower or "hubspot" in jd_lower:
        answers.append((
            "CRM / marketing automation experience",
            "Configured HubSpot and Zoho CRM workflows, lead scoring, and automation pipelines "
            "for real estate, SaaS, and EdTech clients; integrated WhatsApp and n8n automations.",
        ))
    if "e-commerce" in jd_lower or "shopify" in company.lower():
        answers.append((
            "E-commerce / D2C experience",
            "Scaled QD Prints D2C/B2B merchandising to 500+ clients; managed paid acquisition for "
            "D2C and franchise brands including F&B and design education.",
        ))

    return answers


def write_answers_md(folder: Path, job: dict, meta: dict, answers: list[tuple[str, str]]) -> Path:
    lines = [
        f"# Application Answers — {job['co']}",
        f"**Role:** {job['role']}",
        f"**Apply URL:** {meta.get('resolved_posting_url') or job.get('url')}",
        f"**Scrape status:** {meta.get('scrape_status', 'unknown')}",
        "",
    ]
    for q, a in answers:
        lines.append(f"## {q}")
        lines.append("")
        lines.append(a)
        lines.append("")
    out = folder / "application_answers.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def write_answers_pdf(folder: Path, job: dict, answers: list[tuple[str, str]]) -> Path:
    s = _styles()
    out = folder / "application_answers.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title=f"Application Answers - {job['co']}",
        author="V. Sai Kavshik",
    )
    story = [
        Paragraph(f"Application Answers — {job['co']}", s["title"]),
        Paragraph(job["role"], s["sub"]),
        HRFlowable(width="100%", thickness=0.8, color=LINE, spaceAfter=6),
    ]
    for q, a in answers:
        story.append(Paragraph(q, s["q"]))
        story.append(Paragraph(a, s["a"]))
    doc.build(story)
    return out


def generate_for_folder(folder: Path, job: dict) -> Path:
    meta_path = folder / "job_meta.json"
    jd_path = folder / "job_description.md"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    jd_text = jd_path.read_text(encoding="utf-8") if jd_path.exists() else ""
    answers = build_answers(job, meta, jd_text)
    write_answers_md(folder, job, meta, answers)
    return write_answers_pdf(folder, job, answers)
