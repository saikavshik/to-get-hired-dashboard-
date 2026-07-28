#!/usr/bin/env python3
"""Priority-company AI GTM and growth-operator opportunity scraper."""

from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
APP = Path(__file__).resolve().parent
PORTAL_MANIFEST = APP / "portal_jobs_manifest.json"
REPORT = APP / "priority_ai_growth_scrape_report.json"
LIVE_ROOT = ROOT / "Job portal applications"
STANDARD_CV = ROOT / "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"

sys.path.insert(0, str(APP))
from job_inventory import slugify  # noqa: E402

NOW = datetime.now(timezone.utc).isoformat()
ID_START = 4001

PRIORITY_ROLES = [
    {
        "co": "OpenAI",
        "role": "GTM Enablement Lead",
        "region": "India - Remote",
        "loc": "REMOTE",
        "url": "https://openai.com/careers/search/",
        "source_portal": "OpenAI Careers",
        "priority_group": "global_ai",
        "match_level": "profile_match",
        "notes": "India-remote GTM enablement role. Strong match to AI GTM systems, research automation, CRM workflows, seller enablement, and AI-assisted GTM operations.",
    },
    {
        "co": "OpenAI",
        "role": "Growth Marketing, Creative System and Optimization",
        "region": "San Francisco / New York City",
        "loc": "ABROAD",
        "url": "https://openai.com/careers/growth-marketing-creative-system-and-optimization-san-francisco/",
        "source_portal": "OpenAI Careers",
        "priority_group": "global_ai",
        "match_level": "profile_match",
        "notes": "Growth role across performance marketing, AI-powered workflows, in-product optimization, insights, experimentation, and creative ops engineering.",
    },
    {
        "co": "OpenAI",
        "role": "GTM Growth Product Manager, Agentic Systems",
        "region": "San Francisco",
        "loc": "ABROAD",
        "url": "https://openai.com/careers/gtm-growth-product-manager-agentic-systems-san-francisco/",
        "source_portal": "OpenAI Careers",
        "priority_group": "global_ai",
        "match_level": "stretch_match",
        "notes": "Excellent profile direction for AI GTM systems, lead capture, prioritization, routing, attribution, and revenue workflows; marked stretch because role asks for deeper PM experience.",
    },
    {
        "co": "OpenAI",
        "role": "Developer Marketing Lead, India",
        "region": "India - Remote",
        "loc": "REMOTE",
        "url": "https://openai.com/careers/developer-marketing-lead-india-india-remote/",
        "source_portal": "OpenAI Careers",
        "priority_group": "global_ai",
        "match_level": "stretch_match",
        "notes": "India AI/developer GTM role involving growth, startups, partnerships, and applied AI ecosystems; marked stretch because it appears senior.",
    },
    {
        "co": "Anthropic",
        "role": "Startup Partnerships - India",
        "region": "Bangalore, India",
        "loc": "BLR-HYBRID",
        "url": "https://www.anthropic.com/careers/jobs",
        "source_portal": "Anthropic Careers",
        "priority_group": "global_ai",
        "match_level": "profile_match",
        "notes": "India startup partnerships role. Strong fit for founder-led GTM, startup ecosystem research, AI adoption, CRM/outreach systems, and revenue experimentation.",
    },
    {
        "co": "Anthropic",
        "role": "Product Manager, GTM Experiences",
        "region": "San Francisco / New York City",
        "loc": "ABROAD",
        "url": "https://www.anthropic.com/careers/jobs",
        "source_portal": "Anthropic Careers",
        "priority_group": "global_ai",
        "match_level": "stretch_match",
        "notes": "High-alignment AI GTM product role around Claude GTM experiences; marked stretch because PM level may require more product ownership.",
    },
    {
        "co": "Anthropic",
        "role": "Product Manager, API Growth",
        "region": "San Francisco / New York City / Seattle",
        "loc": "ABROAD",
        "url": "https://www.anthropic.com/careers/jobs",
        "source_portal": "Anthropic Careers",
        "priority_group": "global_ai",
        "match_level": "stretch_match",
        "notes": "API growth role that fits product-growth, developer adoption, experimentation, and AI workflow positioning; marked stretch.",
    },
    {
        "co": "Anthropic",
        "role": "Data Scientist, GTM",
        "region": "New York City / San Francisco",
        "loc": "ABROAD",
        "url": "https://www.anthropic.com/careers/jobs?939688b5_page=2&ref=cloudnerve.com",
        "source_portal": "Anthropic Careers",
        "priority_group": "global_ai",
        "match_level": "profile_match",
        "notes": "GTM data role aligned to dashboarding, growth analytics, pipeline quality, research automation, and market intelligence.",
    },
    {
        "co": "Google",
        "role": "Sales Operations Senior Associate",
        "region": "Mumbai / Bengaluru / Gurugram / Hyderabad, India",
        "loc": "BLR-HYBRID",
        "url": "https://careers.google.com/jobs/results/106357561547989702-sales-operations-senior-associate/",
        "source_portal": "Google Careers",
        "priority_group": "global_tech",
        "match_level": "profile_match",
        "notes": "India role driving business strategy, GTM plans, OKRs, market intelligence, dashboards, and operational cadence for YouTube products.",
    },
    {
        "co": "Google",
        "role": "Strategy and Operations Senior Associate, APAC, Commercial Deals",
        "region": "Mumbai / Bengaluru / Gurugram / Hyderabad, India",
        "loc": "BLR-HYBRID",
        "url": "https://careers.google.com/jobs/results/89712759389725382-strategy-and-operations-senior-associate/",
        "source_portal": "Google Careers",
        "priority_group": "global_tech",
        "match_level": "profile_match",
        "notes": "Product Go-To-Market team role accelerating LCS business growth via media incentive products, tools, program best practices, and APAC GTM operations.",
    },
    {
        "co": "Amazon",
        "role": "Field Developer Marketing Manager, AWS Developer Experience",
        "region": "Bangalore, India",
        "loc": "BLR-ONSITE",
        "url": "https://www.amazon.jobs/pt/jobs/10432593/field-developer-marketing-manager-aws-developer-experience-aws-developer-experience",
        "source_portal": "Amazon Jobs",
        "priority_group": "maang",
        "match_level": "profile_match",
        "notes": "AWS India developer marketing role across field engagement, developer journey content, events, campaign metrics, and AI/cloud adoption.",
    },
    {
        "co": "Amazon",
        "role": "Growth Marketing Manager, Amazon Fashion",
        "region": "Bangalore, India",
        "loc": "BLR-ONSITE",
        "url": "https://www.amazon.jobs/en/jobs/10464530/growth-marketing-manager-amazon-fashion",
        "source_portal": "Amazon Jobs",
        "priority_group": "maang",
        "match_level": "profile_match",
        "notes": "India growth marketing role owning traffic growth, performance marketing, experimentation, events, ROI optimization, and category growth strategy.",
    },
    {
        "co": "KPMG India",
        "role": "Associate Consultant - Gen AI Business Analyst",
        "region": "Gurgaon, India",
        "loc": "BLR-HYBRID",
        "url": "https://ejgk.fa.em2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/INTG10041607",
        "source_portal": "KPMG India Careers",
        "priority_group": "consulting",
        "match_level": "profile_match",
        "notes": "GenAI business analyst role. Strong consulting fit for AI implementation, requirements discovery, market/process research, and business-workflow translation.",
    },
    {
        "co": "KPMG India",
        "role": "Analyst - Digital Strategy: Industry 4.0 and Emerging Tech",
        "region": "Noida, India",
        "loc": "BLR-HYBRID",
        "url": "https://builtin.com/job/analyst-digital-strategy-industry-4-0-and-emerging-tech-blockchain-ai-iot-cloud-etc-digital-enterprise/9623334",
        "source_portal": "BuiltIn / KPMG India",
        "priority_group": "consulting",
        "match_level": "profile_match",
        "notes": "Entry-level digital strategy role across emerging tech, AI, IoT, cloud, and transformation. Strong match for AI implementation strategist profile.",
    },
    {
        "co": "McKinsey & Company",
        "role": "Capabilities & Insights Analyst - Life Sciences",
        "region": "India",
        "loc": "BLR-HYBRID",
        "url": "https://www.mckinsey.com/careers/search-jobs/jobs/capabilitiesinsightsanalyst-lifesciences-104418?appsource=Direct+Sourcing%3A+Other",
        "source_portal": "McKinsey Careers",
        "priority_group": "consulting",
        "match_level": "adjacent_match",
        "notes": "Research-heavy analyst role with AI tools as a plus. Adjacent fit for market intelligence, analytical storytelling, and research automation, but not pure AIGTM.",
    },
    {
        "co": "Mistral AI",
        "role": "Associate AI Deployment Strategist",
        "region": "Paris / London",
        "loc": "ABROAD",
        "url": "https://jobs.lever.co/mistral",
        "source_portal": "Mistral AI Careers",
        "priority_group": "global_ai",
        "match_level": "profile_match",
        "notes": "Associate AI deployment strategist role. Strong fit for AI implementation, customer discovery, deployment strategy, and GTM enablement at an international AI company.",
    },
    {
        "co": "Mistral AI",
        "role": "AI Deployment Strategist - Singapore",
        "region": "Singapore",
        "loc": "ABROAD",
        "url": "https://jobs.lever.co/mistral",
        "source_portal": "Mistral AI Careers",
        "priority_group": "global_ai",
        "match_level": "profile_match",
        "notes": "Singapore AI deployment strategist role. International AI GTM/implementation fit for deployment, customer workflows, and applied AI adoption.",
    },
    {
        "co": "SpaceX",
        "role": "Product Growth Strategy & Analytics Lead - Starlink",
        "region": "Bastrop, Texas, USA",
        "loc": "ABROAD",
        "url": "https://www.spacex.com/careers/jobs",
        "source_portal": "SpaceX Careers",
        "priority_group": "global_tech",
        "match_level": "stretch_match",
        "notes": "Dream-company product growth strategy and analytics role for Starlink. Strong domain direction but marked stretch due to lead level and US location.",
    },
]

