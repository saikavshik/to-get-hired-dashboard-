#!/usr/bin/env python3
"""
Job Opportunities Guide -- V. Sai Kavshik
Priority: [REMOTE] > [ABROAD] > [BLR-HYBRID] > [BLR-ONSITE]
Target: 13+ LPA India / USD equivalent abroad
Apify actor: vaclavrut/linkedin-jobs-scraper (~$0.003-$0.006/result)
Budget cap: $0.90 hard-coded in MAX_RESULTS
Fallback: Curated list if APIFY_API_TOKEN not set
Usage:
  set APIFY_API_TOKEN=your_token_here
  python job_scraper_apify.py
Output: Job_Opportunities_Guide.pdf
"""

from __future__ import annotations
import json, os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    KeepTogether, PageBreak, Table, TableStyle,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---- Font registration -------------------------------------------------------
_FONTS = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("JG-Regular", _FONTS + r"\calibri.ttf"))
pdfmetrics.registerFont(TTFont("JG-Bold",    _FONTS + r"\calibrib.ttf"))
pdfmetrics.registerFont(TTFont("JG-Italic",  _FONTS + r"\calibrii.ttf"))

OUT = Path(__file__).parent / "Job_Opportunities_Guide.pdf"

# ---- CV profile filter (Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf, June 2026) -------------------
# Experience bracket: 0-2 years | Education: B.Tech CS AI/ML only (no MBA roles)
# Sources: official top-company career pages only (no aggregators)
CV_PROFILE = {
    "experience_years": "0-2",
    "education": "B.Tech CS AI/ML, Presidency University 2026",
    "core_skills": {
        "ai implementation", "implementation strategist", "ai enablement",
        "performance marketing", "growth marketing", "campaign architecture",
        "meta ads", "google ads", "linkedin ads", "ga4", "gtm", "hubspot",
        "zoho crm", "go-to-market", "market research", "seo", "aeo", "geo",
        "generative ai", "llm", "agentic ai", "n8n", "zapier", "make.com",
        "python", "tensorflow", "langchain", "rag", "martech",
    },
    "excluded_requirements": {"mba", "m.b.a", "pgdm",
                            "adobe experience cloud", "adobe marketing cloud"},
}

# (company substring, role substring) -> exclusion reason
CV_EXCLUSIONS: list[tuple[str, str, str]] = [
    ("Deloitte", "Marketing Technology Specialist",
     "Requires Salesforce/Adobe marketing platforms -- not on CV."),
    ("Deloitte", "Business Development Manager",
     "Manager band beyond 0-2 years; CV supports analyst/associate tracks."),
    ("Deloitte", "AI Transformation Consultant",
     "Senior consultant lead role beyond 0-2 years experience bracket."),
    ("Deloitte", "Data & Analytics Consultant",
     "Primary SQL/analytics consultant track -- SQL not evidenced on CV."),
]

TOP_CAREER_PAGE_HOSTS = (
    "hubspot.com", "shopify.com", "databricks.com", "snowflake.com", "twilio.com",
    "stripe.com", "zohocorp.com", "careers.google.com", "metacareers.com",
    "amazon.jobs", "salesforce.com", "careers.adobe.com", "accenture.com",
    "deloitte.com", "apply.deloitte.com", "jobs2.deloitte.com", "groupm.com",
    "wpp.com", "jobs.sap.com", "oracle.com", "careers.microsoft.com",
    "razorpay.com", "phonepe.com", "careers.swiggy.com", "flipkartcareers.com",
    "careers.freshworks.com", "meesho.io", "careers.cred.club", "zepto.com",
    "groww.in", "jobs.netflix.com", "jobs.apple.com", "zomato.com",
    "mckinsey.com", "careers.bcg.com", "ibm.com", "publicissapient.com",
    "careers.walmart.com", "americanexpress.com", "jobs.intuit.com",
    "corporate.target.com", "dentsu.com",
)


def _job_exclusion_reason(company: str, role: str) -> str | None:
    blob = (company + " " + role).lower()
    for req in CV_PROFILE["excluded_requirements"]:
        if req in blob:
            return f"Requires {req.upper()} -- not on CV."
    for co_key, role_key, reason in CV_EXCLUSIONS:
        if co_key.lower() in company.lower() and role_key.lower() in role.lower():
            return reason
    return None


def filter_curated_for_cv(jobs: list[dict]) -> list[dict]:
  out: list[dict] = []
  for j in jobs:
    reason = _job_exclusion_reason(j["company"], j["role"])
    if reason:
      continue
    out.append(j)
  return out


def filter_deloitte_for_cv(roles: list[dict]) -> list[dict]:
  out: list[dict] = []
  for r in roles:
    reason = _job_exclusion_reason("Deloitte", r["title"])
    if reason:
      continue
    out.append(r)
  return out


def is_top_career_page_url(url: str) -> bool:
  u = (url or "").lower()
  return any(host in u for host in TOP_CAREER_PAGE_HOSTS)


# ---- Priority system ---------------------------------------------------------
P_REMOTE     = 1   # [REMOTE]
P_ABROAD     = 2   # [ABROAD]
P_BLR_HYBRID = 3   # [BLR-HYBRID]
P_BLR_ONSITE = 4   # [BLR-ONSITE]

PRIORITY_LABEL = {
    P_REMOTE:     "[REMOTE]",
    P_ABROAD:     "[ABROAD]",
    P_BLR_HYBRID: "[BLR-HYBRID]",
    P_BLR_ONSITE: "[BLR-ONSITE]",
}

PRIORITY_SECTION_TITLE = {
    P_REMOTE:     "SECTION 1 -- REMOTE / WORK-FROM-HOME OPPORTUNITIES  [SUPER PRIORITY]",
    P_ABROAD:     "SECTION 2 -- ABROAD OPPORTUNITIES (US / UK / Canada / EU / Czech Republic)",
    P_BLR_HYBRID: "SECTION 3 -- BANGALORE -- HYBRID / WFH FLEXIBILITY",
    P_BLR_ONSITE: "SECTION 4 -- BANGALORE -- FULL-TIME ON-SITE",
}

PRIORITY_DESC = {
    P_REMOTE:     "Fully remote or WFH roles -- no relocation needed. Apply immediately from anywhere in India.",
    P_ABROAD:     "International roles in US, UK, Canada, EU, Czech Republic. Begin visa and relocation prep now in parallel with applications.",
    P_BLR_HYBRID: "Bangalore-based with WFH or hybrid flexibility -- best balance of presence and flexibility.",
    P_BLR_ONSITE: "Bangalore office-based full-time roles -- strong companies, competitive packages, immediate joining.",
}

# ---- Apify config ------------------------------------------------------------
APIFY_ACTOR = "vaclavrut~linkedin-jobs-scraper"
MAX_RESULTS = 120   # ~$0.36-$0.72 total -- well under $1 budget
APIFY_BASE  = "https://api.apify.com/v2"

JOB_SEARCH_QUERIES = [
    {"keywords": "AI implementation strategist Bangalore",           "location": "Bangalore"},
    {"keywords": "GenAI implementation specialist India",              "location": "India"},
    {"keywords": "AI enablement strategist entry level",             "location": "India"},
    {"keywords": "marketing AI strategist remote India",               "location": "India"},
    {"keywords": "AI automation strategist MarTech",                   "location": "Bangalore"},
    {"keywords": "performance marketing manager Bangalore",            "location": "Bangalore"},
    {"keywords": "growth marketing AI India",                          "location": "India"},
    {"keywords": "AI GTM strategist associate India",                "location": "India"},
]

# ---- Colors ------------------------------------------------------------------
NAVY   = HexColor("#1B2D4F")
GOLD   = HexColor("#B8860B")
DARK   = HexColor("#222222")
MID    = HexColor("#555555")
LIGHT  = HexColor("#777777")
LINE   = HexColor("#DDDDDD")
GREEN  = HexColor("#1A7A4A")
BLUE   = HexColor("#2563EB")
TEAL   = HexColor("#0D7377")
PURPLE = HexColor("#7C3AED")
WHITE  = HexColor("#FFFFFF")
DGREEN = HexColor("#86BC25")   # Deloitte brand green

PRIORITY_COLOR = {
    P_REMOTE:     GREEN,
    P_ABROAD:     TEAL,
    P_BLR_HYBRID: PURPLE,
    P_BLR_ONSITE: NAVY,
}

# ---- Helper functions --------------------------------------------------------
def esc(s: str) -> str:
    """Escape & and < in plain text for reportlab Paragraph XML context."""
    return s.replace("&", "&amp;").replace("<", "&lt;")


def clean_url(url: str) -> str:
    """Escape & in URLs for use inside XML href attributes."""
    return url.replace("&", "&amp;")


def apply_link(url: str, label: str = "Apply / View Role") -> str:
    """Return reportlab XML markup for a clickable hyperlink."""
    return '<link href="' + clean_url(url) + '"><u>' + label + '</u></link>'


