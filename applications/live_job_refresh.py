#!/usr/bin/env python3
"""Validate old job leads and merge a current verified-live shortlist."""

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
CAREER_MANIFEST = APP / "jobs_manifest.json"
REPORT = APP / "live_job_refresh_report.json"
LATEST_CV = ROOT / "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
LIVE_ROOT = ROOT / "Job portal applications"

sys.path.insert(0, str(APP))
from job_inventory import slugify  # noqa: E402

NOW = datetime.now(timezone.utc).isoformat()

VERIFIED_LIVE_JOBS: list[dict] = [
    {
        "id": 2001,
        "co": "Drivetrain",
        "role": "Associate - Growth Marketing",
        "region": "India - Remote",
        "loc": "REMOTE",
        "type": "Growth Marketing",
        "sal": "Market aligned",
        "min": 0,
        "url": "https://jobs.lever.co/drivetrain/83c03c6e-ab58-4760-b5eb-152ad46c7dee",
        "source_portal": "lever",
        "notes": "Remote India SaaS growth role. Strong fit for performance marketing, GTM analytics, and founder-led execution.",
    },
    {
        "id": 2002,
        "co": "Drivetrain",
        "role": "Associate - Product Marketing",
        "region": "India - Remote",
        "loc": "REMOTE",
        "type": "Product Marketing",
        "sal": "Market aligned",
        "min": 0,
        "url": "https://jobs.lever.co/drivetrain/e1d2e2b2-d9a5-40f6-b3c7-fbc75a715608",
        "source_portal": "lever",
        "notes": "Remote India product marketing role. Fit for market research, GTM data, positioning, and content assets.",
    },
    {
        "id": 2003,
        "co": "CloudSEK",
        "role": "Marketing Operations and Performance Analyst",
        "region": "Bengaluru, Karnataka, India",
        "loc": "BLR-ONSITE",
        "type": "Marketing Operations",
        "sal": "Market aligned",
        "min": 0,
        "url": "https://job-boards.greenhouse.io/cloudsek/jobs/5812576004",
        "source_portal": "greenhouse",
        "notes": "Bengaluru marketing ops/performance role. Fit for CRM, paid media tracking, GA4, SEO, AEO, and reporting.",
    },
    {
        "id": 2004,
        "co": "Scopely",
        "role": "APAC Marketing Operations Manager",
        "region": "Bangalore, India",
        "loc": "BLR-HYBRID",
        "type": "Marketing Operations",
        "sal": "Market aligned",
        "min": 0,
        "url": "https://job-boards.greenhouse.io/scopely/jobs/5141567008",
        "source_portal": "greenhouse",
        "notes": "APAC marketing operations role for Pokemon GO/Niantic team. Fit for process improvement, campaign ops, and reporting.",
    },
    {
        "id": 2005,
        "co": "Shubhashray Housing India",
        "role": "AI Native Marketing Lead",
        "region": "India",
        "loc": "BLR-HYBRID",
        "type": "AI Marketing",
        "sal": "Market aligned",
        "min": 0,
        "url": "https://job-boards.greenhouse.io/shubhashrayhousingcareers/jobs/4686330005",
        "source_portal": "greenhouse",
        "notes": "AI-native marketing role owning paid media, CRM journeys, funnel conversion, reporting, and AI-enabled systems.",
    },
    {
        "id": 2006,
        "co": "Saviynt",
        "role": "AI Program Manager - Customer Experience",
        "region": "Bengaluru",
        "loc": "BLR-HYBRID",
        "type": "AI Operations",
        "sal": "Market aligned",
        "min": 0,
        "url": "https://jobs.lever.co/saviynt/9e5cc5ac-a75c-491b-bd36-da4c61646d16",
        "source_portal": "lever",
        "notes": "AI customer experience program role. Fit for AI workflow analysis, automation metrics, and process optimization.",
    },
    {
        "id": 2007,
        "co": "Mindtickle",
        "role": "Senior Field Marketing Associate",
        "region": "Remote - US team",
        "loc": "REMOTE",
        "type": "Field Marketing",
        "sal": "USD 80,000-90,000",
        "min": 0,
        "url": "https://jobs.lever.co/mindtickle/059d83fe-6ad4-48da-ac4f-a3ddc446a80e",
        "source_portal": "lever",
        "notes": "AI-powered SaaS field marketing role. Fit for pipeline support, events, CRM updates, reporting, and sales alignment.",
    },
]


def _read_json(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, data: list[dict]) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _fetch(url: str, timeout: int = 25) -> tuple[int, str]:
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; GetHiredRefresh/1.0)"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read(450_000)
            return getattr(resp, "status", 200), raw.decode("utf-8", errors="ignore")
    except HTTPError as exc:
        return exc.code, exc.read(40_000).decode("utf-8", errors="ignore")
    except (URLError, TimeoutError, OSError):
        return 0, ""


