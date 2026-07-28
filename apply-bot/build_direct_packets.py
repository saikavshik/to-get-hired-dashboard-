#!/usr/bin/env python3
"""Build direct apply packets for every dashboard job without rediscovering listings."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "applications"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from packets import build_master_index, build_packet_page, open_packet_in_browser  # noqa: E402
from runner import STANDARD_CV, cover_letter_for_job, parse_answers_md  # noqa: E402

SNAPSHOT = APP / "db_snapshot.json"


def _folder_for_job(job: dict) -> Path:
    root = ROOT / (
        "Company Careers page applications"
        if job.get("source") == "career_page"
        else "Job portal applications"
    )
    return root / job["folder_slug"]


def build_all_direct_packets(*, open_browser: bool = False) -> Path:
    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    entries: list[dict] = []
    for job in snap["jobs"]:
        folder = _folder_for_job(job)
        answers = parse_answers_md(folder / "application_answers.md")
        cover = cover_letter_for_job(job)
        posting = {
            "title": job["role"],
            "url": job["apply_url"],
            "score": "direct-dashboard",
        }
        index_path = build_packet_page(
            job["id"],
            job["company"],
            job["role"],
            STANDARD_CV if STANDARD_CV.exists() else None,
            answers,
            [posting],
            cover,
        )
        entries.append({
            "job_id": job["id"],
            "company": job["company"],
            "posting_count": 1,
            "index_html": str(index_path),
        })
    master = build_master_index(entries)
    if open_browser:
        open_packet_in_browser(master)
    print(f"Built {len(entries)} direct apply packets: {master}")
    return master


def main() -> None:
    open_browser = "--open" in sys.argv
    build_all_direct_packets(open_browser=open_browser)


if __name__ == "__main__":
    main()