# ==============================================================================
# DELOITTE SPOTLIGHT DATA
# ==============================================================================
DELOITTE_ROLES = [
    {
        "priority": P_BLR_ONSITE,
        "title": "Digital Marketing Consultant",
        "location": "Bangalore, India",
        "salary": "14-24 LPA (Consultant band)",
        "description": (
            "Works with CMO-level clients on digital marketing strategy, campaign "
            "architecture, and performance analytics. Requires deep platform expertise "
            "(Meta, Google, programmatic) and strong analytical skills."
        ),
        "apply_url": "https://apply.deloitte.com/careers/SearchJobs/?3_57_3=7601",
        "search_url": "https://apply.deloitte.com/careers/SearchJobs/?3_57_3=7601",
    },
    {
        "priority": P_BLR_HYBRID,
        "title": "Growth Strategy Analyst",
        "location": "India (Hybrid / Remote-eligible)",
        "salary": "13-20 LPA",
        "description": (
            "Works on market entry, revenue growth, and go-to-market strategy "
            "engagements for Deloitte's strategy practice clients. Uses frameworks for "
            "TAM sizing, competitive analysis, and GTM planning -- directly aligned to "
            "your McKinsey-style market analysis experience."
        ),
        "apply_url": "https://apply.deloitte.com/careers/SearchJobs/Growth%20Strategy",
        "search_url": "https://apply.deloitte.com/careers/SearchJobs/Growth%20Strategy",
    },
    {
        "priority": P_BLR_HYBRID,
        "title": "Performance Marketing Analyst",
        "location": "Bangalore / Remote, India",
        "salary": "13-20 LPA",
        "description": (
            "Executes and optimises paid digital campaigns (Meta, Google, LinkedIn, "
            "programmatic) for Deloitte's marketing services clients. Requires deep "
            "campaign architecture knowledge, ROAS/CPL tracking, and audience "
            "segmentation expertise."
        ),
        "apply_url": "https://apply.deloitte.com/careers/SearchJobs/Performance%20Marketing",
        "search_url": "https://apply.deloitte.com/careers/SearchJobs/Performance%20Marketing",
    },
    {
        "priority": P_BLR_ONSITE,
        "title": "Management Consultant Analyst",
        "location": "All India (Bangalore / Mumbai / Hyderabad / Delhi)",
        "salary": "12-20 LPA (Analyst) -> 22-35 LPA (Consultant, 2 years)",
        "description": (
            "Core consulting role -- works across strategy, operations, and digital "
            "transformation engagements. Strong progression track. Your 12-step "
            "McKinsey-level market analysis + real-world client delivery experience "
            "gives you a meaningful edge in case interviews."
        ),
        "apply_url": "https://apply.deloitte.com/careers/SearchJobs/Management%20Consulting",
        "search_url": "https://apply.deloitte.com/careers/SearchJobs/Management%20Consulting",
    },
    {
        "priority": P_BLR_ONSITE,
        "title": "AI & Data Analyst -- USI Practice",
        "location": "Hyderabad / Bangalore, India",
        "salary": "13-20 LPA (Analyst band)",
        "description": (
            "Builds and deploys AI/ML models and analytics pipelines for Deloitte's "
            "US-India (USI) client base. Requires Python, ML fundamentals, and ability "
            "to translate AI findings into business strategy."
        ),
        "apply_url": "https://apply.deloitte.com/careers/SearchJobs/?3_57_3=7601&3_65_3=1050",
        "search_url": "https://apply.deloitte.com/careers/SearchJobs/?3_57_3=7601&3_65_3=1050",
    },
    {
        "priority": P_BLR_ONSITE,
        "title": "Technology Consulting Analyst",
        "location": "India (Bangalore / Hyderabad / Delhi)",
        "salary": "12-18 LPA (Analyst band)",
        "description": (
            "Advises enterprise clients on technology strategy, digital transformation "
            "roadmaps, and system implementation. Entry path into Deloitte's largest "
            "practice -- high growth to Consultant in 18-24 months."
        ),
        "apply_url": "https://apply.deloitte.com/careers/SearchJobs/Technology%20Consulting",
        "search_url": "https://apply.deloitte.com/careers/SearchJobs/Technology%20Consulting",
    },
]

DELOITTE_GENERAL_URL = "https://www2.deloitte.com/in/en/careers.html"
DELOITTE_USI_URL     = "https://apply.deloitte.com/careers/SearchJobs"

