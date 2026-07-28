#!/usr/bin/env python3
"""Restore the 3 application folders removed during Kavshik-only cleanup."""

from __future__ import annotations

import json
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(APP_DIR))

from job_inventory import APPS_ROOT, load_manifest, save_manifest, slugify  # noqa: E402

RESTORED = [
    {
        "role": "Associate Product Manager / Marketing Analytics Analyst",
        "co": "Walmart Global Tech India",
        "loc": "BLR-ONSITE",
        "region": "Bangalore, India",
        "type": "Growth Marketing",
        "sal": "18-30 LPA (USD-benchmarked)",
        "min": 18,
        "notes": (
            "Walmart Global Tech Graduate Hire / APM tracks accept B.Tech CS (AI/ML) at 0-2 years. "
            "Your marketing analytics, GTM, and funnel work fits Marketing Analytics Analyst. "
            "CV-aligned | 0-2 yrs | B.Tech | official career page."
        ),
        "url": "https://careers.walmart.com/results?q=marketing+analytics+associate&a=Walmart+Global+Tech",
        "top": False,
        "live": False,
    },
    {
        "role": "AI & Data Analyst -- USI Practice",
        "co": "Deloitte India",
        "loc": "BLR-ONSITE",
        "region": "Hyderabad / Bangalore, India",
        "type": "AI + MarTech",
        "sal": "13-20 LPA (Analyst band)",
        "min": 13,
        "notes": (
            "Builds and deploys AI/ML models and analytics pipelines for Deloitte's USI client base. "
            "Requires Python, ML fundamentals, and ability to translate AI findings into business strategy. "
            "Source: Job Opportunities Guide (restored)."
        ),
        "url": "https://apply.deloitte.com/careers/SearchJobs/?3_57_3=7601&3_65_3=1050",
        "top": False,
        "live": False,
    },
    {
        "role": "Technology Consulting Analyst",
        "co": "Deloitte India",
        "loc": "BLR-ONSITE",
        "region": "India (Bangalore / Hyderabad / Delhi)",
        "type": "Strategy & Consulting",
        "sal": "12-18 LPA (Analyst band)",
        "min": 12,
        "notes": (
            "Advises enterprise clients on technology strategy, digital transformation roadmaps, "
            "and system implementation. Entry path into Deloitte's largest practice. "
            "Source: Job Opportunities Guide (restored)."
        ),
        "url": "https://apply.deloitte.com/careers/SearchJobs/Technology%20Consulting",
        "top": False,
        "live": False,
    },
]

EXPECTED_FOLDERS = {
    "Walmart Global Tech India": "Walmart_Global_Tech_India__Associate_Product_Manager_Marketing_Analytics_Analyst",
    "Deloitte India|AI & Data Analyst -- USI Practice": "Deloitte_India__AI_Data_Analyst_--_USI_Practice",
    "Deloitte India|Technology Consulting Analyst": "Deloitte_India__Technology_Consulting_Analyst",
}


def restore_manifest() -> list[dict]:
    manifest = load_manifest()
    existing_folders = {j["folder"] for j in manifest}
    next_id = max(j["id"] for j in manifest) + 1 if manifest else 1
    added: list[dict] = []

    for job in RESTORED:
        if job["co"] == "Walmart Global Tech India":
            folder = EXPECTED_FOLDERS["Walmart Global Tech India"]
        elif job["role"].startswith("AI & Data"):
            folder = EXPECTED_FOLDERS["Deloitte India|AI & Data Analyst -- USI Practice"]
        else:
            folder = EXPECTED_FOLDERS["Deloitte India|Technology Consulting Analyst"]

        if folder in existing_folders:
            print(f"skip (already in manifest): {folder}")
            continue

        record = dict(job)
        record["id"] = next_id
        record["folder"] = folder
        record["folder_path"] = str(APPS_ROOT / folder)
        manifest.append(record)
        added.append(record)
        existing_folders.add(folder)
        next_id += 1
        print(f"restored id={record['id']}: {folder}")

    save_manifest(manifest)
    return added


if __name__ == "__main__":
    added = restore_manifest()
    print(f"Done. Added {len(added)} job(s). Total manifest: {len(load_manifest())}")