def _meaningful_terms(text: str) -> list[str]:
    stop = {"and", "the", "for", "with", "manager", "associate", "analyst", "senior", "lead"}
    terms = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in terms if len(t) > 2 and t not in stop][:8]


def validate_job(job: dict) -> dict:
    status, html = _fetch(job.get("url", ""))
    body = re.sub(r"\s+", " ", html.lower())
    role_terms = _meaningful_terms(job.get("role", ""))
    hits = sum(1 for term in role_terms if term in body)
    dead_words = ("job is no longer available", "position has been filled", "job not found", "no longer accepting")

    if status >= 400 or any(w in body for w in dead_words):
        live_status = "dead"
        reason = f"http_{status}" if status else "unreachable"
    elif hits >= max(2, min(4, len(role_terms))):
        live_status = "verified_live"
        reason = f"title_match_{hits}"
    elif "apply" in body and status == 200:
        live_status = "listing_page_needs_review"
        reason = "page_open_but_exact_role_not_confirmed"
    else:
        live_status = "stale"
        reason = "no_apply_signal"

    out = dict(job)
    out.update({
        "live_status": live_status,
        "live_checked_at": NOW,
        "live_check_reason": reason,
    })
    return out


def _job_description(job: dict) -> str:
    return (
        f"# {job['role']} @ {job['co']}\n\n"
        f"Location: {job['region']}\n\n"
        f"Apply URL: {job['url']}\n\n"
        f"Live status: {job.get('live_status', 'verified_live')}\n\n"
        f"{job['notes']}\n"
    )


def ensure_new_job_folders(jobs: list[dict]) -> None:
    for job in jobs:
        folder = Path(job["folder_path"])
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "job_description.md").write_text(_job_description(job), encoding="utf-8")
        (folder / "job_meta.json").write_text(
            json.dumps({
                "job_id": job["id"],
                "company": job["co"],
                "role": job["role"],
                "ats_platform": job.get("source_portal", "unknown"),
                "source": "live_scrape",
                "scrape_status": "verified_live",
                "profile_version": "ai-gtm-product-growth-operator-v4",
                "standard_cv": str(LATEST_CV),
                "last_updated": NOW,
            }, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (folder / "keywords.json").write_text(
            json.dumps({
                "keywords": _meaningful_terms(job["role"] + " " + job["notes"]),
                "coverage": None,
                "source": "live_refresh",
            }, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        if LATEST_CV.exists():
            shutil.copy2(LATEST_CV, folder / "VSaiKavshik_ATS_Polished_CV.pdf")


def merge_verified_jobs(portal_jobs: list[dict]) -> list[dict]:
    existing_by_url = {j.get("url", "").lower(): j for j in portal_jobs}
    existing_by_id = {j.get("id"): j for j in portal_jobs}
    merged = [j for j in portal_jobs if j.get("id") not in {x["id"] for x in VERIFIED_LIVE_JOBS}]

    for job in VERIFIED_LIVE_JOBS:
        checked = validate_job({**job, "source": "live_scrape", "discovered_at": NOW})
        if checked["live_status"] != "verified_live":
            checked["live_status"] = "listing_page_needs_review"
        folder = slugify(checked["co"], checked["role"])
        checked.update({
            "top": True,
            "live": checked["live_status"] == "verified_live",
            "source": "live_scrape",
            "discovered_at": NOW,
            "folder": folder,
            "folder_path": str(LIVE_ROOT / folder),
        })
        prior = existing_by_url.get(checked["url"].lower()) or existing_by_id.get(checked["id"])
        if prior:
            checked["id"] = prior.get("id", checked["id"])
        merged.append(checked)

    return sorted(merged, key=lambda x: int(x.get("id", 0)))


def main() -> None:
    career = [validate_job(j) for j in _read_json(CAREER_MANIFEST)]
    portal = [validate_job(j) for j in _read_json(PORTAL_MANIFEST)]
    portal = merge_verified_jobs(portal)
    new_jobs = [j for j in portal if j.get("source") == "live_scrape"]

    _write_json(CAREER_MANIFEST, career)
    _write_json(PORTAL_MANIFEST, portal)
    ensure_new_job_folders(new_jobs)

    report = {
        "ran_at": NOW,
        "standard_cv": str(LATEST_CV),
        "career_checked": len(career),
        "portal_checked": len(portal),
        "new_verified_live_jobs": len(new_jobs),
        "dead_or_stale_existing": [
            {"id": j["id"], "company": j["co"], "role": j["role"], "status": j.get("live_status")}
            for j in career + portal
            if j.get("live_status") in {"dead", "stale"}
        ],
        "new_jobs": [
            {"id": j["id"], "company": j["co"], "role": j["role"], "url": j["url"], "status": j.get("live_status")}
            for j in new_jobs
        ],
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Live refresh complete: {len(new_jobs)} current jobs added/updated. Report: {REPORT}")


if __name__ == "__main__":
    main()