# ==============================================================================
# CURATED JOBS -- Priority-ordered
# Keys: company, priority, role, location, type, salary, url, why_fit, freshers_note
# ==============================================================================
CURATED_JOBS: list[dict] = [

    # ==========================================================================
    # PRIORITY 1 -- REMOTE / WFH
    # ==========================================================================
    {
        "company": "HubSpot",
        "priority": P_REMOTE,
        "role": "Growth Marketing Associate / Demand Generation Analyst",
        "location": "Remote (India-eligible)",
        "type": "Full-time, Remote",
        "salary": "15-22 LPA",
        "url": "https://www.hubspot.com/careers/jobs?q=marketing",
        "why_fit": "HubSpot is remote-first. Their growth marketing team needs CRM experts who have built workflows from scratch. Your HubSpot + Zoho CRM setup experience + growth marketing background is a strong match.",
        "freshers_note": "HubSpot has strong entry-level pathways and transparent compensation. Remote from India is officially supported.",
    },
    {
        "company": "Shopify",
        "priority": P_REMOTE,
        "role": "Growth Marketing Analyst / Performance Marketing Associate",
        "location": "Remote (Global)",
        "type": "Full-time, Remote",
        "salary": "CAD 65,000-90,000/yr (~39-54 LPA)",
        "url": "https://www.shopify.com/careers/search?q=growth+marketing",
        "why_fit": "Shopify is fully remote-first globally. Their growth team needs e-commerce marketing experts with AI/ML background. Your D2C + performance marketing experience is a direct fit.",
        "freshers_note": "Shopify hires remotely across time zones. LMIA-exempt Canadian work permits available. Global remote roles also posted.",
    },
    {
        "company": "Databricks",
        "priority": P_REMOTE,
        "role": "Marketing Manager -- AI Solutions / Growth Marketing",
        "location": "Remote (Global / India-eligible)",
        "type": "Full-time, Remote",
        "salary": "$70,000-$100,000/yr (~58-83 LPA)",
        "url": "https://www.databricks.com/company/careers/all-department/all-location",
        "why_fit": "Databricks is the leading AI/data intelligence platform. Their marketing team needs people who understand AI/ML deeply. Your AI pipeline engineering (LangChain, RAG, LLM via Jarvis + Iris) + performance marketing background is exceptional.",
        "freshers_note": "Databricks is remote-friendly. AI-native marketers are a rare profile they actively hunt for. Your Jarvis project demonstrates real engineering depth.",
    },
    {
        "company": "Snowflake",
        "priority": P_REMOTE,
        "role": "Digital Marketing Analyst / Growth Marketing Associate",
        "location": "Remote (Global)",
        "type": "Full-time, Remote",
        "salary": "$65,000-$95,000/yr (~54-79 LPA)",
        "url": "https://careers.snowflake.com/us/en/search-results?qcategory=Marketing",
        "why_fit": "Snowflake's marketing team markets to data engineers and AI teams -- they need marketers who speak the technical language. Your AI/ML engineering + performance marketing is exactly what they need.",
        "freshers_note": "Snowflake is remote-friendly for marketing roles. Technical background + measurable marketing results is their hiring profile.",
    },
    {
        "company": "Twilio",
        "priority": P_REMOTE,
        "role": "Growth Marketing Manager / Digital Marketing Analyst",
        "location": "Remote (Global)",
        "type": "Full-time, Remote",
        "salary": "$65,000-$90,000/yr (~54-75 LPA)",
        "url": "https://careers.twilio.com/en/listing/",
        "why_fit": "Twilio markets APIs to developers globally. Your AI/ML engineering + WhatsApp Business API implementation experience is a rare combination they value highly.",
        "freshers_note": "Twilio supports remote hiring globally. Marketing roles with API/developer marketing experience are prioritized.",
    },
    {
        "company": "Stripe",
        "priority": P_REMOTE,
        "role": "Marketing Analyst / Growth Marketing Associate",
        "location": "Remote (US / Ireland / select global)",
        "type": "Full-time, Remote",
        "salary": "$70,000-$100,000/yr (~58-83 LPA)",
        "url": "https://stripe.com/jobs/listing?teams=Marketing",
        "why_fit": "Stripe's marketing team markets to developers and startups globally. Your startup ecosystem experience (QD Prints, LogicLaunch) + AI/ML + performance marketing is a strong match.",
        "freshers_note": "Stripe is remote-friendly with offices in US, UK, Ireland, and Singapore. Strong analytical skills required.",
    },
    {
        "company": "Zoho Corporation",
        "priority": P_REMOTE,
        "role": "Digital Marketing Specialist / MarTech Analyst",
        "location": "Remote / Chennai (India-wide)",
        "type": "Full-time, Hybrid-Remote",
        "salary": "14-22 LPA",
        "url": "https://careers.zohocorp.com/jobs/Careers",
        "why_fit": "Zoho's global marketing team is distributed. Your CRM expertise (Zoho CRM is one of your core tools) + performance marketing + AI/ML is directly applicable. Internal product knowledge is a bonus.",
        "freshers_note": "Zoho promotes from within and has a strong fresher culture. Remote options are available for marketing roles across India.",
    },

    # ==========================================================================
    # PRIORITY 2 -- ABROAD
    # ==========================================================================
    # --- United States ---
    {
        "company": "Google (USA)",
        "priority": P_ABROAD,
        "role": "Associate Marketing Manager -- Growth",
        "location": "Mountain View / New York, USA",
        "type": "Full-time",
        "salary": "$85,000-$115,000/yr (~70-95 LPA)",
        "url": "https://careers.google.com/jobs/results/?q=associate+marketing+manager&location=United+States",
        "why_fit": "US-based Google marketing roles are highly competitive but accessible via campus recruitment. Your AI/ML engineering background + real-world performance results (Rs. 2.75 Cr+ pipeline on Rs. 40K test spend) differentiates you.",
        "freshers_note": "Apply through Google campus program or STEP/APM-adjacent roles. H1-B sponsorship available.",
    },
    {
        "company": "Meta (USA)",
        "priority": P_ABROAD,
        "role": "Marketing Science Analyst / Growth Marketing",
        "location": "Menlo Park / New York, USA",
        "type": "Full-time",
        "salary": "$90,000-$120,000/yr (~75-100 LPA)",
        "url": "https://www.metacareers.com/jobs/?q=marketing+science+analyst",
        "why_fit": "Meta's Marketing Science team directly uses ML to analyze ad performance. Your AI/ML degree + hands-on Meta Ads experience makes you a dual-skill hire they rarely find.",
        "freshers_note": "Apply to New Grad and University Hire tracks via metacareers.com. Strong ROAS portfolio required.",
    },
    {
        "company": "Amazon (USA)",
        "priority": P_ABROAD,
        "role": "Marketing Manager / Growth Analyst (Amazon Ads)",
        "location": "Seattle / New York, USA",
        "type": "Full-time",
        "salary": "$80,000-$110,000/yr (~65-90 LPA)",
        "url": "https://amazon.jobs/en/search?base_query=marketing+growth&loc_query=Seattle",
        "why_fit": "Amazon Ads is one of the fastest-growing ad platforms globally. Your deep knowledge of campaign architecture, CPL, and ROAS tracking is directly relevant.",
        "freshers_note": "Amazon Marketing Associate new grad pipeline is active. OPT/CPT/H1B sponsorship for international applicants.",
    },
    {
        "company": "Salesforce (USA)",
        "priority": P_ABROAD,
        "role": "Marketing Cloud Associate / Growth Marketing",
        "location": "San Francisco / New York, USA",
        "type": "Full-time",
        "salary": "$75,000-$100,000/yr (~62-83 LPA)",
        "url": "https://salesforce.wd12.myworkdayjobs.com/External_Career_Site?q=marketing+associate",
        "why_fit": "Salesforce Futureforce hires B.Tech grads at 0-2 years. CRM workflow depth from HubSpot/Zoho transfers to Marketing Cloud; AI/ML degree is a differentiator on their university hire track.",
        "freshers_note": "Futureforce = new grads / 0-2 yrs. No MBA required. H1-B sponsorship available. Apply to Associate / University Hire, not experienced Consultant.",
    },
    {
        "company": "Adobe (USA)",
        "priority": P_ABROAD,
        "role": "Digital Marketing Analyst / Marketing Science",
        "location": "San Jose / San Francisco, USA",
        "type": "Full-time",
        "salary": "$75,000-$105,000/yr (~62-87 LPA)",
        "url": "https://careers.adobe.com/us/en/search-results?qcategory=Marketing",
        "why_fit": "Adobe Experience Cloud team needs people who understand both the tool and the strategy. Your GA4 + GTM + Meta Pixel hands-on experience + AI/ML is a rare combination.",
        "freshers_note": "Adobe Kickstart program for graduates. H1-B sponsorship. Target Experience Cloud and Analytics division.",
    },
    # --- United Kingdom ---
    {
        "company": "Google (UK)",
        "priority": P_ABROAD,
        "role": "Marketing Analyst / Growth Associate",
        "location": "London, UK",
        "type": "Full-time",
        "salary": "GBP 40,000-60,000/yr (~42-63 LPA)",
        "url": "https://careers.google.com/jobs/results/?q=marketing+analyst&location=London%2C+UK",
        "why_fit": "Google London houses a major EMEA growth and performance marketing team. English fluency + AI/ML + performance background is a strong fit.",
        "freshers_note": "Google EMEA new grad hiring. UK Graduate Visa enables 2-year stay for international graduates.",
    },
    {
        "company": "Accenture Song (UK)",
        "priority": P_ABROAD,
        "role": "Digital Marketing Consultant / Marketing AI Analyst",
        "location": "London, UK",
        "type": "Full-time",
        "salary": "GBP 32,000-45,000/yr (~34-47 LPA)",
        "url": "https://www.accenture.com/gb-en/careers/jobsearch?jk=digital+marketing+london",
        "why_fit": "Accenture Song London is one of the most active digital marketing consulting practices in Europe. AI + performance marketing is their top hiring priority for 2026.",
        "freshers_note": "UK Graduate Visa (2 years, extendable). Accenture sponsors Skilled Worker visas for continuing employees.",
    },
    {
        "company": "WPP Wavemaker (UK)",
        "priority": P_ABROAD,
        "role": "Performance Marketing Executive / Analytics Graduate",
        "location": "London, UK",
        "type": "Full-time",
        "salary": "GBP 28,000-38,000/yr (~29-40 LPA)",
        "url": "https://www.groupm.com/careers/",
        "why_fit": "WPP London houses the global HQ for Wavemaker and EssenceMediacom. Your ROAS numbers stand out immediately.",
        "freshers_note": "WPP Graduate Programme (2-year rotational). UK Graduate Visa eligible. Apply 12+ months before intake.",
    },
    {
        "company": "Deloitte Digital (UK)",
        "priority": P_ABROAD,
        "role": "Analyst -- Marketing and Customer Strategy",
        "location": "London, UK",
        "type": "Full-time",
        "salary": "GBP 35,000-45,000/yr (~37-47 LPA)",
        "url": "https://jobs2.deloitte.com/uk/en/search-results?keywords=marketing+analytics+digital",
        "why_fit": "Deloitte UK's Marketing Analytics and Digital Customer practice is a core service line. AI/ML + performance marketing + strategy is their most-wanted profile.",
        "freshers_note": "Deloitte UK Graduate intake open annually. Skilled Worker visa sponsorship available.",
    },
    # --- Canada ---
    {
        "company": "Amazon (Canada)",
        "priority": P_ABROAD,
        "role": "Marketing Manager / Digital Marketing Analyst",
        "location": "Toronto, Canada",
        "type": "Full-time",
        "salary": "CAD 70,000-95,000/yr (~42-57 LPA)",
        "url": "https://amazon.jobs/en/search?base_query=marketing&loc_query=Toronto",
        "why_fit": "Amazon Canada is a major hub with strong PR/immigration pathways (Express Entry). Marketing roles are actively hiring freshers with digital skills.",
        "freshers_note": "Canada LMIA-exempt work permits for Indians. Express Entry CRS points for high-skill roles.",
    },
    {
        "company": "Shopify (Canada)",
        "priority": P_ABROAD,
        "role": "Growth Marketing Analyst -- Canada Office",
        "location": "Ottawa / Toronto, Canada",
        "type": "Full-time",
        "salary": "CAD 65,000-90,000/yr (~39-54 LPA)",
        "url": "https://www.shopify.com/careers/search?q=growth+marketing",
        "why_fit": "Shopify Canada HQ office is a top-tier destination for growth marketing roles. E-commerce marketing + AI/ML background + real ROAS numbers is their profile.",
        "freshers_note": "Canada Post-Grad Work Permit (PGWP) pathway. LMIA-exempt work permit also possible.",
    },
    {
        "company": "Deloitte Canada",
        "priority": P_ABROAD,
        "role": "Business Analyst -- Marketing Analytics / AI Consulting",
        "location": "Toronto, Canada",
        "type": "Full-time",
        "salary": "CAD 65,000-85,000/yr (~39-51 LPA)",
        "url": "https://jobs2.deloitte.com/ca/en/search-results?keywords=marketing+analytics+AI",
        "why_fit": "Deloitte Canada's AI and Digital Marketing consulting practice is one of the largest in North America. AI/ML + go-to-market strategy is their core demand.",
        "freshers_note": "Deloitte Canada sponsorship for international applicants with strong profiles. Express Entry CRS points apply.",
    },
    # --- Czech Republic ---
    {
        "company": "SAP (Prague)",
        "priority": P_ABROAD,
        "role": "Digital Marketing Specialist / Marketing Technology Analyst",
        "location": "Prague, Czech Republic",
        "type": "Full-time",
        "salary": "CZK 55,000-80,000/month (~22-32 LPA)",
        "url": "https://jobs.sap.com/search/?q=digital+marketing+specialist&location=Prague",
        "why_fit": "SAP Prague handles marketing for EMEA globally. CRM (SAP CX) + performance marketing + AI/ML is their exact profile. Prague EU Blue Card is the fastest EU visa option.",
        "freshers_note": "SAP Young Professionals Programme is Prague-based. EU Blue Card issued within 3 months. No Czech language required.",
    },
    {
        "company": "Accenture (Prague)",
        "priority": P_ABROAD,
        "role": "Digital Marketing Analyst / Marketing AI Consultant",
        "location": "Prague, Czech Republic",
        "type": "Full-time",
        "salary": "CZK 50,000-72,000/month (~20-29 LPA)",
        "url": "https://www.accenture.com/cz-en/careers/jobsearch?jk=digital+marketing+prague",
        "why_fit": "Accenture Prague is the EMEA delivery hub for the Song (marketing) practice. English-fluent candidates with performance marketing + AI skills are in high demand.",
        "freshers_note": "EU Blue Card eligible. Accenture provides relocation support. Czech language NOT required.",
    },
    {
        "company": "Oracle (Prague)",
        "priority": P_ABROAD,
        "role": "Marketing Analyst / Digital Marketing Specialist",
        "location": "Prague, Czech Republic",
        "type": "Full-time",
        "salary": "CZK 50,000-68,000/month (~20-27 LPA)",
        "url": "https://eeho.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobsearch/search?keyword=marketing+analytics&location=Prague",
        "why_fit": "Oracle's Prague office supports global marketing analytics and CX cloud operations. CRM expertise + GA4 + performance marketing experience aligns well.",
        "freshers_note": "Oracle hires freshers for its Graduate Analyst program. EU Blue Card pathway for non-EU applicants.",
    },
    {
        "company": "Amazon (Prague)",
        "priority": P_ABROAD,
        "role": "Digital Marketing Analyst / Growth Associate",
        "location": "Prague, Czech Republic",
        "type": "Full-time",
        "salary": "CZK 55,000-75,000/month (~19-26 LPA)",
        "url": "https://amazon.jobs/en/search?base_query=marketing&loc_query=Prague",
        "why_fit": "Amazon's Prague office is a major EU hub with lower competition than UK/US. EU Blue Card eligibility for high-skill roles.",
        "freshers_note": "Amazon Prague hires EMEA-facing marketing and analytics roles. Czech EU Blue Card is straightforward for non-EU applicants.",
    },

    # ==========================================================================
    # PRIORITY 3 -- BANGALORE HYBRID
    # ==========================================================================
    {
        "company": "Microsoft India",
        "priority": P_BLR_HYBRID,
        "role": "Digital Marketing Manager / Growth Marketing Associate",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "18-30 LPA",
        "url": "https://careers.microsoft.com/v2/global/en/search.html?q=digital+marketing+bangalore",
        "why_fit": "Microsoft Bangalore hires for Azure, Dynamics, LinkedIn Ads, and Microsoft Advertising marketing roles. Your SaaS marketing (LogicLaunch) + AI/ML background fits Azure SMB marketing.",
        "freshers_note": "Microsoft LEAP program and early career tracks are actively open for 2026 graduates. Hybrid work.",
    },
    {
        "company": "Salesforce India",
        "priority": P_BLR_HYBRID,
        "role": "Marketing Cloud / Growth Marketing Associate",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "16-24 LPA",
        "url": "https://salesforce.wd12.myworkdayjobs.com/External_Career_Site?q=marketing+bangalore",
        "why_fit": "Futureforce India accepts B.Tech 2026 grads (0-2 yrs). HubSpot/Zoho CRM + performance marketing maps to Marketing Cloud associate roles; AI/ML background is valued on their early-career track.",
        "freshers_note": "Target Futureforce / Associate bands only (not mid-level Consultant). Hybrid work. No MBA required.",
    },
    {
        "company": "SAP India",
        "priority": P_BLR_HYBRID,
        "role": "Marketing Analytics Associate / Digital Marketing Specialist",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "14-22 LPA",
        "url": "https://jobs.sap.com/search/?createNewAlert=false&q=marketing+analytics&locName=Bangalore",
        "why_fit": "SAP's Bangalore office runs global digital marketing for SAP CX. CRM + AI + performance marketing is their core requirement. Prague transfer opportunity after 1-2 years.",
        "freshers_note": "SAP Young Professionals Program (YPP) for fresh graduates. Hybrid work. Prague transfer possible after 1-2 years.",
    },
    {
        "company": "Razorpay",
        "priority": P_BLR_HYBRID,
        "role": "Growth Marketing Manager / Performance Marketing Lead",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "16-28 LPA",
        "url": "https://razorpay.com/jobs/",
        "why_fit": "Razorpay's growth marketing team runs performance-first campaigns for India's leading fintech. Your full-funnel campaign experience + WhatsApp API + AI/ML background is exactly their stack.",
        "freshers_note": "Razorpay has a structured early career program. Hybrid work model. Equity compensation available.",
    },
    {
        "company": "PhonePe",
        "priority": P_BLR_HYBRID,
        "role": "Digital Marketing Analyst / Performance Marketing Specialist",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "15-24 LPA",
        "url": "https://careers.phonepe.com/",
        "why_fit": "PhonePe's marketing team operates at India-scale. Meta Ads + Google Ads + full-funnel architecture at fintech scale is your exact skillset.",
        "freshers_note": "PhonePe has an active campus and off-campus hiring program. Hybrid work.",
    },
    {
        "company": "Swiggy",
        "priority": P_BLR_HYBRID,
        "role": "Growth Marketing Associate / Performance Marketing Analyst",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "14-22 LPA",
        "url": "https://careers.swiggy.com/",
        "why_fit": "Swiggy's growth team runs hyper-local performance campaigns at massive scale. Your F&amp;B client performance marketing experience + AI/ML background translates directly.",
        "freshers_note": "Swiggy has active off-campus hiring. Hybrid culture. F&amp;B + growth marketing experience is valued.",
    },
    {
        "company": "Flipkart",
        "priority": P_BLR_HYBRID,
        "role": "Marketing Manager -- Growth & Performance",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "16-26 LPA",
        "url": "https://www.flipkartcareers.com/#!/joblist",
        "why_fit": "Flipkart's marketing team handles India's largest e-commerce marketing operations. Your performance marketing + AI/ML + full-funnel campaign architecture aligns perfectly.",
        "freshers_note": "Flipkart campus hiring is very active. Hybrid work model. E-commerce marketing background is strongly valued.",
    },
    {
        "company": "Freshworks",
        "priority": P_BLR_HYBRID,
        "role": "Growth Marketing Associate / Marketing Analytics Analyst",
        "location": "Bangalore / Chennai, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "14-22 LPA",
        "url": "https://careers.freshworks.com/",
        "why_fit": "Freshworks' SaaS marketing team markets CRM and customer experience software globally. Your CRM setup experience (HubSpot, Zoho) + SaaS marketing (LogicLaunch) + AI/ML is a strong match.",
        "freshers_note": "Freshworks has an active campus program. Hybrid culture. SaaS marketing background is preferred.",
    },
    {
        "company": "Meesho",
        "priority": P_BLR_HYBRID,
        "role": "Growth Marketing Manager / Performance Marketing Lead",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "15-25 LPA",
        "url": "https://meesho.io/jobs",
        "why_fit": "Meesho is India's leading social commerce platform. Their growth marketing team runs performance campaigns at tier-2/3 city scale. Your organic + paid marketing combination is relevant.",
        "freshers_note": "Meesho has active off-campus hiring. Hybrid work. Strong growth trajectory for early-career marketers.",
    },
    {
        "company": "CRED",
        "priority": P_BLR_HYBRID,
        "role": "Digital Marketing Analyst / Performance Marketing Associate",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "14-22 LPA",
        "url": "https://careers.cred.club/",
        "why_fit": "CRED's marketing team runs highly targeted performance campaigns to premium HNI segments. Your data-first audience segmentation + Meta Ads + AI/ML background is well-aligned.",
        "freshers_note": "CRED values strong analytical and creative profiles. Hybrid work culture.",
    },
    {
        "company": "Zepto",
        "priority": P_BLR_HYBRID,
        "role": "Growth Marketing Analyst / Performance Marketing Associate",
        "location": "Mumbai / Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "14-22 LPA",
        "url": "https://www.zeptonow.com/careers",
        "why_fit": "Zepto's hyper-growth marketing team runs aggressive customer acquisition campaigns. Your performance marketing + WhatsApp automation + AI/ML background is directly relevant.",
        "freshers_note": "Zepto has rapid career growth. Hybrid work. Active off-campus hiring for growth marketing roles.",
    },
    {
        "company": "Groww",
        "priority": P_BLR_HYBRID,
        "role": "Digital Marketing Analyst / Growth Marketing Associate",
        "location": "Bangalore, India (Hybrid)",
        "type": "Full-time, Hybrid",
        "salary": "14-22 LPA",
        "url": "https://groww.in/careers",
        "why_fit": "Groww's marketing team targets India's new investor segment with data-driven campaigns. Your full-funnel + audience segmentation + AI/ML background is a strong match.",
        "freshers_note": "Groww has an active early career program. Hybrid work culture. Fintech + marketing is their preferred profile.",
    },

    # ==========================================================================
    # PRIORITY 4 -- BANGALORE ON-SITE
    # ==========================================================================
    {
        "company": "Google India",
        "priority": P_BLR_ONSITE,
        "role": "Associate Marketing Manager -- Growth & Performance",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "18-28 LPA",
        "url": "https://careers.google.com/jobs/results/?q=marketing+associate+bangalore",
        "why_fit": "Google's early-career marketing roles specifically seek AI/ML backgrounds combined with performance marketing. Your Meta + Google Ads expertise and AI/ML degree is a direct match.",
        "freshers_note": "Apply to Google campus hiring or early career programs. Also look at Associate Analyst Marketing roles.",
    },
    {
        "company": "Meta India",
        "priority": P_BLR_ONSITE,
        "role": "Marketing Science Partner / Growth Analyst",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "20-32 LPA",
        "url": "https://www.metacareers.com/jobs/?offices%5B0%5D=Bangalore&teams%5B0%5D=Marketing",
        "why_fit": "Meta's marketing science team needs people who understand ad platform ML algorithms from the inside. Your 3-year Meta Ads practitioner background + AI/ML degree is exceptionally rare.",
        "freshers_note": "Apply to New Grad and Marketing Analyst tracks. Meta Bangalore has a large growth and analytics team.",
    },
    {
        "company": "Amazon India",
        "priority": P_BLR_ONSITE,
        "role": "Marketing Manager -- Performance & Growth (AWS / Prime / Amazon Ads)",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "18-30 LPA",
        "url": "https://amazon.jobs/en/search?base_query=marketing+growth+performance&loc_query=Bangalore",
        "why_fit": "Amazon's category marketing, Amazon Ads, and Prime divisions all hire entry-level marketers with a data-first mindset. Your go-to-market and financial modeling skills align with Amazon LP Dive Deep.",
        "freshers_note": "Amazon has a structured Marketing Associate and Jr. Marketing Manager pipeline. Check Amazon Ads specifically.",
    },
    {
        "company": "Apple India",
        "priority": P_BLR_ONSITE,
        "role": "Digital Marketing Analyst",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "18-26 LPA",
        "url": "https://jobs.apple.com/en-in/search?search=marketing+analyst&sort=newest&location=bangalore-IND",
        "why_fit": "Apple's digital marketing team in Bangalore supports both India go-to-market and global campaigns. AI/ML + performance marketing background is valued.",
        "freshers_note": "Apply to Digital Marketing Analyst or Marketing Communications Specialist roles.",
    },
    {
        "company": "Netflix India",
        "priority": P_BLR_ONSITE,
        "role": "Growth Marketing Associate / Marketing Analyst",
        "location": "Bangalore / Mumbai, India",
        "type": "Full-time",
        "salary": "20-35 LPA",
        "url": "https://jobs.netflix.com/search?q=marketing+growth&location=India",
        "why_fit": "Netflix's Asia marketing team is expanding rapidly. Performance marketing + creative strategy + AI/ML is exactly their stack.",
        "freshers_note": "Netflix India hires at coordinator and analyst levels. Also look for APAC-based roles posted for Bangalore.",
    },
    {
        "company": "Zomato",
        "priority": P_BLR_ONSITE,
        "role": "Growth Marketing Manager / Performance Marketing Analyst",
        "location": "Gurugram / Bangalore, India",
        "type": "Full-time",
        "salary": "14-22 LPA",
        "url": "https://www.zomato.com/careers",
        "why_fit": "Zomato's marketing team runs India's largest food delivery growth operations. Your F&amp;B client experience + performance marketing + WhatsApp automation is directly relevant.",
        "freshers_note": "Zomato has active off-campus hiring. Strong growth culture for early-career marketers with proven results.",
    },
    {
        "company": "Adobe India",
        "priority": P_BLR_ONSITE,
        "role": "Digital Marketing Analyst / Marketing Insights Analyst",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "17-27 LPA",
        "url": "https://careers.adobe.com/us/en/search-results?qcategory=Marketing&qstate=Bangalore",
        "why_fit": "Adobe's Experience Cloud team needs people who run the tools. Your hands-on Pixel + GA4 + GTM + AI/ML background is directly applicable.",
        "freshers_note": "Adobe New Grad hiring program. Strong portfolio with campaign metrics required.",
    },
    {
        "company": "McKinsey & Company",
        "priority": P_BLR_ONSITE,
        "role": "Business Analyst (Marketing & Sales / Digital practice)",
        "location": "Bangalore / Delhi, India",
        "type": "Full-time",
        "salary": "18-24 LPA",
        "url": "https://www.mckinsey.com/careers/search-jobs?q=business+analyst+marketing",
        "why_fit": "McKinsey's marketing & sales practice and QuantumBlack AI division hire BAs with both technical (AI/ML) and commercial (GTM, growth) backgrounds. Your 12-step McKinsey-level analysis framework speaks their language.",
        "freshers_note": "McKinsey BA intake for 2026 graduates is competitive but actively open. Case interview prep is essential.",
    },
    {
        "company": "BCG (Boston Consulting Group)",
        "priority": P_BLR_ONSITE,
        "role": "Associate / Junior Consultant -- Marketing & Digital",
        "location": "Bangalore / Mumbai, India",
        "type": "Full-time",
        "salary": "18-26 LPA",
        "url": "https://careers.bcg.com/job-search-results/?keyword=associate+marketing+digital",
        "why_fit": "BCG X and BCG's Digital Advantage practice are hiring AI/ML + marketing hybrid profiles. Your real-world client delivery experience is rare for a fresher applicant.",
        "freshers_note": "Apply via BCG campus hiring or off-campus. BCG X specifically values technical + business hybrid candidates.",
    },
    {
        "company": "Accenture India (Song Practice)",
        "priority": P_BLR_ONSITE,
        "role": "Analyst -- Digital Marketing / AI & Analytics",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "9-15 LPA (Entry) -> 18-28 LPA (Consultant, 2-3 years)",
        "url": "https://www.accenture.com/in-en/careers/jobsearch?jk=digital+marketing+AI+bangalore",
        "why_fit": "Accenture Song is the world's largest marketing agency. AI/ML + performance marketing + strategy consulting is their exact hiring profile for the Analytics & AI practice.",
        "freshers_note": "Accenture Campus hiring 2026 is active. Negotiate for Analyst -- Digital not generic IT. Note: entry salary may be below 13 LPA -- negotiate up.",
    },
    {
        "company": "Deloitte India",
        "priority": P_BLR_ONSITE,
        "role": "Analyst -- Marketing Analytics / AI Consulting",
        "location": "Bangalore / Hyderabad, India",
        "type": "Full-time",
        "salary": "10-16 LPA (Analyst) -> 20-30 LPA (Consultant, 2-3 years)",
        "url": "https://jobs2.deloitte.com/in/en/search-results?keywords=marketing+analytics+AI",
        "why_fit": "Deloitte's CMO Advisory and Marketing Analytics practice works with Fortune 500 CMOs. Your financial modeling, competitive intelligence, and go-to-market experience maps directly.",
        "freshers_note": "Deloitte off-campus drives for AI/ML + marketing profiles are common. Target 13+ LPA band during negotiation.",
    },
    {
        "company": "IBM India (iX)",
        "priority": P_BLR_ONSITE,
        "role": "Digital Marketing Analyst / AI Marketing Consultant",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "9-14 LPA (Entry) -> 18-25 LPA (2-3 years)",
        "url": "https://www.ibm.com/employment/#jobs?job-category=Marketing%20%26%20Communications&country=India",
        "why_fit": "IBM's marketing AI and Watson Advertising teams need people who understand machine learning AND ad performance. Your profile is a direct match.",
        "freshers_note": "IBM campus recruiting is very active for 2026 grads. Apply to IBM iX and Watson Advertising.",
    },
    {
        "company": "Publicis Sapient India",
        "priority": P_BLR_ONSITE,
        "role": "Digital Strategy Analyst / Performance Marketing Associate",
        "location": "Bangalore / Gurugram, India",
        "type": "Full-time",
        "salary": "10-15 LPA (Entry) -> 20-28 LPA (2-3 years)",
        "url": "https://careers.publicissapient.com/jobs?q=performance+marketing+digital+strategy",
        "why_fit": "Publicis Sapient is the world's largest digital transformation agency. Their SPEED model needs exactly your skills -- marketing strategy + AI/ML + hands-on campaign execution.",
        "freshers_note": "Publicis Sapient campus hiring is very active for CS + marketing hybrid profiles. Starting salary negotiable upward with portfolio evidence.",
    },
    {
        "company": "American Express India",
        "priority": P_BLR_ONSITE,
        "role": "Digital Marketing Analyst / Customer Acquisition Analyst",
        "location": "Bangalore / Gurugram, India",
        "type": "Full-time",
        "salary": "16-24 LPA",
        "url": "https://aexp.eightfold.ai/careers?query=digital+marketing+analyst",
        "why_fit": "AmEx India's digital marketing and customer acquisition team runs USD-budgeted campaigns globally. Performance marketing + CRM + funnel experience is exactly what they hire for.",
        "freshers_note": "AmEx has an active campus program. Strong preference for AI/CS + business hybrid profiles.",
    },
    {
        "company": "Intuit India",
        "priority": P_BLR_ONSITE,
        "role": "Growth Marketing Manager / Product Marketing Analyst",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "18-28 LPA",
        "url": "https://jobs.intuit.com/search-jobs/marketing+growth/india",
        "why_fit": "Intuit (QuickBooks, Mailchimp, TurboTax) runs a major growth and product marketing function from Bangalore. SaaS marketing experience (LogicLaunch) + AI/ML is a strong fit.",
        "freshers_note": "Intuit campus hiring values problem-solvers with business impact. Salary is USD-benchmarked.",
    },
    {
        "company": "Target India",
        "priority": P_BLR_ONSITE,
        "role": "Marketing Technology Analyst / Digital Growth Associate",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "17-26 LPA (USD-benchmarked)",
        "url": "https://india.target.com/careers/search-jobs?q=marketing+analytics",
        "why_fit": "Target India's tech hub runs global digital marketing and analytics for Target US. Marketing technology + AI + analytics is their core requirement.",
        "freshers_note": "Target India campus hiring is active for AI/CS graduates. Marketing technology roles are less competitive than pure tech roles.",
    },
    {
        "company": "Walmart Global Tech India",
        "priority": P_BLR_ONSITE,
        "role": "Associate Product Manager / Marketing Analytics Analyst",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "18-30 LPA (USD-benchmarked)",
        "url": "https://careers.walmart.com/results?q=marketing+analytics+associate&a=Walmart+Global+Tech",
        "why_fit": "Walmart Global Tech Graduate Hire / APM tracks accept B.Tech CS (AI/ML) at 0-2 years. Your marketing analytics, GTM, and funnel work (Rs. 2.75 Cr+ pipeline on Rs. 40K test spend, unit economics) fits Marketing Analytics Analyst better than a senior PM role.",
        "freshers_note": "Apply only to Graduate Hire, APM, or Marketing Analytics Analyst postings (0-2 yrs). Skip roles asking 3+ years PM experience.",
    },
    {
        "company": "WPP India (GroupM / Wavemaker)",
        "priority": P_BLR_ONSITE,
        "role": "Performance Marketing Executive / Programmatic Analyst",
        "location": "Bangalore / Mumbai, India",
        "type": "Full-time",
        "salary": "8-14 LPA (Entry) -> 20-30 LPA (3-5 years)",
        "url": "https://www.groupm.com/careers/",
        "why_fit": "GroupM is the world's largest media investment company. Their performance marketing divisions handle FAANG and Fortune 500 ad spend. Your ROAS results make you stand out.",
        "freshers_note": "GroupM hires aggressively for performance marketing roles. Note: entry salary may be below 13 LPA -- negotiate up.",
    },
    {
        "company": "Dentsu India (iProspect / Merkle)",
        "priority": P_BLR_ONSITE,
        "role": "Performance Marketing Analyst / Growth Analyst",
        "location": "Bangalore, India",
        "type": "Full-time",
        "salary": "9-15 LPA (Entry) -> 16-24 LPA (2-3 years)",
        "url": "https://careers.dentsu.com/en/search-results?keyword=performance+marketing+bangalore",
        "why_fit": "Dentsu's iProspect and Merkle divisions are pure performance marketing. Data-driven CPL and ROAS work is their daily operation.",
        "freshers_note": "Dentsu internship-to-hire pathways are common. Merkle India values analytics + performance marketing freshers.",
    },
]