REJECTED_REFERENCE_ROLES = [
    {
        "co": "OpenAI",
        "role": "Strategy & Operations Lead, B2B Marketing",
        "url": "https://openai.com/careers/strategy-and-operations-lead-b2b-marketing-san-francisco/",
        "reason": "Rejected for dashboard population: 14+ years required.",
    },
    {
        "co": "OpenAI",
        "role": "Growth, Korea",
        "url": "https://openai.com/careers/growth-korea-seoul-south-korea/",
        "reason": "Rejected for dashboard population: 8+ years required.",
    },
    {
        "co": "NVIDIA",
        "role": "Senior Developer Relations Manager",
        "url": "https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/Senior-Developer-Relations-Manager_JR2009801",
        "reason": "Rejected: senior manager role and not a clean CV/seniority match.",
    },
    {
        "co": "NVIDIA",
        "role": "ASIC Engineer - New College Graduate 2026",
        "url": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/India-Bengaluru/ASIC-Engineer---New-College-Graduate-2026_JR2014620-1",
        "reason": "Rejected: early-career but hardware engineering, not AI GTM or growth operator.",
    },
    {
        "co": "EY-Parthenon",
        "role": "Strategy and Execution - Growth Platforms - AI/ML Engineer - Sr Associate/Consultant",
        "url": "https://ey.jobs/denver-co/ey-parthenon-strategy-and-execution-growth-platforms-aiml-engineer-sr-associateconsultant/56DDB88691914C869BC6D4FC38B8C5F8/job/",
        "reason": "Rejected for primary population: senior associate/consultant technical engineering, less aligned than GTM/operator roles.",
    },
]


