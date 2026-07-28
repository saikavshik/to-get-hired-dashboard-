#!/usr/bin/env python3
"""Discover AI GTM & Product Growth Operator jobs from portals (Firecrawl/Apify) + career seeds."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import job_scraper_apify as j  # noqa: E402

CATALOG = json.loads((APP / "job_portals_catalog.json").read_text(encoding="utf-8"))
OUT_RAW = APP / "portal_discoveries_raw.json"
RECENCY_DAYS = CATALOG.get("recency_days", 7)

# Curated AI strategist postings (official career pages) — used when live portal scrape unavailable
PORTAL_SEED_JOBS: list[dict] = [
    {
        "company": "Accenture Song",
        "role": "AI Marketing Strategist / GTM Consultant (Entry)",
        "location": "Bangalore, India",
        "salary": "13-22 LPA",
        "url": "https://www.accenture.com/in-en/careers/jobsearch?jk=ai+marketing",
        "source_portal": "career_page",
        "notes": "Accenture Song GTM + AI marketing; 0-2 yrs B.Tech eligible.",
    },
    {
        "company": "Databricks",
        "role": "AI Implementation Associate / Marketing Technology Analyst",
        "location": "Remote (India-eligible)",
        "salary": "18-28 LPA",
        "url": "https://www.databricks.com/company/careers/open-positions?department=Marketing",
        "source_portal": "career_page",
        "notes": "MarTech + AI lakehouse marketing; strong AI implementation fit.",
    },
    {
        "company": "HubSpot",
        "role": "AI Enablement Strategist / Marketing Automation Analyst",
        "location": "Remote (India-eligible)",
        "salary": "15-24 LPA",
        "url": "https://www.hubspot.com/careers/jobs?q=ai+marketing",
        "source_portal": "career_page",
        "notes": "CRM + AI workflow implementation; HubSpot stack on CV.",
    },
    {
        "company": "IBM India",
        "role": "AI Implementation Consultant / watsonx Marketing Associate",
        "location": "Bangalore, India",
        "salary": "14-22 LPA",
        "url": "https://www.ibm.com/careers/search?query=ai+marketing",
        "source_portal": "career_page",
        "notes": "watsonx + digital marketing transformation at analyst band.",
    },
    {
        "company": "Salesforce India",
        "role": "AI GTM Strategist / Marketing Cloud Implementation Analyst",
        "location": "Hyderabad / Bangalore, India",
        "salary": "16-26 LPA",
        "url": "https://careers.salesforce.com/en/jobs/?search=ai+marketing",
        "source_portal": "career_page",
        "notes": "Futureforce / 0-2 yr tracks; AI + CRM implementation.",
    },
    {
        "company": "Zoho Corporation",
        "role": "AI Workflow Strategist / MarTech Implementation Analyst",
        "location": "Chennai / Remote, India",
        "salary": "12-20 LPA",
        "url": "https://www.zohocorp.com/careers/",
        "source_portal": "career_page",
        "notes": "Zoho CRM + AI automation; product marketing implementation.",
    },
    {
        "company": "Freshworks",
        "role": "AI Marketing Implementation Associate",
        "location": "Chennai / Bangalore, India",
        "salary": "14-22 LPA",
        "url": "https://careers.freshworks.com/jobs?query=marketing+ai",
        "source_portal": "career_page",
        "notes": "SaaS GTM + AI-native product marketing.",
    },
    {
        "company": "Razorpay",
        "role": "Growth AI Strategist / Performance Marketing Analyst",
        "location": "Bangalore, India",
        "salary": "15-24 LPA",
        "url": "https://razorpay.com/jobs/?search=growth+marketing",
        "source_portal": "career_page",
        "notes": "Fintech growth + automation pipelines.",
    },
]


def _title_matches(role: str) -> bool:
    r = role.lower()
    patterns = CATALOG.get("title_patterns", [])
    if any(p in r for p in patterns):
        return True
    return any(k in r for k in ("marketing", "growth", "martech", "gtm", "performance"))


def _firecrawl_search(query: str, limit: int = 5) -> list[dict]:
    cmd = ["firecrawl", "search", query, "--limit", str(limit)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []
    if proc.returncode != 0:
        return []
    results: list[dict] = []
    for line in (proc.stdout or "").splitlines():
        m = re.search(r"https?://\S+", line)
        if m:
            results.append({"url": m.group(0).rstrip(")"), "snippet": line[:300]})
    return results


def discover_from_portals() -> list[dict]:
    discovered: list[dict] = []
    now = datetime.now(timezone.utc).isoformat()
    for q in CATALOG.get("search_queries", [])[:4]:
        hits = _firecrawl_search(f"{q} posted last week India", limit=3)
        for h in hits:
            discovered.append({
                "company": "TBD",
                "role": q.split(" Bangalore")[0].title(),
                "url": h["url"],
                "source_portal": "firecrawl",
                "discovered_at": now,
                "snippet": h.get("snippet", ""),
            })
    return discovered


def discover_seeds() -> list[dict]:
    now = datetime.now(timezone.utc).isoformat()
    out: list[dict] = []
    for s in PORTAL_SEED_JOBS:
        if not _title_matches(s["role"]):
            continue
        reason = j._job_exclusion_reason(s["company"], s["role"])
        if reason:
            continue
        out.append({**s, "discovered_at": now, "recency_days": RECENCY_DAYS})
    return out


def main() -> None:
    portal_hits = discover_from_portals()
    seeds = discover_seeds()
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "recency_days": RECENCY_DAYS,
        "portal_hits": portal_hits,
        "seeds": seeds,
    }
    OUT_RAW.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(portal_hits)} portal hits + {len(seeds)} seeds -> {OUT_RAW}")


if __name__ == "__main__":
    main()