# ---- Role taxonomy -----------------------------------------------------------
ROLE_TAXONOMY = {
    "AI Consulting & Strategy": [
        "AI Marketing Consultant",
        "AI Strategy Analyst",
        "Marketing AI Analyst",
        "Digital Transformation Consultant",
        "QuantumBlack Associate (McKinsey)",
        "AI & Analytics Consultant (Deloitte / Accenture)",
        "Marketing Technology Consultant",
        "Customer Intelligence Analyst",
    ],
    "Performance Marketing": [
        "Performance Marketing Analyst",
        "Performance Marketing Executive",
        "Paid Media Analyst",
        "Programmatic Advertising Analyst",
        "Search Engine Marketing (SEM) Analyst",
        "Paid Social Media Analyst",
        "Media Buying Analyst",
        "Campaign Analytics Specialist",
    ],
    "Growth Marketing": [
        "Growth Marketing Associate",
        "Growth Marketing Manager (Entry)",
        "Demand Generation Analyst",
        "User Acquisition Analyst",
        "Growth Analyst",
        "Lifecycle Marketing Analyst",
        "Retention Marketing Analyst",
        "Conversion Rate Optimization (CRO) Analyst",
    ],
    "Digital Strategy & GTM": [
        "Digital Marketing Analyst",
        "Digital Marketing Strategist",
        "Go-To-Market Analyst",
        "Marketing Strategy Analyst",
        "Brand Strategy Analyst",
        "Market Research Analyst",
        "Competitive Intelligence Analyst",
        "Product Marketing Analyst",
    ],
    "Marketing Analytics & Data": [
        "Marketing Analytics Analyst",
        "Marketing Data Analyst",
        "Marketing Science Analyst",
        "Business Intelligence Analyst (Marketing)",
        "Customer Analytics Analyst",
        "Marketing Insights Analyst",
        "Attribution Analyst",
        "Marketing Mix Modelling Analyst",
    ],
    "MarTech & Automation": [
        "Marketing Technology Specialist",
        "Marketing Automation Analyst",
        "CRM Marketing Analyst",
        "Marketing Operations Analyst",
        "Email & WhatsApp Marketing Specialist",
        "CDP & Data Platform Analyst",
        "MarTech Implementation Analyst",
        "Lead Generation & CRM Specialist",
    ],
}

