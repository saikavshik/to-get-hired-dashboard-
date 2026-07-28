#!/usr/bin/env python3
"""Focused AIGTM 0-2 scraper/curator for dashboard population."""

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
REPORT = APP / "focused_aigtm_scrape_report.json"
LIVE_ROOT = ROOT / "Job portal applications"
STANDARD_CV = ROOT / "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"

sys.path.insert(0, str(APP))
from job_inventory import slugify  # noqa: E402

NOW = datetime.now(timezone.utc).isoformat()
ID_START = 3001

SOURCE_DASHBOARDS = [
    {
        "platform": "RevPath",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "kind": "job_search_dashboard",
        "notes": "GTM Strategy & Operations dashboard with recent India GTM roles.",
    },
    {
        "platform": "LinkedIn",
        "url": "https://in.linkedin.com/jobs/ai-gtm-jobs",
        "kind": "job_search_dashboard",
        "notes": "LinkedIn AIGTM search dashboard.",
    },
    {
        "platform": "Indeed India",
        "url": "https://in.indeed.com/q-ai-gtm-jobs.html",
        "kind": "job_search_dashboard",
        "notes": "Indeed India AIGTM search dashboard.",
    },
    {
        "platform": "Naukri",
        "url": "https://www.naukri.com/ai-gtm-jobs",
        "kind": "job_search_dashboard",
        "notes": "Naukri AIGTM search dashboard.",
    },
    {
        "platform": "Wellfound",
        "url": "https://wellfound.com/jobs",
        "kind": "job_search_dashboard",
        "notes": "Startup GTM and AI growth role discovery dashboard.",
    },
]

# Curated from live search/dashboard surfaces, then filtered to the AIGTM 0-2 target.
CANDIDATE_ROLES = [
    {
        "co": "AlgoSec",
        "role": "GTM Engineer, India",
        "region": "New Delhi, India",
        "loc": "BLR-HYBRID",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: GTM engineer role on a recent India GTM operations dashboard. Focus on GTM systems, market research, revenue workflow automation, and signal-led outreach.",
    },
    {
        "co": "CredHive",
        "role": "Founder's Office - GTM",
        "region": "New Delhi, India",
        "loc": "BLR-HYBRID",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: founder's office GTM role suited to 0-2 execution, research automation, market mapping, outbound systems, and GTM experimentation.",
    },
    {
        "co": "SalesMonk.ai",
        "role": "GTM Engineer",
        "region": "Gurugram, India",
        "loc": "BLR-HYBRID",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: AI sales/GTM engineering role aligned to research automation, prospect intelligence, CRM workflows, and AI-assisted outbound.",
    },
    {
        "co": "Josh Talks",
        "role": "GTM - Josh Talks AI",
        "region": "New Delhi, India",
        "loc": "BLR-HYBRID",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: AI GTM role for Josh Talks AI, aligned to community insights, growth experiments, market research, and automation-backed outreach.",
    },
    {
        "co": "10times",
        "role": "Growth Engineer - AI GTM & Business Development",
        "region": "Noida, India",
        "loc": "BLR-HYBRID",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: growth engineering plus AI GTM and business development. Fit for market research automation, lead-gen systems, and GTM experimentation.",
    },
    {
        "co": "Speechify",
        "role": "Go-to-Market Engineer - Gurgaon, India",
        "region": "Remote - Gurgaon, India",
        "loc": "REMOTE",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: remote GTM engineer role aligned to AI product-led growth, user research signals, outreach automation, and experimentation.",
    },
    {
        "co": "Scalient",
        "role": "Go-to-Market (GTM) Specialist",
        "region": "New Delhi, India",
        "loc": "BLR-HYBRID",
        "url": "https://revpath.dealhub.io/jobs/gtm-strategy-operations/in-new-delhi-delhi-india",
        "source_portal": "RevPath",
        "experience_signal": "entry_inferred",
        "notes": "AIGTM target: GTM specialist role suited to early-career execution, research automation, campaign ops, and lead intelligence workflows.",
    },
    {
        "co": "Granicus",
        "role": "Associate AI Solutions Advisor",
        "region": "Remote",
        "loc": "REMOTE",
        "url": "https://careers-granicus.icims.com/jobs/10227/associate-ai-solutions-advisor/job",
        "source_portal": "iCIMS",
        "experience_signal": "associate_level",
        "notes": "AIGTM target: associate AI advisor role supporting AI GTM strategy, demand generation, discovery calls, process automation, and customer pain-point research.",
    },
]

REJECTED_REFERENCE_ROLES = [
    {
        "co": "Magna Hire",
        "role": "AI GTM Engineer",
        "url": "https://in.linkedin.com/jobs/view/ai-gtm-engineer-at-magna-hire-4304874904",
        "reason": "Explicit 0-2 fit but LinkedIn page says no longer accepting applications.",
    },
    {
        "co": "Signeasy",
        "role": "AI-GTM Engineer",
        "url": "https://www.grapevine.in/tal/jobs/47f29b54-320e-4715-ad9b-47e8029ac60d",
        "reason": "Rejected because the role shows 3-6 years.",
    },
    {
        "co": "Forma.ai",
        "role": "Revenue Operations Associate",
        "url": "https://job-boards.greenhouse.io/formaaiinc/jobs/4591709005",
        "reason": "Rejected because the role shows 3-5 years.",
    },
]


def _fetch(url: str, timeout: int = 30) -> tuple[int, str]:
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; AIGTMScraper/1.0)"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read(600_000)
            return getattr(resp, "status", 200), raw.decode("utf-8", errors="ignore")
    except HTTPError as exc:
        return exc.code, exc.read(80_000).decode("utf-8", errors="ignore")
    except (URLError, TimeoutError, OSError):
        return 0, ""


