#!/usr/bin/env python3
"""Build portal_jobs_manifest.json from discoveries; dedupe vs career-page jobs."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from export_dashboard_jobs import infer_type, sal_min_inr  # noqa: E402
from job_inventory import slugify, save_manifest, load_manifest, PORTAL_MANIFEST_PATH  # noqa: E402

RAW = APP / "portal_discoveries_raw.json"
LOC_DEFAULT = "BLR-HYBRID"
PORTAL_ID_START = 1001


def _loc_map(location: str) -> str:
    l = location.lower()
    if "remote" in l:
        return "REMOTE"
    if any(x in l for x in ("uk", "us", "london", "prague", "abroad")):
        return "ABROAD"
    if "hybrid" in l:
        return "BLR-HYBRID"
    return "BLR-ONSITE"


def _existing_keys(career_manifest: list[dict]) -> set[str]:
    keys: set[str] = set()
    for j in career_manifest:
        keys.add(f"{j['co'].lower()}|{j['role'].lower()}")
        keys.add((j.get("url") or "").lower())
    return keys


def build_portal_manifest() -> list[dict]:
    career = load_manifest(APP / "jobs_manifest.json")
    existing = _existing_keys(career)

    if not RAW.exists():
        import discover_portal_jobs as d  # noqa: E402
        d.main()

    raw = json.loads(RAW.read_text(encoding="utf-8"))
    candidates = list(raw.get("seeds", [])) + list(raw.get("portal_hits", []))

    jobs: list[dict] = []
    idx = PORTAL_ID_START
    seen_slugs: set[str] = set()

    for c in candidates:
        co = c.get("company", "Unknown")
        role = c.get("role", "AI GTM & Product Growth Operator")
        url = c.get("url", "")
        key = f"{co.lower()}|{role.lower()}"
        if key in existing or url.lower() in existing:
            continue
        slug = slugify(co, role)
        if slug in seen_slugs:
            slug = f"{slug}__id{idx}"
        seen_slugs.add(slug)

        loc = _loc_map(c.get("location", "Bangalore, India"))
        sal = c.get("salary", "13-20 LPA")
        jobs.append({
            "id": idx,
            "role": role,
            "co": co,
            "loc": loc,
            "region": c.get("location", "Bangalore, India"),
            "type": infer_type(role),
            "sal": sal,
            "min": sal_min_inr(sal),
            "notes": c.get("notes", "AI GTM & Product Growth Operator — portal discovery."),
            "url": url,
            "top": False,
            "live": True,
            "source": "portal",
            "source_portal": c.get("source_portal", "portal"),
            "discovered_at": c.get("discovered_at", ""),
            "folder": slug,
            "folder_path": str(ROOT / "Job portal applications" / slug),
        })
        existing.add(key)
        idx += 1

    save_manifest(jobs, PORTAL_MANIFEST_PATH)
    return jobs


if __name__ == "__main__":
    jobs = build_portal_manifest()
    print(f"Wrote {len(jobs)} portal jobs to {PORTAL_MANIFEST_PATH}")