# ---- Profile match table data ------------------------------------------------
PROFILE_MATCH = [
    ["Meta Ads + Google Ads  |  Rs. 2.75 Cr+ pipeline on Rs. 40K test spend, Rs.266 CPL",       "Performance Marketing Manager",   "Google, Meta, Razorpay, Flipkart, PhonePe"],
    ["AI Pipeline Engineering  |  Jarvis (LangChain, RAG)",   "AI Consultant / MarTech Analyst", "Databricks, Snowflake, Twilio, HubSpot, Deloitte"],
    ["Iris AI Desktop  |  TensorFlow.js, face-api.js, Groq",  "AI Marketing / MarTech Analyst", "Meta, Amazon, Adobe, Databricks, Deloitte Digital"],
    ["CRM Setup  |  HubSpot, Zoho + workflow automation",   "Marketing Technology Analyst",    "Salesforce, HubSpot, SAP, Freshworks, Zoho, Deloitte"],
    ["12-Step Market Analysis + GTM + Unit Economics",         "Strategy Analyst / BA",           "McKinsey, BCG, Deloitte, Accenture"],
    ["Full-funnel Architecture  |  TOF-MOF-BOF-RTG",          "Growth Marketing Manager",        "Swiggy, Zepto, CRED, Amazon Ads, Deloitte USI"],
    ["Founder + Rs.5-7Cr Pipeline  |  Rs. 2.75 Cr+ pipeline on Rs. 40K test spend",             "Growth / Strategy Analyst",       "Google, Meta, WPP, Publicis, Deloitte"],
    ["SaaS Marketing  |  LogicLaunch, Nearline, EdTech",       "Product Marketing Analyst",       "Intuit, Microsoft, SAP, Adobe"],
    ["Local SEO + GBP + AEO/GEO  |  Zero-budget growth",      "Digital Marketing Lead",          "Google, HubSpot, Zoho, Freshworks"],
    ["n8n / Make.com Automation + Lead Flow Pipelines",        "Marketing Ops Analyst",           "Twilio, Stripe, HubSpot, Freshworks"],
]