def _target_match(role: dict, page_text: str) -> tuple[bool, str]:
    blob = " ".join([role["role"], role["notes"], role.get("experience_signal", ""), page_text[:5000]]).lower()
    if re.search(r"\b(3|4|5|6|7|8|9|10)\s*[-+]\s*(?:\d+\s*)?years?\b", blob) or re.search(r"\b[3-9]\+?\s*years?\b", blob):
        return False, "rejected_experience_above_2"
    if any(x in role["role"].lower() for x in ("senior", "head", "director", "principal", "lead")):
        if "founding" not in role["role"].lower():
            return False, "rejected_seniority"
    if re.search(r"\b0\s*[-–]\s*2\b|\b0\s*[-–]\s*1\b|\b1\s*[-–]\s*2\b|\bfresher\b", blob):
        return True, "explicit_0_2"
    if any(x in blob for x in ("associate", "intern", "founder's office", "founding", "specialist", "engineer")):
        return True, "entry_level_inferred"
    return False, "no_0_2_signal"


def _live_check(role: dict) -> tuple[str, str]:
    status, html = _fetch(role["url"])
    body = re.sub(r"\s+", " ", html.lower())
    if status >= 400:
        return "needs_review", f"http_{status}"
    if any(x in body for x in ("no longer accepting", "job is no longer available", "position has been filled")):
        return "dead", "closed_signal"
    terms = [t for t in re.findall(r"[a-z0-9]+", role["role"].lower()) if len(t) > 2][:5]
    hits = sum(1 for t in terms if t in body)
    if hits >= 2 or "apply" in body:
        return "verified_live", f"dashboard_match_{hits}"
    return "needs_review", "dashboard_open_no_exact_match"


def _load_manifest() -> list[dict]:
    if not PORTAL_MANIFEST.exists():
        return []
    return json.loads(PORTAL_MANIFEST.read_text(encoding="utf-8"))


def _write_job_folder(job: dict) -> None:
    folder = Path(job["folder_path"])
    folder.mkdir(parents=True, exist_ok=True)
    jd = (
        f"# {job['role']} @ {job['co']}\n\n"
        f"Target: AIGTM 0-2 years\n\n"
        f"Experience signal: {job['experience_signal']}\n\n"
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
            "source": "aigtm_0_2_scrape",
            "scrape_status": job["live_status"],
            "target": "AIGTM roles, 0-2 years only",
            "experience_signal": job["experience_signal"],
            "standard_cv": str(STANDARD_CV),
            "last_updated": NOW,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (folder / "keywords.json").write_text(
        json.dumps({
            "keywords": [
                "AI GTM", "go-to-market", "research automation", "GTM engineering",
                "lead intelligence", "CRM automation", "market research", "0-2 years",
            ],
            "coverage": None,
            "source": "focused_aigtm_scraper",
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    if STANDARD_CV.exists():
        shutil.copy2(STANDARD_CV, folder / STANDARD_CV.name)


def main() -> None:
    existing = _load_manifest()
    existing_urls = {j.get("url", "").lower() for j in existing}
    existing_role_keys = {f"{j.get('co', '').lower()}|{j.get('role', '').lower()}" for j in existing}
    existing_ids = {int(j.get("id", 0)) for j in existing}
    next_id = max([ID_START - 1, *existing_ids]) + 1
    accepted: list[dict] = []
    rejected = list(REJECTED_REFERENCE_ROLES)

    source_checks = []
    for source in SOURCE_DASHBOARDS:
        status, html = _fetch(source["url"])
        source_checks.append({
            **source,
            "http_status": status,
            "contains_gtm": "gtm" in html.lower(),
            "contains_ai": "ai" in html.lower(),
        })

    for role in CANDIDATE_ROLES:
        status, html = _fetch(role["url"])
        ok, reason = _target_match(role, html)
        if not ok:
            rejected.append({**role, "reason": reason})
            continue
        live_status, live_reason = _live_check(role)
        if live_status == "dead":
            rejected.append({**role, "reason": live_reason})
            continue
        role_key = f"{role['co'].lower()}|{role['role'].lower()}"
        if role_key in existing_role_keys:
            rejected.append({**role, "reason": "duplicate_company_role_already_in_manifest"})
            continue
        folder = slugify(role["co"], role["role"])
        job = {
            "id": next_id,
            **role,
            "type": "AIGTM 0-2",
            "sal": "Market aligned",
            "min": 0,
            "source": "aigtm_0_2_scrape",
            "discovered_at": NOW,
            "top": True,
            "live": live_status == "verified_live",
            "live_status": live_status,
            "live_checked_at": NOW,
            "live_check_reason": live_reason,
            "target": "AIGTM roles, 0-2 years only",
            "folder": folder,
            "folder_path": str(LIVE_ROOT / folder),
        }
        accepted.append(job)
        existing_urls.add(role["url"].lower())
        existing_role_keys.add(role_key)
        next_id += 1

    merged = sorted(existing + accepted, key=lambda x: int(x.get("id", 0)))
    PORTAL_MANIFEST.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    for job in accepted:
        _write_job_folder(job)

    report = {
        "ran_at": NOW,
        "goal": "Only AIGTM roles with 0-2 years explicit or entry-level inferred signal",
        "source_dashboards": source_checks,
        "accepted_count": len(accepted),
        "accepted_jobs": [
            {"id": j["id"], "company": j["co"], "role": j["role"], "url": j["url"], "experience_signal": j["experience_signal"]}
            for j in accepted
        ],
        "rejected_count": len(rejected),
        "rejected_jobs": rejected,
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"AIGTM focused scrape complete: {len(accepted)} accepted, {len(rejected)} rejected. Report: {REPORT}")


if __name__ == "__main__":
    main()