def _fetch(url: str, timeout: int = 30) -> tuple[int, str]:
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; PriorityGrowthScraper/1.0)"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read(600_000)
            return getattr(resp, "status", 200), raw.decode("utf-8", errors="ignore")
    except HTTPError as exc:
        return exc.code, exc.read(80_000).decode("utf-8", errors="ignore")
    except (URLError, TimeoutError, OSError):
        return 0, ""


def _load_manifest() -> list[dict]:
    if not PORTAL_MANIFEST.exists():
        return []
    return json.loads(PORTAL_MANIFEST.read_text(encoding="utf-8"))


def _role_key(job: dict) -> str:
    return f"{job.get('co', '').lower()}|{job.get('role', '').lower()}"


def _live_status(role: dict) -> tuple[str, str]:
    status, html = _fetch(role["url"])
    body = re.sub(r"\s+", " ", html.lower())
    if status >= 400:
        return "needs_review", f"http_{status}"
    if any(x in body for x in ("no longer accepting", "job is no longer available", "position has been filled")):
        return "dead", "closed_signal"
    title_terms = [t for t in re.findall(r"[a-z0-9]+", role["role"].lower()) if len(t) > 2][:7]
    hits = sum(1 for t in title_terms if t in body)
    company_hit = role["co"].split()[0].lower() in body
    if hits >= 2 or (company_hit and any(x in body for x in ("apply", "careers", "jobs"))):
        return "verified_live", f"page_match_{hits}"
    return "needs_review", "page_open_exact_role_not_confirmed"