# ---- Application tips --------------------------------------------------------
APP_TIPS = [
    (
        "Lead with numbers -- always",
        "Your Rs. 2.75 Cr+ pipeline on Rs. 40K test spend, Rs.266 CPL, and 51% lead qualification rate are your strongest assets. "
        "Open every cover letter and application with one of these numbers in the first sentence. "
        "Most freshers have zero proof of commercial impact -- you have Rs.5-7 Crore in revenue generated."
    ),
    (
        "Position yourself as an AI-native marketer",
        "Very few performance marketers have an AI/ML engineering background. "
        "Frame your AI/ML degree as the reason your campaigns outperform -- "
        "I understand why the Meta algorithm makes the decisions it does, at a machine learning level. "
        "Your Jarvis and Iris AI projects are proof of applied AI engineering, not just academic knowledge."
    ),
    (
        "For Remote roles -- apply first, apply now",
        "Remote-first companies like HubSpot, Shopify, Databricks, and Snowflake are your highest-leverage "
        "opportunities. No visa, no relocation -- just results. Apply immediately with a results-first resume. "
        "Your Rs. 2.75 Cr+ pipeline on Rs. 40K test spend result and AI engineering depth will stand out in any global remote applicant pool."
    ),
    (
        "For Abroad roles -- start visa prep in parallel",
        "US H1-B applications open in April. UK Graduate Visa is post-graduation eligible. "
        "Canadian roles via LMIA are year-round. Czech EU Blue Card is the fastest EU path. "
        "Start the process NOW -- do not wait until you receive an offer."
    ),
    (
        "Target FAANG via campus or referrals",
        "For Google, Meta, Amazon, and Apple -- the fastest paths are: (1) campus recruiting "
        "through Presidency University's placement cell, (2) LinkedIn referrals from people "
        "already at those companies, (3) direct application to their careers portal with "
        "a tailored cover letter citing your ROAS metrics."
    ),
    (
        "Negotiate for the right salary band",
        "As a fresher with proof-of-work (actual client ROAS, not just internship certificates), "
        "you have leverage. Target the top of the salary band, not the midpoint. "
        "Your Indium Group results (Rs.26.5L savings for a client) are a negotiation asset -- "
        "most freshers have zero client impact to show."
    ),
    (
        "LinkedIn is your best inbound channel",
        "Post a case study about your Rs. 2.75 Cr+ pipeline on Rs. 40K test spend result immediately. "
        "Tag it with #PerformanceMarketing #GrowthMarketing #AI #RealEstate. "
        "Recruiters at these companies are actively searching LinkedIn for "
        "performance marketing + AI profiles. Your headline plus that post will do the work."
    ),
]


