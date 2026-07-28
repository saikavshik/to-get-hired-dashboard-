#!/usr/bin/env python3
"""Shared ATS-safe CV template (ReportLab + Calibri)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = Path(r"C:\Windows\Fonts")
LINKEDIN = "https://www.linkedin.com/in/v-s-kavshik"
MASTER_CV = ROOT / "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
PRINTABLE_CV = MASTER_CV

pdfmetrics.registerFont(TTFont("CV-Regular", str(FONTS_DIR / "calibri.ttf")))
pdfmetrics.registerFont(TTFont("CV-Bold", str(FONTS_DIR / "calibrib.ttf")))
pdfmetrics.registerFont(TTFont("CV-Italic", str(FONTS_DIR / "calibrii.ttf")))

NAVY = HexColor("#1B2D4F")
DARK = HexColor("#1A1A1A")
MID = HexColor("#444444")
LIGHT = HexColor("#666666")
LINE = HexColor("#CCCCCC")

L_MARGIN = 16 * mm
R_MARGIN = 16 * mm
T_MARGIN = 10 * mm
B_MARGIN = 10 * mm

DEFAULT_TAGLINE = (
    "AI GTM & Product Growth Operator  |  Performance Marketing, CRM Automation & LLM Workflows"
)

DEFAULT_METRICS = [
    "Brought lead costs down by 54% compared with the earlier benchmark for a real estate firm.",
    "Helped create Rs. 2.75Cr+ worth of sales pipeline in 14 days for the same firm.",
    "Served 500+ clients and completed 10,000+ orders through QD Prints.",
    "Managed more than Rs. 6L in monthly ad budgets for client accounts through freelance projects.",
    "Supported growth efforts that influenced 27 franchise deals in six months.",
]

DEFAULT_SUMMARY = [
    (
        "I am an early-career AI GTM and product-growth operator with 0-2 years of hands-on "
        "consulting, project, and business-building experience developed alongside my B.Tech. "
        "I can help a high-growth team identify the right customers, run paid acquisition "
        "experiments, improve lead conversion, connect CRM and reporting systems, and use "
        "LLM-assisted workflows to reduce manual follow-up."
    ),
    (
        "I used my college years to build practical experience in AI GTM across real estate, "
        "education, SaaS, food, and merchandise businesses — influencing Rs. 2.75Cr+ in pipeline, "
        "managing Rs. 6L+ monthly ad spend, serving 500+ clients through QD Prints, and "
        "fulfilling 10,000+ orders."
    ),
]

DEFAULT_SKILLS: list[tuple[str, list[str]]] = [
    ("GROWTH & GTM", [
        "Product Growth & GTM Strategy",
        "Performance Marketing",
        "Campaign Architecture and Funnel Design (TOF/MOF/BOF/RTG)",
        "Lead Generation & Conversion Optimization",
        "Local SEO / AEO / GEO",
        "Go-To-Market Research",
    ]),
    ("AI & SYSTEMS", [
        "LLM Workflow Design",
        "AI Automation Strategy",
        "CRM Automation",
        "Prompting & AI Tool Orchestration",
        "Landing Page and Funnel Tracking",
        "Dashboard and Reporting Workflows",
    ]),
    ("TOOLS", [
        "Meta Ads Manager & Meta Pixel",
        "Google Ads, GA4 & Google Tag Manager",
        "LinkedIn Ads & Sales Navigator",
        "HubSpot & Zoho CRM",
        "OpenAI, Anthropic & Gemini APIs",
        "n8n, Zapier & Make.com",
        "Cursor, Antigravity & VS Code",
        "Semrush & Ahrefs",
    ]),
    ("OPERATING STRENGTHS", [
        "Data-Driven Decision Making",
        "Client and Stakeholder Communication",
        "Business Development",
        "Founder Mindset",
        "Analytical Storytelling",
        "Project Management",
    ]),
]

DEFAULT_ACHIEVEMENTS: list[str] = []

DEFAULT_PROJECTS = [
    (
        "Jarvis — Personal AI Assistant",
        "Created entirely using AI, allowing LLMs to take calls, explore tool capabilities "
        "securely, connect to leading AI services, handle everyday tasks, and automate repeat "
        "work through one dashboard.",
    ),
    (
        "Iris — Desktop AI Helper",
        "Developed entirely using AI, allowing LLMs to take calls, explore local-task "
        "capabilities securely, use voice commands, store login details securely, and support "
        "common computer tasks.",
    ),
]


def format_role_headline(
    company: str,
    title: str,
    start: str,
    end: str,
    operated_by: str,
) -> str:
    return f"{company} - {title} [{start} - {end} | Operated by: {operated_by}]"


def role_headline(role: dict[str, Any]) -> str:
    if role.get("headline"):
        return role["headline"]
    return format_role_headline(
        role["company"],
        role["title"],
        role["start"],
        role["end"],
        role["operated_by"],
    )


def styles() -> dict[str, ParagraphStyle]:
    return {
        "name": ParagraphStyle(
            "name", fontName="CV-Bold", fontSize=20,
            leading=24, textColor=NAVY, spaceAfter=2,
        ),
        "tagline": ParagraphStyle(
            "tagline", fontName="CV-Regular", fontSize=10,
            leading=13, textColor=MID, spaceAfter=2,
        ),
        "contact": ParagraphStyle(
            "contact", fontName="CV-Regular", fontSize=8.5,
            leading=11, textColor=MID, spaceAfter=2,
        ),
        "sidebar_header": ParagraphStyle(
            "sidebar_header", fontName="CV-Bold", fontSize=9,
            leading=11, textColor=NAVY, spaceBefore=0, spaceAfter=2,
        ),
        "section_header": ParagraphStyle(
            "section_header", fontName="CV-Bold", fontSize=9.5,
            leading=12, textColor=NAVY, spaceBefore=4, spaceAfter=2,
        ),
        "role_headline": ParagraphStyle(
            "role_headline", fontName="CV-Bold", fontSize=9,
            leading=11.5, textColor=DARK, spaceBefore=2.5, spaceAfter=1,
        ),
        "job_meta": ParagraphStyle(
            "job_meta", fontName="CV-Italic", fontSize=8.5,
            leading=11, textColor=LIGHT, spaceAfter=2,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName="CV-Regular", fontSize=8.5,
            leading=11.5, textColor=DARK, leftIndent=9,
            firstLineIndent=-9, spaceAfter=1.2, alignment=TA_JUSTIFY,
        ),
        "achievement": ParagraphStyle(
            "achievement", fontName="CV-Regular", fontSize=8.5,
            leading=11.5, textColor=DARK, leftIndent=9,
            firstLineIndent=-9, spaceAfter=1.5, alignment=TA_JUSTIFY,
        ),
        "summary": ParagraphStyle(
            "summary", fontName="CV-Regular", fontSize=8.5,
            leading=12, textColor=DARK, spaceAfter=2, alignment=TA_JUSTIFY,
        ),
        "skills_label": ParagraphStyle(
            "skills_label", fontName="CV-Bold", fontSize=9,
            leading=12, textColor=DARK, spaceAfter=1.5,
        ),
        "skills_text": ParagraphStyle(
            "skills_text", fontName="CV-Regular", fontSize=8.5,
            leading=11.5, textColor=DARK, leftIndent=0,
            spaceAfter=0, alignment=TA_JUSTIFY,
        ),
        "edu_title": ParagraphStyle(
            "edu_title", fontName="CV-Bold", fontSize=9,
            leading=11.5, textColor=DARK, spaceBefore=2, spaceAfter=0.5,
        ),
        "edu_meta": ParagraphStyle(
            "edu_meta", fontName="CV-Regular", fontSize=8.5,
            leading=11, textColor=MID, spaceAfter=2,
        ),
    }


def sec(title: str, s: dict[str, ParagraphStyle]) -> list:
    return [
        Spacer(1, 1.5 * mm),
        Paragraph(title.upper(), s["section_header"]),
        HRFlowable(width="100%", thickness=0.6, color=LINE, spaceAfter=2),
    ]


def bul(text: str, s: dict[str, ParagraphStyle]) -> Paragraph:
    return Paragraph("- " + text, s["bullet"])


def ach(text: str, s: dict[str, ParagraphStyle]) -> Paragraph:
    return Paragraph(">> " + text, s["achievement"])


def append_role(story: list, role: dict[str, Any], s: dict) -> None:
    story.append(Paragraph(role_headline(role), s["role_headline"]))
    if role.get("meta"):
        story.append(Paragraph(role["meta"], s["job_meta"]))
    for text in role.get("bullets", []):
        story.append(bul(text, s))
    story.append(Spacer(1, 1.5 * mm))


def _make_role(
    company: str,
    title: str,
    start: str,
    end: str,
    operated_by: str,
    bullets: list[str],
    *,
    page: int = 1,
) -> dict[str, Any]:
    return {
        "company": company,
        "title": title,
        "start": start,
        "end": end,
        "operated_by": operated_by,
        "bullets": bullets,
        "page": page,
    }


def default_work_experience() -> list[dict[str, Any]]:
    """Flat reverse-chronological roles; page 1 = priority for HR scan."""
    page1 = [
        _make_role(
            "Indium Group",
            "Growth Marketing Consultant",
            "Dec 2025", "Jun 2026", "Marga Consultancy",
            [
                "Led a focused real-estate acquisition sprint across audience targeting, "
                "landing-funnel improvements, and campaign optimization; with a Rs. 40,000 "
                "test budget, generated 150+ leads at Rs. 266 CPL, 51% sales-ready leads, "
                "27 site visits at Rs. 1,482 each, and Rs. 2.75Cr+ pipeline influenced in "
                "14 days.",
            ],
        ),
        _make_role(
            "Roboprenr",
            "Growth & GTM Strategist",
            "Jan 2025", "Jun 2025", "Marga Consultancy",
            [
                "Created the Yelahanka franchise's digital presence from near-zero across "
                "Google Business, website, local listings, and search content, helping close "
                "27+ student enrollments worth about Rs. 19L with zero ad spend.",
            ],
        ),
        _make_role(
            "Daksha School of Design",
            "Education Growth Consultant",
            "Oct 2025", "Jun 2026", "Marga Consultancy",
            [
                "Launched Facebook and Google acquisition funnels aimed at parents and "
                "students, targeting 10+ enrollments per month and 70+ campus walk-ins "
                "within the first 90 days.",
            ],
        ),
        _make_role(
            "Netri LMS",
            "GTM Research & Enrollment Strategy Consultant",
            "Oct 2025", "Jun 2026", "Marga Consultancy",
            [
                "Mapped the STEAM education opportunity, assessed competitors, and prepared "
                "a parent-focused enrollment plan to clarify target segments, messaging, and "
                "launched full-fledged performance marketing campaigns.",
            ],
        ),
        _make_role(
            "QD Prints LLP",
            "Founder & CEO",
            "Jan 2024", "2026", "Self",
            [
                "Grew a corporate merchandise business from zero to 500+ clients and 10,000+ "
                "orders, serving Paytm, Zepto, JEM, Google Developer Student Clubs, and "
                "university events while owning supply chain, pricing, client acquisition, "
                "and delivery.",
            ],
        ),
        _make_role(
            "QD & Co. LLP",
            "Founder, AI GTM & Growth Automation",
            "2024", "2026", "Self",
            [
                "Ran a client-services practice managing Rs. 6L+ monthly ad spend across "
                "real estate, SaaS, education, and food brands, connecting ads, CRM tracking, "
                "landing pages, reporting, and simple AI workflows so leads could be followed "
                "up more consistently.",
            ],
        ),
        _make_role(
            "Kun Rolls",
            "B2B Business Development & Growth Operations Manager",
            "Jan 2024", "Jun 2024", "Kun Rolls",
            [
                "Designed the franchise expansion plan, mapped open markets, and led B2B "
                "outreach that grew signed deals from 1 to 27 in six months, representing "
                "Rs. 70L+ upfront franchise fees and Rs. 2.45Cr projected recurring revenue.",
            ],
        ),
    ]
    page2 = [
        _make_role(
            "M/s. Quill Dynamics",
            "Founder",
            "Jul 2023", "Dec 2023", "Self",
            [
                "Built a manufacturing firm that sold custom CNC assignment-writing machines "
                "with in-house circuit design, moving 100+ units in three to four months "
                "through college networks and direct online sales before pivoting to "
                "higher-leverage ventures.",
            ],
            page=2,
        ),
        _make_role(
            "Rhynnect Tech Pvt. Ltd. / Nearline",
            "Business Development Intern",
            "Oct 2024", "Dec 2024", "Rhynnect Tech",
            [
                "Conducted 100+ solo field visits to shops and cafes, pitched Nearline "
                "subscriptions, and brought in Rs. 2.5L in direct revenue from paid "
                "sign-ups.",
            ],
            page=2,
        ),
    ]
    return [
        {"group": "", "page": 1, "roles": page1},
        {"group": "", "page": 2, "roles": page2},
    ]


def _skills_section(skills: list[tuple[str, list[str]]], s: dict[str, ParagraphStyle]) -> list:
    flowables: list = []
    flowables += sec("Skills", s)
    for i, (label, items) in enumerate(skills):
        if i > 0:
            flowables.append(Spacer(1, 2 * mm))
        flowables.append(Paragraph(label + ":", s["skills_label"]))
        for item in items:
            flowables.append(bul(item, s))
    return flowables


def _sidebar_block(
    s: dict[str, ParagraphStyle],
    *,
    metrics: list[str] | None = None,
) -> list:
    flowables: list = []
    flowables.append(Paragraph("SELECTED METRICS", s["sidebar_header"]))
    for item in metrics or DEFAULT_METRICS:
        flowables.append(bul(item, s))
    return flowables


def _profile_block(summary_paragraphs: list[str], s: dict[str, ParagraphStyle]) -> list:
    flowables = [Paragraph("PROFILE", s["sidebar_header"])]
    for para in summary_paragraphs:
        flowables.append(Paragraph(para, s["summary"]))
    return flowables


def _two_column_row(
    left: list,
    right: list,
    content_width: float,
) -> Table:
    left_w = content_width * 0.34
    right_w = content_width * 0.66
    tbl = Table(
        [[left, right]],
        colWidths=[left_w, right_w],
        hAlign="LEFT",
    )
    tbl.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (0, 0), 6),
            ("RIGHTPADDING", (1, 0), (1, 0), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    return tbl


def _roles_for_page(work_experience: list[dict[str, Any]], page: int) -> list[dict[str, Any]]:
    roles: list[dict[str, Any]] = []
    for group in work_experience:
        if group.get("page", 1) == page:
            roles.extend(group["roles"])
        elif "page" not in group:
            for role in group["roles"]:
                if role.get("page", 1) == page:
                    roles.append(role)
    return roles


def build_cv_pdf(
    out_path: Path,
    *,
    tagline: str = DEFAULT_TAGLINE,
    summary_paragraphs: list[str] | None = None,
    skills: list[tuple[str, list[str]]] | None = None,
    work_experience: list[dict[str, Any]] | None = None,
    achievements: list[str] | None = None,
    projects: list[tuple[str, str]] | None = None,
    pdf_keywords: str = "",
    pdf_subject: str = "",
) -> Path:
    s = styles()
    summary_paragraphs = summary_paragraphs or list(DEFAULT_SUMMARY)
    skills = skills or [tuple(x) for x in DEFAULT_SKILLS]
    work_experience = work_experience or default_work_experience()
    achievements = achievements or list(DEFAULT_ACHIEVEMENTS)
    projects = projects or list(DEFAULT_PROJECTS)

    subject = pdf_subject or tagline.replace("  |  ", " | ")
    keywords = pdf_keywords or (
        "AI GTM product growth performance marketing CRM automation LLM workflows "
        "demand generation campaign management marketing analytics HubSpot Zoho "
        "Meta Google LinkedIn go-to-market SEO founder startup real estate EdTech "
        "Jarvis Iris product manager data security"
    )

    doc = SimpleDocTemplate(
        str(out_path), pagesize=A4,
        leftMargin=L_MARGIN, rightMargin=R_MARGIN,
        topMargin=T_MARGIN, bottomMargin=B_MARGIN,
        title="V. Sai Kavshik - CV",
        author="V. Sai Kavshik",
        subject=subject,
        keywords=keywords,
    )

    content_width = A4[0] - L_MARGIN - R_MARGIN
    story: list = []

    # Full-width header
    story += [
        Paragraph("V. Sai Kavshik", s["name"]),
        Paragraph(tagline, s["tagline"]),
        Paragraph(
            'vsaikavshik2004@gmail.com  |  +91 78928 48358  |  '
            f'<a href="{LINKEDIN}" color="#1565C0">linkedin.com/in/v-s-kavshik</a>  |  '
            "Bangalore, India  |  B.Tech CSE-AIML, 2022-2026",
            s["contact"],
        ),
        HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=4),
    ]

    # Word-template-style two-column: CONTACT | PROFILE
    story.append(
        _two_column_row(
            _sidebar_block(s),
            _profile_block(summary_paragraphs, s),
            content_width,
        )
    )
    story.append(Spacer(1, 2 * mm))

    # Page 1 — Work Experience (full width for ATS)
    story += sec("Work Experience", s)
    for role in _roles_for_page(work_experience, 1):
        append_role(story, role, s)

    # Page 2 — remaining roles, skills, education, projects
    story.append(PageBreak())
    page2_roles = _roles_for_page(work_experience, 2)
    if page2_roles:
        for role in page2_roles:
            append_role(story, role, s)

    story.extend(_skills_section(skills, s))
    story += sec("Education", s)
    story += [
        Paragraph(
            "B.Tech — Computer Science Engineering (AI/ML Specialization) — Graduating 2026",
            s["edu_title"],
        ),
        Paragraph(
            "Presidency University  |  Bangalore, India  |  2022 - 2026  |  "
            "Expected graduation: June 2026",
            s["edu_meta"],
        ),
    ]

    if achievements:
        story += sec("Key Achievements", s)
        for a in achievements:
            story.append(ach(a, s))

    if projects:
        story += sec("AI Projects", s)
        for i, (proj_label, proj_text) in enumerate(projects):
            if i > 0:
                story.append(Spacer(1, 1.5 * mm))
            story.append(Paragraph(proj_label + ":", s["skills_label"]))
            story.append(Paragraph(proj_text, s["skills_text"]))

    doc.build(story)
    return out_path


def build_master_cv(out_path: Path | None = None) -> Path:
    out = out_path or MASTER_CV
    return build_cv_pdf(out)
