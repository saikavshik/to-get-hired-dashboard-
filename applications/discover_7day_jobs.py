#!/usr/bin/env python3
"""Orchestrate 7-day job discovery: portals + career seeds → manifest → pipeline → sync."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(APP))

from portal_job_inventory import PORTAL_MANIFEST_PATH, build_portal_manifest  # noqa: E402

REPORT = APP / "discover_7day_report.json"


def _load_manifest(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def discover_7day(*, run_pipeline: bool = True, sync: bool = True) -> dict:
    import discover_portal_jobs as d  # noqa: E402

    before_ids = {j["id"] for j in _load_manifest(PORTAL_MANIFEST_PATH)}
    d.main()
    jobs = build_portal_manifest()
    after_ids = {j["id"] for j in jobs}
    new_jobs = [j for j in jobs if j["id"] not in before_ids]

    report = {
        "ran_at": datetime.now(timezone.utc).isoformat(),
        "recency_days": d.RECENCY_DAYS,
        "portal_jobs_total": len(jobs),
        "new_portal_jobs": len(new_jobs),
        "new_job_ids": [j["id"] for j in new_jobs],
    }

    if run_pipeline and new_jobs:
        ids = ",".join(str(j["id"]) for j in new_jobs)
        subprocess.run(
            [sys.executable, str(APP / "run_all.py"), "--source", "portal", "--only", ids, "--force"],
            cwd=str(ROOT),
            check=False,
        )
        report["pipeline_ran_for"] = ids
    elif run_pipeline:
        subprocess.run(
            [sys.executable, str(APP / "run_all.py"), "--source", "portal", "--resume"],
            cwd=str(ROOT),
            check=False,
        )
        report["pipeline_ran_for"] = "portal-resume"

    if sync:
        sync_script = ROOT / "sync" / "sync_to_supabase.py"
        if sync_script.exists():
            subprocess.run([sys.executable, str(sync_script)], cwd=str(ROOT), check=False)
            report["synced"] = True

    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="7-day AI strategist job discovery batch")
    parser.add_argument("--no-pipeline", action="store_true")
    parser.add_argument("--no-sync", action="store_true")
    args = parser.parse_args()

    report = discover_7day(run_pipeline=not args.no_pipeline, sync=not args.no_sync)
    print(f"7-day discovery: {report['portal_jobs_total']} portal jobs, {report['new_portal_jobs']} new")
    print(f"Report: {REPORT}")


if __name__ == "__main__":
    main()