# ==============================================================================
# APIFY SCRAPER
# ==============================================================================
def run_apify_scrape(token: str) -> list[dict]:
    """Run LinkedIn jobs scraper on Apify -- capped to MAX_RESULTS for budget."""
    results: list[dict] = []
    per_query = MAX_RESULTS // len(JOB_SEARCH_QUERIES)
    for q in JOB_SEARCH_QUERIES:
        payload = {
            "searchTerms": [q["keywords"]],
            "location":    q["location"],
            "maxResults":  per_query,
            "scrapeJobDetails": False,
        }
        url  = f"{APIFY_BASE}/acts/{APIFY_ACTOR}/run-sync-get-dataset-items?token={token}"
        data = json.dumps(payload).encode("utf-8")
        req  = Request(url, data=data,
                       headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urlopen(req, timeout=120) as resp:
                items = json.loads(resp.read().decode("utf-8"))
                if isinstance(items, list):
                    results.extend(items[:per_query])
                print(f"  Apify [{q['keywords']}]: {len(items)} results")
        except (URLError, HTTPError) as exc:
            print(f"  Apify query failed ({exc}) -- continuing.")
    return results


def classify_live_job(j: dict) -> int:
    """Classify a scraped job into a priority bucket based on location string."""
    loc = (j.get("location") or "").lower()
    if any(kw in loc for kw in ("remote", "wfh", "work from home", "anywhere")):
        return P_REMOTE
    abroad_kw = (
        "usa", "united states", "new york", "san francisco", "seattle",
        "london", "uk", "united kingdom", "toronto", "canada", "vancouver",
        "prague", "czech", "berlin", "amsterdam", "singapore", "australia",
        "europe", "germany", "france", "netherlands", "ireland",
    )
    if any(kw in loc for kw in abroad_kw):
        return P_ABROAD
    return P_BLR_ONSITE


# ==============================================================================
# PDF STYLES
# ==============================================================================
def pdf_styles() -> dict:
    base = dict(fontName="JG-Regular", fontSize=9.5, leading=13.5, textColor=DARK)
    return {
        "title": ParagraphStyle("title", fontName="JG-Bold", fontSize=20,
                                leading=26, textColor=NAVY, spaceAfter=3),
        "subtitle": ParagraphStyle("subtitle", fontName="JG-Regular", fontSize=11,
                                   leading=15, textColor=MID, spaceAfter=2),
        "meta": ParagraphStyle("meta", fontName="JG-Italic", fontSize=9,
                               leading=12, textColor=LIGHT, spaceAfter=6),
        # Section headers per priority
        "section":        ParagraphStyle("section",        fontName="JG-Bold", fontSize=11,
                                         leading=15, textColor=NAVY,   spaceBefore=8, spaceAfter=3),
        "section_remote": ParagraphStyle("section_remote", fontName="JG-Bold", fontSize=11,
                                         leading=15, textColor=GREEN,  spaceBefore=8, spaceAfter=3),
        "section_abroad": ParagraphStyle("section_abroad", fontName="JG-Bold", fontSize=11,
                                         leading=15, textColor=TEAL,   spaceBefore=8, spaceAfter=3),
        "section_hybrid": ParagraphStyle("section_hybrid", fontName="JG-Bold", fontSize=11,
                                         leading=15, textColor=PURPLE, spaceBefore=8, spaceAfter=3),
        "section_onsite": ParagraphStyle("section_onsite", fontName="JG-Bold", fontSize=11,
                                         leading=15, textColor=NAVY,   spaceBefore=8, spaceAfter=3),
        "section_deloitte": ParagraphStyle("section_deloitte", fontName="JG-Bold", fontSize=12,
                                           leading=16, textColor=DGREEN, spaceBefore=8, spaceAfter=3),
        "subsection": ParagraphStyle("subsection", fontName="JG-Bold", fontSize=10,
                                     leading=13, textColor=MID, spaceBefore=5, spaceAfter=2),
        "company": ParagraphStyle("company", fontName="JG-Bold", fontSize=10.5,
                                  leading=14, textColor=DARK, spaceBefore=6, spaceAfter=0),
        "role": ParagraphStyle("role", fontName="JG-Italic", fontSize=10,
                               leading=13, textColor=BLUE, spaceAfter=1),
        "detail": ParagraphStyle("detail", fontName="JG-Regular", fontSize=9.5,
                                 leading=13.5, textColor=DARK, leftIndent=8, spaceAfter=1),
        "bullet": ParagraphStyle("bullet", fontName="JG-Regular", fontSize=9.5,
                                 leading=13.5, textColor=DARK, leftIndent=12,
                                 firstLineIndent=-12, spaceAfter=1),
        "link": ParagraphStyle("link", fontName="JG-Regular", fontSize=9.5,
                               leading=13, textColor=BLUE, leftIndent=8, spaceAfter=1),
        "taxonomy_cat": ParagraphStyle("taxonomy_cat", fontName="JG-Bold", fontSize=10,
                                       leading=14, textColor=DARK, spaceBefore=4, spaceAfter=1),
        "taxonomy_item": ParagraphStyle("taxonomy_item", fontName="JG-Regular", fontSize=9.5,
                                        leading=13, textColor=MID, leftIndent=10, spaceAfter=1),
        "live_job": ParagraphStyle("live_job", fontName="JG-Regular", fontSize=9.5,
                                   leading=13, textColor=DARK, leftIndent=8, spaceAfter=1),
        "note": ParagraphStyle("note", fontName="JG-Italic", fontSize=9,
                               leading=12, textColor=LIGHT, spaceAfter=4),
        "table_hdr": ParagraphStyle("table_hdr", fontName="JG-Bold", fontSize=9,
                                    leading=12, textColor=WHITE),
        "table_cell": ParagraphStyle("table_cell", fontName="JG-Regular", fontSize=9,
                                     leading=12, textColor=DARK),
        "deloitte_role_title": ParagraphStyle("deloitte_role_title", fontName="JG-Bold",
                                              fontSize=10, leading=13, textColor=DARK,
                                              spaceBefore=5, spaceAfter=0),
        "deloitte_desc": ParagraphStyle("deloitte_desc", fontName="JG-Regular", fontSize=9.5,
                                        leading=13, textColor=DARK, leftIndent=8, spaceAfter=1),
        "deloitte_link": ParagraphStyle("deloitte_link", fontName="JG-Regular", fontSize=9.5,
                                        leading=13, textColor=BLUE, leftIndent=8, spaceAfter=1),
    }


def section_header(title: str, s: dict, style_key: str = "section") -> list:
    line_color_map = {
        "section":          LINE,
        "section_remote":   HexColor("#C6F6D5"),
        "section_abroad":   HexColor("#B2EBF2"),
        "section_hybrid":   HexColor("#E9D8FD"),
        "section_onsite":   HexColor("#DBEAFE"),
        "section_deloitte": HexColor("#C8E6C9"),
    }
    lc = line_color_map.get(style_key, LINE)
    return [
        Spacer(1, 2 * mm),
        Paragraph(title.upper(), s[style_key]),
        HRFlowable(width="100%", thickness=0.8, color=lc, spaceAfter=3),
    ]


def render_curated_job(j: dict, s: dict) -> list:
    label        = PRIORITY_LABEL[j["priority"]]
    salary_text  = j["salary"] if j["salary"] else "(Salary TBD - verify before applying)"
    block = [
        Paragraph(label + "  " + esc(j["company"]), s["company"]),
        Paragraph(esc(j["role"]), s["role"]),
        Paragraph(
            "Location: " + esc(j["location"]) + "  |  Type: " + esc(j["type"]) +
            "  |  Salary: " + esc(salary_text),
            s["detail"]
        ),
        Paragraph("->  " + apply_link(j["url"]), s["link"]),
        Paragraph("Why it fits: " + esc(j["why_fit"]), s["bullet"]),
        Paragraph("Fresher note: " + esc(j["freshers_note"]), s["bullet"]),
        Spacer(1, 2 * mm),
    ]
    return [KeepTogether(block)]


def render_live_job(j: dict, priority: int, s: dict) -> list:
    label    = PRIORITY_LABEL[priority]
    title    = esc(j.get("title") or j.get("jobTitle") or "N/A")
    company  = esc(j.get("company") or j.get("companyName") or "N/A")
    location = esc(j.get("location") or "N/A")
    url      = j.get("jobUrl") or j.get("url") or j.get("applyUrl") or ""
    posted   = esc(str(j.get("postedAt") or j.get("publishedAt") or ""))
    salary   = esc(str(j.get("salary") or "(Salary TBD - verify before applying)"))
    lines = [
        Paragraph(label + "  " + company + " -- " + title, s["live_job"]),
        Paragraph("  Location: " + location + "  |  Posted: " + posted +
                  "  |  Salary: " + salary, s["note"]),
    ]
    if url:
        lines.append(Paragraph("  ->  " + apply_link(url), s["link"]))
    lines.append(Spacer(1, 1 * mm))
    return lines


def build_deloitte_section(s: dict, deloitte_roles: list[dict]) -> list:
    """Build the Deloitte Spotlight section flowables."""
    story: list = []
    story += section_header("== DELOITTE SPOTLIGHT == Special Focus: Big-4 Consulting Opportunities", s, "section_deloitte")

    story.append(Paragraph(
        "Deloitte is a global Big-4 consulting firm with active hiring across AI, Digital Marketing, "
        "Strategy, and Technology Consulting. Your profile -- AI pipeline engineering (Jarvis + Iris), "
        "Rs. 2.75 Cr+ pipeline on Rs. 40K test spend performance marketing, McKinsey-style 12-step market analysis, and founder experience "
        "-- is an exceptional match for Deloitte's consulting analyst tracks.",
        s["detail"]
    ))
    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph(
        "Why Deloitte specifically: Deloitte's CMO Advisory practice, Deloitte Digital India, and the "
        "USI (US-India) AI & Analytics practice all hire AI + marketing hybrid profiles. Your Kun Rolls "
        "(27 franchise deals, Rs.2.45 Cr revenue), Indium Group (Rs. 2.75 Cr+ pipeline on Rs. 40K test spend, Rs.2.75 Cr pipeline), "
        "RoboPrenr (Rs.19L revenue, zero ad spend), and QD Prints (500+ clients) experience maps "
        "directly to their case-based client delivery model.",
        s["bullet"]
    ))
    story.append(Spacer(1, 3 * mm))

    # General links bar
    story.append(Paragraph(
        "Deloitte India Careers: " +
        apply_link(DELOITTE_GENERAL_URL, "www.deloitte.com/in/en/careers") +
        "     |     Deloitte USI Job Search: " +
        apply_link(DELOITTE_USI_URL, "apply.deloitte.com"),
        s["deloitte_link"]
    ))
    story.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#C8E6C9"), spaceAfter=4))
    story.append(Spacer(1, 1 * mm))

    # Each Deloitte role
    for r in deloitte_roles:
        label       = PRIORITY_LABEL[r["priority"]]
        salary_text = r["salary"] if r["salary"] else "(Salary TBD - verify before applying)"
        block = [
            Paragraph(
                label + "  " + esc(r["title"]) +
                "  |  " + esc(r["location"]) +
                "  |  Salary: " + esc(salary_text),
                s["deloitte_role_title"]
            ),
            Paragraph("Description: " + esc(r["description"]), s["deloitte_desc"]),
            Paragraph(
                "Apply: " + apply_link(r["apply_url"]) +
                "     Search: " + apply_link(r["search_url"], "Deloitte careers search"),
                s["deloitte_link"]
            ),
            HRFlowable(width="95%", thickness=0.4, color=LINE, spaceAfter=2),
        ]
        story.append(KeepTogether(block))

    return story


