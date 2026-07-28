#!/usr/bin/env python3
"""Parse job leads from dashboard source into jobs_manifest.json."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS_ROOT = ROOT / "Company Careers page applications"
PORTAL_APPS_ROOT = ROOT / "Job portal applications"
MANIFEST_PATH = Path(__file__).resolve().parent / "jobs_manifest.json"
PORTAL_MANIFEST_PATH = Path(__file__).resolve().parent / "portal_jobs_manifest.json"

sys.path.insert(0, str(ROOT))
from export_dashboard_jobs import build_jobs  # noqa: E402


def slugify(company: str, role: str) -> str:
    """Build filesystem-safe folder name: Company__Role."""

    def clean(s: str) -> str:
        s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
        s = re.sub(r"[\s/]+", "_", s.strip())
        s = re.sub(r"_+", "_", s)
        return s[:80].strip("_")

    return f"{clean(company)}__{clean(role)}"


def parse_jobs_from_source() -> list[dict]:
    """Load 60 CV-filtered jobs from export_dashboard_jobs (same as HTML JOBS array)."""
    return build_jobs()


def assign_folder_slugs(jobs: list[dict]) -> list[dict]:
    seen: dict[str, int] = {}
    out: list[dict] = []
    for j in jobs:
        base = slugify(j["co"], j["role"])
        if base in seen:
            seen[base] += 1
            folder = f"{base}__id{j['id']}"
        else:
            seen[base] = 1
            folder = base
        record = dict(j)
        record["folder"] = folder
        apps_root = PORTAL_APPS_ROOT if record.get("source") == "portal" else APPS_ROOT
        record["folder_path"] = str(apps_root / folder)
        out.append(record)
    return out


def load_manifest(path: Path = MANIFEST_PATH) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_manifest(jobs: list[dict], path: Path = MANIFEST_PATH) -> Path:
    path.write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def build_manifest() -> list[dict]:
    jobs = parse_jobs_from_source()
    jobs = assign_folder_slugs(jobs)
    save_manifest(jobs)
    return jobs


def get_job_by_id(job_id: int, manifest: list[dict] | None = None) -> dict | None:
    manifest = manifest or load_manifest()
    for j in manifest:
        if j.get("id") == job_id:
            return j
    return None


if __name__ == "__main__":
    jobs = build_manifest()
    print(f"Wrote {len(jobs)} jobs to {MANIFEST_PATH}")
