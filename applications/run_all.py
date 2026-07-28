#!/usr/bin/env python3
"""Batch pipeline: scrape, tailor CV, generate application answers."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(APP_DIR))

from job_inventory import (  # noqa: E402
    APPS_ROOT,
    PORTAL_APPS_ROOT,
    PORTAL_MANIFEST_PATH,
    build_manifest,
    get_job_by_id,
    load_manifest,
)
from scrape_jobs import load_progress, save_progress, scrape_job  # noqa: E402
from tailor_cv import extract_keywords, tailor_cv_for_job  # noqa: E402
from generate_answers import generate_for_folder  # noqa: E402

PROFILE_VERSION = "ai-gtm-product-growth-operator-v4"


def company_file_slug(company: str) -> str:
    return re.sub(r"[^\w]", "", company.split()[0]) or "Company"


def load_all_manifests(source: str) -> list[dict]:
    career = load_manifest(APP_DIR / "jobs_manifest.json")
    portal: list[dict] = []
    if source in ("portal", "all") and PORTAL_MANIFEST_PATH.exists():
        portal = load_manifest(PORTAL_MANIFEST_PATH)
    if source == "careers":
        return career
    if source == "portal":
        return portal
    return career + portal


def process_job(job: dict, *, force: bool = False, skip_scrape: bool = False) -> dict:
    folder = Path(job["folder_path"])
    folder.mkdir(parents=True, exist_ok=True)

    if skip_scrape and (folder / "job_description.md").exists():
        meta_path = folder / "job_meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        meta.setdefault("scrape_status", "skipped")
    else:
        meta = scrape_job(job, folder, force=force)

    jd_path = folder / "job_description.md"
    if not jd_path.exists():
        jd_path.write_text(
            f"# {job.get('role', '')} @ {job.get('co', '')}\n\n"
            f"Apply: {job.get('url', '')}\n\n{job.get('notes', '')}\n",
            encoding="utf-8",
        )
    jd_text = jd_path.read_text(encoding="utf-8")

    keywords_info = extract_keywords(jd_text, job.get("role", ""), job.get("notes", ""))
    (folder / "keywords.json").write_text(
        json.dumps({"keywords": keywords_info, "source": meta.get("scrape_status")}, indent=2),
        encoding="utf-8",
    )

    cv_name = f"VSaiKavshik_ATS_CV__{company_file_slug(job['co'])}.pdf"
    cv_path = folder / cv_name
    tailor_result = tailor_cv_for_job(job, jd_text, cv_path)

    keywords_full = {
        **tailor_result,
        "keywords": tailor_result.get("keywords", keywords_info),
    }
    (folder / "keywords.json").write_text(json.dumps(keywords_full, indent=2), encoding="utf-8")

    generate_for_folder(folder, job)

    meta_path = folder / "job_meta.json"
    job_meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    job_meta.update({
        "profile_version": PROFILE_VERSION,
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "job_id": job.get("id"),
        "source": job.get("source", "career_page"),
    })
    meta_path.write_text(json.dumps(job_meta, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "id": job["id"],
        "company": job["co"],
        "role": job["role"],
        "folder": job["folder"],
        "scrape_status": meta.get("scrape_status"),
        "coverage": tailor_result.get("coverage"),
        "cv_path": str(cv_path),
        "status": "ok",
    }


def write_batch_status(results: list[dict], path: Path) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    ok = [r for r in results if r.get("status") == "ok"]
    fail = [r for r in results if r.get("status") != "ok"]
    lines = [
        f"# Batch Status — {now}",
        "",
        f"**Profile:** {PROFILE_VERSION}",
        f"**Total processed:** {len(results)} | **OK:** {len(ok)} | **Failed:** {len(fail)}",
        "",
        "## Results",
        "",
        "| ID | Company | Role | Scrape | CV Coverage | Folder |",
        "|----|---------|------|--------|-------------|--------|",
    ]
    for r in sorted(results, key=lambda x: x["id"]):
        lines.append(
            f"| {r['id']} | {r.get('company','')} | {r.get('role','')[:40]} | "
            f"{r.get('scrape_status','')} | {r.get('coverage','')} | `{r.get('folder','')}` |"
        )
    if fail:
        lines.extend(["", "## Failures", ""])
        for r in fail:
            lines.append(f"- ID {r['id']}: {r.get('error', 'unknown')}")
    path.write_text("\n".join(lines), encoding="utf-8")


def maybe_sync() -> None:
    sync_script = ROOT / "sync" / "sync_to_supabase.py"
    if sync_script.exists():
        import subprocess
        subprocess.run([sys.executable, str(sync_script)], cwd=str(ROOT), check=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run tailored CV pipeline")
    parser.add_argument("--from-id", type=int, default=1)
    parser.add_argument("--to-id", type=int, default=9999)
    parser.add_argument("--only", type=str, default="", help="Comma-separated job ids")
    parser.add_argument("--resume", action="store_true", help="Skip completed jobs")
    parser.add_argument("--force", action="store_true", help="Reprocess even if complete")
    parser.add_argument("--skip-scrape", action="store_true", help="Reuse existing job_description.md")
    parser.add_argument("--rebuild-manifest", action="store_true")
    parser.add_argument("--source", choices=["careers", "portal", "all"], default="careers")
    parser.add_argument("--sync", action="store_true", help="Sync to Supabase/local DB after batch")
    args = parser.parse_args()

    if args.rebuild_manifest or not (APP_DIR / "jobs_manifest.json").exists():
        build_manifest()

    manifest = load_all_manifests(args.source)
    progress = load_progress()

    if args.only:
        ids = {int(x.strip()) for x in args.only.split(",") if x.strip()}
        jobs = [j for j in manifest if j["id"] in ids]
    else:
        jobs = [j for j in manifest if args.from_id <= j["id"] <= args.to_id]

    results: list[dict] = []
    for job in jobs:
        jid = str(job["id"])
        if args.resume and not args.force and jid in progress.get("completed", {}):
            results.append(progress["completed"][jid])
            print(f"  skip id={jid} (resume)")
            continue
        print(f"Processing id={jid} {job['co']} ...")
        try:
            result = process_job(job, force=args.force, skip_scrape=args.skip_scrape)
            progress.setdefault("completed", {})[jid] = result
            progress.get("failed", {}).pop(jid, None)
            results.append(result)
            print(f"  done scrape={result['scrape_status']} coverage={result['coverage']}")
        except Exception as exc:
            err = {
                "id": job["id"],
                "company": job["co"],
                "role": job["role"],
                "folder": job["folder"],
                "status": "failed",
                "error": str(exc),
            }
            progress.setdefault("failed", {})[jid] = err
            results.append(err)
            print(f"  FAILED: {exc}")
        save_progress(progress)

    write_batch_status(results, APP_DIR / "BATCH_STATUS.md")
    print(f"\nBatch complete. See {APP_DIR / 'BATCH_STATUS.md'}")

    if args.sync:
        maybe_sync()


if __name__ == "__main__":
    main()