def build_profile_match_table(s: dict) -> list:
    cw = (210 - 36) * mm
    col_widths = [cw * 0.34, cw * 0.24, cw * 0.42]
    header = [
        Paragraph("Skill / Project", s["table_hdr"]),
        Paragraph("Target Role", s["table_hdr"]),
        Paragraph("Top Companies", s["table_hdr"]),
    ]
    rows = [[Paragraph(c, s["table_cell"]) for c in row] for row in PROFILE_MATCH]
    table_data = [header] + rows

    style_cmds = [
        ("BACKGROUND",   (0, 0), (-1, 0),  NAVY),
        ("GRID",         (0, 0), (-1, -1), 0.5,  LINE),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("LEFTPADDING",  (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(table_data)):
        bg = HexColor("#F5F5F5") if i % 2 == 0 else HexColor("#FFFFFF")
        style_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))

    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle(style_cmds))
    return [t]


# ==============================================================================
# MAIN PDF BUILD
# ==============================================================================
def build_pdf(live_jobs: list[dict], curated_jobs: list[dict], deloitte_roles: list[dict]) -> None:
    s   = pdf_styles()
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="Job Opportunities Guide -- V. Sai Kavshik",
        author="V. Sai Kavshik",
        subject="Performance Marketing | AI Engineering | Remote | Abroad | Deloitte Spotlight",
    )

    story: list = []
    now = datetime.now(timezone.utc).strftime("%d %B %Y")

    # ---- COVER ---------------------------------------------------------------
    story += [
        Paragraph("Job Opportunities Guide", s["title"]),
        Paragraph(
            "V. Sai Kavshik -- Performance Marketing | Growth Marketing | AI Engineering | AI Consulting",
            s["subtitle"]
        ),
        Paragraph(
            "Generated: " + now + "  |  "
            "Target: 13+ LPA India / USD equivalent abroad  |  "
            "Priority: [REMOTE] -> [ABROAD] -> [BLR-HYBRID] -> [BLR-ONSITE]",
            s["meta"]
        ),
        Paragraph(
            "Profile filter: 0-2 years experience  |  B.Tech CS AI/ML only (no MBA roles)  |  "
            "CV-aligned (Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf)  |  Top-company career pages only",
            s["meta"]
        ),
        Paragraph(
            "Profile: B.Tech CS AI/ML (Presidency University, 2022-2026)  |  "
            "Founder: QD Prints LLP, QD & Co  |  "
            "AI Projects: Jarvis (Autonomous AI Daemon) + Iris (AI Desktop Assistant)  |  "
            "Best result: Rs. 2.75 Cr+ pipeline on Rs. 40K test spend on Rs.40,000 ad spend (14-day test)",
            s["meta"]
        ),
        HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=6),
    ]

    # ---- ROLE TAXONOMY -------------------------------------------------------
    story += section_header(
        "Applicable Job Title Taxonomy (40+ Roles to Apply For)", s
    )
    story.append(Paragraph(
        "All roles below are relevant given your B.Tech CS (AI/ML) + 3-year performance marketing "
        "practitioner background + founder experience. Apply broadly across this taxonomy.",
        s["detail"]
    ))
    story.append(Spacer(1, 3 * mm))
    for category, roles in ROLE_TAXONOMY.items():
        story.append(Paragraph(category, s["taxonomy_cat"]))
        for r in roles:
            story.append(Paragraph("->  " + r, s["taxonomy_item"]))
        story.append(Spacer(1, 1 * mm))

    story.append(PageBreak())

    # ---- DELOITTE SPOTLIGHT --------------------------------------------------
    story.extend(build_deloitte_section(s, deloitte_roles))
    story.append(PageBreak())

    # ---- PRIORITY SECTIONS 1-4 -----------------------------------------------
    curated_by_priority: dict[int, list] = {}
    for j in curated_jobs:
        curated_by_priority.setdefault(j["priority"], []).append(j)

    live_by_priority: dict[int, list] = {}
    for j in live_jobs:
        p = classify_live_job(j)
        live_by_priority.setdefault(p, []).append(j)

    section_style_keys = {
        P_REMOTE:     "section_remote",
        P_ABROAD:     "section_abroad",
        P_BLR_HYBRID: "section_hybrid",
        P_BLR_ONSITE: "section_onsite",
    }

    for priority in [P_REMOTE, P_ABROAD, P_BLR_HYBRID, P_BLR_ONSITE]:
        curated   = curated_by_priority.get(priority, [])
        live      = live_by_priority.get(priority, [])
        style_key = section_style_keys[priority]

        story += section_header(PRIORITY_SECTION_TITLE[priority], s, style_key)
        story.append(Paragraph(PRIORITY_DESC[priority], s["detail"]))
        story.append(Spacer(1, 2 * mm))

        if live:
            story.append(Paragraph(
                "Live Scraped Jobs via LinkedIn Apify (" + str(len(live)) + " results)",
                s["subsection"]
            ))
            story.append(Spacer(1, 1 * mm))
            for j in live:
                story.extend(render_live_job(j, priority, s))

        if curated:
            if live:
                story.append(Spacer(1, 2 * mm))
                story.append(Paragraph(
                    "Curated Direct-Apply Links (" + str(len(curated)) + " roles)",
                    s["subsection"]
                ))
                story.append(Spacer(1, 1 * mm))
            for j in curated:
                story.extend(render_curated_job(j, s))

        story.append(PageBreak())

    # ---- SECTION 5: PROFILE MATCH SUMMARY -----------------------------------
    story += section_header("SECTION 5 -- CANDIDATE PROFILE MATCH SUMMARY", s)
    story.append(Paragraph(
        "Mapping your specific skills and projects to target roles and companies. "
        "Use this when writing cover letters -- lead with the matching skill.",
        s["detail"]
    ))
    story.append(Spacer(1, 3 * mm))
    story.extend(build_profile_match_table(s))
    story.append(PageBreak())

    # ---- SECTION 6: APPLICATION TIPS ----------------------------------------
    story += section_header("SECTION 6 -- APPLICATION STRATEGY & TIPS", s)
    for tip_title, tip_body in APP_TIPS:
        story.append(Paragraph("->  " + tip_title, s["taxonomy_cat"]))
        story.append(Paragraph(tip_body, s["bullet"]))
        story.append(Spacer(1, 2 * mm))

    doc.build(story)
    print("PDF generated: " + str(OUT))


# ==============================================================================
# MAIN
# ==============================================================================
def main() -> None:
    token: str     = os.environ.get("APIFY_API_TOKEN", "").strip()
    live_jobs: list[dict] = []

    curated_jobs   = filter_curated_for_cv(CURATED_JOBS)
    deloitte_roles = filter_deloitte_for_cv(DELOITTE_ROLES)

    if token:
        print("Apify token found. Running live scrape (budget cap ~$0.90)...")
        scraped = run_apify_scrape(token)
        # Keep only listings whose apply URL is a top-company career page
        live_jobs = [
            j for j in scraped
            if is_top_career_page_url(
                j.get("jobUrl") or j.get("url") or j.get("applyUrl") or ""
            )
        ]
        print("Total live jobs scraped: " + str(len(scraped)))
        print("Career-page live jobs kept: " + str(len(live_jobs)))
        est = len(scraped) * 0.006
        print("Estimated Apify cost: ~$" + f"{est:.2f}" + " (at $0.006/result max)")
    else:
        print("APIFY_API_TOKEN not set -- using curated list only (no Apify cost).")

    curated_counts: dict[int, int] = {}
    for j in curated_jobs:
        p = j["priority"]
        curated_counts[p] = curated_counts.get(p, 0) + 1

    print("\nCV-filtered curated jobs by priority:")
    for p in sorted(curated_counts):
        print("  " + PRIORITY_LABEL[p] + ": " + str(curated_counts[p]) + " roles")
    print("  Deloitte Spotlight (CV-filtered): " + str(len(deloitte_roles)) + " roles")
    removed = len(CURATED_JOBS) - len(curated_jobs)
    if removed:
        print("  Removed " + str(removed) + " curated roles (outside CV / 0-2y bracket).")

    build_pdf(live_jobs, curated_jobs, deloitte_roles)

    size_kb = OUT.stat().st_size / 1024
    print("\nOutput: " + str(OUT))
    print("File size: " + f"{size_kb:.1f}" + " KB")
    if size_kb < 50:
        print("WARNING: PDF is under 50 KB -- check for missing content.")


if __name__ == "__main__":
    main()
