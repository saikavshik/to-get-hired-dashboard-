#!/usr/bin/env python3
"""Sync jobs_manifest + folder artifacts to Supabase or local db_snapshot.json."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "applications"
SNAPSHOT = APP / "db_snapshot.json"
STATUS_OVERRIDES = APP / "application_status_overrides.json"
STANDARD_CV = ROOT / "Latest VSaiKavshik_ATS_Polished_CV.pdf"


def parse_answers_md(path: Path) -> list[tuple[str, str]]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    pairs: list[tuple[str, str]] = []
    blocks = re.split(r"\n## ", text)
    for block in blocks[1:]:
        lines = block.strip().splitlines()
        if not lines:
            continue
        q = lines[0].strip()
        a = "\n".join(lines[1:]).strip()
        if q and a:
            pairs.append((q, a))
    return pairs


def load_manifests() -> list[dict]:
    jobs: list[dict] = []
    for name in ("jobs_manifest.json", "portal_jobs_manifest.json"):
        p = APP / name
        if p.exists():
            jobs.extend(json.loads(p.read_text(encoding="utf-8-sig")))
    return jobs


def build_snapshot() -> dict:
    jobs_out: list[dict] = []
    applications: list[dict] = []
    screening: list[dict] = []
    artifacts: list[dict] = []

    progress_path = APP / "scrape_progress.json"
    progress = json.loads(progress_path.read_text(encoding="utf-8")) if progress_path.exists() else {}
    completed = progress.get("completed", {})
    status_overrides = json.loads(STATUS_OVERRIDES.read_text(encoding="utf-8")) if STATUS_OVERRIDES.exists() else {}

    for j in load_manifests():
        if j.get("live_status") in {"dead", "stale"}:
            continue
        folder = Path(j["folder_path"])
        prog = completed.get(str(j["id"]), {})
        meta_path = folder / "job_meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

        jobs_out.append({
            "id": j["id"],
            "role": j["role"],
            "company": j["co"],
            "location_tier": j.get("loc"),
            "region": j.get("region"),
            "job_type": j.get("type"),
            "salary_display": j.get("sal"),
            "salary_min_inr": j.get("min"),
            "apply_url": j.get("url"),
            "source": j.get("source", "career_page"),
            "ats_platform": meta.get("ats_platform", "unknown"),
            "profile_version": meta.get("profile_version", ""),
            "folder_slug": j.get("folder"),
            "notes": j.get("notes", ""),
            "is_top_pick": j.get("top", False),
            "discovered_at": j.get("discovered_at", ""),
            "live_status": j.get("live_status", "unknown"),
            "live_checked_at": j.get("live_checked_at", ""),
            "live_check_reason": j.get("live_check_reason", ""),
        })

        applications.append({
            "job_id": j["id"],
            "status": status_overrides.get(str(j["id"]), "ready"),
            "cv_coverage": prog.get("coverage"),
            "scrape_status": prog.get("scrape_status") or meta.get("scrape_status"),
        })

        if STANDARD_CV.exists():
            artifacts.append({
                "job_id": j["id"],
                "artifact_type": "cv_pdf",
                "local_path": str(STANDARD_CV.resolve()),
                "storage_path": "",
            })

        for i, (q, a) in enumerate(parse_answers_md(folder / "application_answers.md")):
            screening.append({
                "job_id": j["id"],
                "question": q,
                "answer": a,
                "sort_order": i,
            })

        for pattern, atype in [
            ("application_answers.pdf", "answers_pdf"),
            ("application_answers.md", "answers_md"),
            ("job_description.md", "jd_md"),
            ("keywords.json", "keywords_json"),
        ]:
            if "*" in pattern:
                files = list(folder.glob(pattern))
            else:
                files = [folder / pattern] if (folder / pattern).exists() else []
            for f in files:
                artifacts.append({
                    "job_id": j["id"],
                    "artifact_type": atype,
                    "local_path": str(f.resolve()),
                    "storage_path": "",
                })

    return {
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "jobs": jobs_out,
        "applications": applications,
        "screening_answers": screening,
        "artifacts": artifacts,
        "apply_runs": [],
    }


def sync_supabase(snapshot: dict) -> bool:
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not url or not key:
        return False
    try:
        from supabase import create_client  # type: ignore
    except ImportError:
        print("Install supabase-py: pip install supabase")
        return False

    client = create_client(url, key)
    for row in snapshot["jobs"]:
        client.table("jobs").upsert(row).execute()
    for row in snapshot["applications"]:
        client.table("applications").upsert(row, on_conflict="job_id").execute()
    for row in snapshot["screening_answers"]:
        client.table("screening_answers").insert(row).execute()
    for row in snapshot["artifacts"]:
        client.table("artifacts").upsert(row).execute()
    return True


def main() -> None:
    snapshot = build_snapshot()
    SNAPSHOT.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote local snapshot: {len(snapshot['jobs'])} jobs -> {SNAPSHOT}")

    if sync_supabase(snapshot):
        print("Synced to Supabase.")
    else:
        print("Supabase credentials not set — using db_snapshot.json for dashboard.")


if __name__ == "__main__":
    main()