def _write_job_folder(job: dict) -> None:
    folder = Path(job["folder_path"])
    folder.mkdir(parents=True, exist_ok=True)
    jd = (
        f"# {job['role']} @ {job['co']}\n\n"
        f"Target: AI GTM and growth operator priority-company role\n\n"
        f"Priority group: {job['priority_group']}\n\n"
        f"Match level: {job['match_level']}\n\n"
        f"Location: {job['region']}\n\n"
        f"Apply/search URL: {job['url']}\n\n"
        f"{job['notes']}\n"
    )
    (folder / "job_description.md").write_text(jd, encoding="utf-8")
    (folder / "job_meta.json").write_text(
        json.dumps({
            "job_id": job["id"],
            "company": job["co"],
            "role": job["role"],
            "ats_platform": job["source_portal"],
            "source": "priority_ai_growth_scrape",
            "scrape_status": job["live_status"],
            "target": "AI GTM and growth operator roles at priority consulting, MAANG, and global AI companies",
            "priority_group": job["priority_group"],
            "match_level": job["match_level"],
            "standard_cv": str(STANDARD_CV),
            "last_updated": NOW,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (folder / "keywords.json").write_text(
        json.dumps({
            "keywords": [
                "AI GTM", "growth operator", "go-to-market", "research automation",
                "CRM automation", "market intelligence", "performance marketing",
                "AI implementation", "pipeline generation", "growth analytics",
            ],
            "coverage": None,
            "source": "priority_ai_growth_scraper",
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    if STANDARD_CV.exists():
        shutil.copy2(STANDARD_CV, folder / STANDARD_CV.name)


def main() -> None:
    existing = _load_manifest()
    existing_keys = {_role_key(j) for j in existing}
    existing_ids = {int(j.get("id", 0)) for j in existing}
    next_id = max([ID_START - 1, *existing_ids]) + 1
    accepted: list[dict] = []
    rejected = list(REJECTED_REFERENCE_ROLES)

    for role in PRIORITY_ROLES:
        if _role_key(role) in existing_keys:
            rejected.append({**role, "reason": "duplicate_company_role_already_in_manifest"})
            continue
        live_status, live_reason = _live_status(role)
        if live_status == "dead":
            rejected.append({**role, "reason": live_reason})
            continue
        folder = slugify(role["co"], role["role"])
        job = {
            "id": next_id,
            **role,
            "type": "AI GTM / Growth Operator",
            "sal": "Market aligned",
            "min": 0,
            "source": "priority_ai_growth_scrape",
            "discovered_at": NOW,
            "top": role["match_level"] in {"profile_match", "stretch_match"},
            "live": live_status == "verified_live",
            "live_status": live_status,
            "live_checked_at": NOW,
            "live_check_reason": live_reason,
            "target": "AI GTM and growth operator roles at priority companies",
            "folder": folder,
            "folder_path": str(LIVE_ROOT / folder),
        }
        accepted.append(job)
        existing_keys.add(_role_key(job))
        next_id += 1

    merged = sorted(existing + accepted, key=lambda x: int(x.get("id", 0)))
    PORTAL_MANIFEST.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    for job in accepted:
        _write_job_folder(job)

    report = {
        "ran_at": NOW,
        "goal": "Priority AI GTM and growth operator opportunities matched to the ATS CV/profile",
        "accepted_count": len(accepted),
        "accepted_jobs": [
            {
                "id": j["id"],
                "company": j["co"],
                "role": j["role"],
                "priority_group": j["priority_group"],
                "match_level": j["match_level"],
                "url": j["url"],
            }
            for j in accepted
        ],
        "rejected_count": len(rejected),
        "rejected_jobs": rejected,
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Priority AI growth scrape complete: {len(accepted)} accepted, {len(rejected)} rejected. Report: {REPORT}")


if __name__ == "__main__":
    main()
