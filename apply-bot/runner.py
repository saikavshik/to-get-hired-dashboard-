#!/usr/bin/env python3
"""Playwright apply assistant — single posting or all listings on a careers page."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "applications"
sys.path.insert(0, str(APP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from adapters import fill_generic, fill_greenhouse, fill_lever, fill_workday  # noqa: E402
from browser_session import launch_browser, new_page, profile_ready  # noqa: E402
from listing_discovery import discover_all_listings, is_likely_listing_page  # noqa: E402
from navigate import click_apply_button, dismiss_cookie_banner, scroll_load_more, skip_sign_in_wall  # noqa: E402
from packets import build_master_index, build_packet_page, open_packet_in_browser  # noqa: E402

PROFILE = json.loads((Path(__file__).resolve().parent / "profile.json").read_text(encoding="utf-8"))
SNAPSHOT = APP / "db_snapshot.json"
APPLY_LOG = Path(__file__).resolve().parent / "apply_listings_log.json"
STANDARD_CV = ROOT / "Latest VSaiKavshik_ATS_Polished_CV.pdf"
COVER_ROOT = ROOT / "Cover Letter and Customized Cover Letters"


def parse_answers_md(path: Path) -> list[tuple[str, str]]:
    if not path.exists():
        return []
    pairs: list[tuple[str, str]] = []
    for block in path.read_text(encoding="utf-8").split("\n## ")[1:]:
        lines = block.strip().splitlines()
        if lines:
            pairs.append((lines[0], "\n".join(lines[1:]).strip()))
    return pairs


def cover_letter_for_job(job: dict) -> Path | None:
    def slug(text: str) -> str:
        return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")

    company = job.get("company") or job.get("co", "")
    role = job.get("role", "")
    expected = COVER_ROOT / f"{job['id']}_{slug(company)}_{slug(role)}.pdf"
    if expected.exists():
        return expected
    matches = sorted(COVER_ROOT.glob(f"{job['id']}_*.pdf"))
    return matches[0] if matches else None


def load_job(job_id: int) -> dict:
    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    job = next((j for j in snap["jobs"] if j["id"] == job_id), None)
    if not job:
        raise SystemExit(f"Job {job_id} not found in db_snapshot.json — run sync/sync_to_supabase.py")
    folder = ROOT / (
        "Company Careers page applications" if job.get("source") == "career_page" else "Job portal applications"
    )
    folder = folder / job["folder_slug"]
    cv_files = [STANDARD_CV] if STANDARD_CV.exists() else []
    answers = parse_answers_md(folder / "application_answers.md")
    meta_path = folder / "job_meta.json"
    ats = "unknown"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        ats = meta.get("ats_platform") or meta.get("platform", "unknown")
    return {
        "job": job,
        "folder": folder,
        "cv_path": cv_files[0] if cv_files else None,
        "cover_letter_path": cover_letter_for_job(job),
        "answers": answers,
        "ats_platform": ats,
        "apply_url": job["apply_url"],
    }


def pick_adapter(ats: str):
    a = (ats or "").lower()
    if "greenhouse" in a:
        return fill_greenhouse
    if "lever" in a:
        return fill_lever
    if "workday" in a:
        return fill_workday
    return fill_generic


def detect_platform_from_url(url: str) -> str:
    u = url.lower()
    if "greenhouse" in u:
        return "greenhouse"
    if "lever.co" in u:
        return "lever"
    if "workday" in u or "myworkdayjobs" in u:
        return "workday"
    return "generic"


def log_run(
    job_id: int,
    status: str,
    steps: list[str],
    ats: str,
    *,
    listing_title: str = "",
    listing_url: str = "",
) -> None:
    entry = {
        "job_id": job_id,
        "status": status,
        "ats_platform": ats,
        "steps_log": steps,
        "listing_title": listing_title,
        "listing_url": listing_url,
        "started_at": datetime.now(timezone.utc).isoformat(),
    }

    if SNAPSHOT.exists():
        snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        snap.setdefault("apply_runs", []).append(entry)
        SNAPSHOT.write_text(json.dumps(snap, indent=2), encoding="utf-8")

    log: list[dict] = []
    if APPLY_LOG.exists():
        log = json.loads(APPLY_LOG.read_text(encoding="utf-8"))
    log.append(entry)
    APPLY_LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")


def wait_for_human(index: int, total: int, title: str, *, skip_pause: bool = False) -> str:
    if skip_pause:
        return "needs_human"
    print(f"\n>>> [{index}/{total}] {title}")
    print(">>> Review the browser. Complete login/CAPTCHA and click Submit.")
    print(">>> Press Enter when done, or type 's' to skip remaining listings, Ctrl+C to abort...")
    try:
        line = input().strip().lower()
        if line == "s":
            return "skipped_rest"
        return "needs_human"
    except KeyboardInterrupt:
        return "cancelled"


def apply_one_posting(
    page,
    bundle: dict,
    posting_url: str,
    posting_title: str,
    job_id: int,
    *,
    confirm_submit: bool = False,
    skip_pause: bool = False,
    index: int = 1,
    total: int = 1,
) -> str:
    steps: list[str] = []
    ats = detect_platform_from_url(posting_url)
    adapter = pick_adapter(ats)

    try:
        page.goto(posting_url, wait_until="domcontentloaded", timeout=60000)
        steps.append(f"goto:{posting_url[:80]}")
        time.sleep(2)
        dismiss_cookie_banner(page, steps)
        skip_sign_in_wall(page, steps)
        click_apply_button(page, steps)
        time.sleep(1.5)
        dismiss_cookie_banner(page, steps)
        adapter(page, PROFILE, bundle["answers"], bundle["cv_path"], steps)

        if confirm_submit:
            safe = re.sub(r"[^\w\-]+", "_", posting_title[:40]).strip("_") or f"listing_{index}"
            pre_submit_screenshot = bundle["folder"] / f"pre_submit_{job_id}_{safe}.png"
            try:
                page.screenshot(path=str(pre_submit_screenshot), full_page=False)
                steps.append(f"pre_submit_screenshot:{pre_submit_screenshot.name}")
            except Exception as exc:
                steps.append(f"pre_submit_screenshot_failed:{exc}")
            submit_error = None
            submitted = False
            dismiss_cookie_banner(page, steps)
            try:
                body_text = page.locator("body").inner_text(timeout=2000).lower()
            except Exception:
                body_text = ""
            current_url = page.url.lower()
            search_surface = (
                "searchjobs" in current_url
                or "search-results" in current_url
                or "refine your search" in body_text
                or ("filters applied" in body_text and " jobs" in body_text)
            )
            login_surface = (
                "login" in current_url
                or "sign in" in body_text
                or "log in using your amazon.jobs account" in body_text
                or "login using your amazon.jobs account" in body_text
                or "password" in body_text and ("forgot your password" in body_text or "forgot password" in body_text)
            )
            landing_surface = (
                "students and graduates" in body_text
                and "professionals" in body_text
                and "who we are" in body_text
                and "learn more" in body_text
            )
            if search_surface or login_surface or landing_surface:
                if search_surface:
                    steps.append("submit_skipped:search_results_page")
                elif login_surface:
                    steps.append("submit_skipped:login_page")
                else:
                    steps.append("submit_skipped:careers_landing_page")
                status = "needs_human"
                submitted = False
                submit_attempts = []
            else:
                submit_attempts = [
                    ("css", 'button[type="submit"]'),
                    ("css", 'input[type="submit"]'),
                    ("css", ".postings-btn-submit"),
                    ("text", "Submit application"),
                    ("text", "Submit Application"),
                    ("text", "Submit"),
                ]
            contexts = [page]
            try:
                contexts.extend([frame for frame in page.frames if frame is not page.main_frame])
            except Exception:
                pass
            for context in contexts:
                for kind, target in submit_attempts:
                    try:
                        loc = context.locator(target).first if kind == "css" else context.get_by_text(target, exact=True).first
                        if loc.is_visible(timeout=1500):
                            loc.click(timeout=5000)
                            steps.append(f"submitted:{kind}:{target}")
                            submitted = True
                            break
                    except Exception as exc:
                        submit_error = exc
                if submitted:
                    break
            if submitted:
                status = "submitted"
            else:
                steps.append(f"submit_failed:{submit_error}")
                status = "needs_human"
        else:
            status = wait_for_human(index, total, posting_title, skip_pause=skip_pause)

        safe = re.sub(r"[^\w\-]+", "_", posting_title[:40]).strip("_") or f"listing_{index}"
        screenshot = bundle["folder"] / f"apply_{job_id}_{safe}.png"
        try:
            page.screenshot(path=str(screenshot), full_page=False)
            steps.append(f"screenshot:{screenshot.name}")
        except Exception:
            pass

        log_run(job_id, status, steps, ats, listing_title=posting_title, listing_url=posting_url)
        return status
    except Exception as exc:
        steps.append(f"error:{exc}")
        log_run(job_id, "failed", steps, ats, listing_title=posting_title, listing_url=posting_url)
        print(f"  Error on listing: {exc}")
        return "failed"


def discover_postings_for_job(
    job_id: int,
    *,
    headless: bool = True,
    max_listings: int = 30,
    threshold: float = 3.0,
) -> tuple[dict, list[dict]]:
    """Headless listing discovery — used by packets mode and automated apply."""
    from playwright.sync_api import sync_playwright

    bundle = load_job(job_id)
    job = bundle["job"]
    listing_url = bundle["apply_url"]

    with sync_playwright() as p:
        browser = launch_browser(p, headless=headless, use_profile=False)
        page = new_page(browser, url=listing_url, use_profile=False)
        try:
            page.goto(listing_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(2)
            if is_likely_listing_page(listing_url):
                scroll_load_more(page, [])
                postings = discover_all_listings(
                    page,
                    listing_url,
                    job["role"],
                    job.get("notes", ""),
                    threshold=threshold,
                    max_results=max_listings,
                )
            else:
                postings = []
        finally:
            try:
                browser.close()
            except Exception:
                pass

    if not postings:
        postings = [{"title": job["role"], "url": listing_url, "score": 0}]
    return bundle, postings


def run_job_packets(
    job_id: int,
    *,
    max_listings: int = 30,
    threshold: float = 3.0,
) -> None:
    """Easiest path: discover roles, open a local packet page — you apply in your own browser."""
    bundle, postings = discover_postings_for_job(
        job_id, headless=True, max_listings=max_listings, threshold=threshold
    )
    job = bundle["job"]

    print(f"Apply packet: {job['company']} — {len(postings)} role(s)")
    for i, post in enumerate(postings, 1):
        print(f"  {i}. [{post.get('score', '')}] {post['title'][:70]}")

    index_path = build_packet_page(
        job_id,
        job["company"],
        job["role"],
        bundle["cv_path"],
        bundle["answers"],
        postings,
        bundle.get("cover_letter_path"),
    )
    print(f"\nPacket saved: {index_path}")
    print("Opening in your default browser — use YOUR logged-in Chrome/Edge for apply links.")
    open_packet_in_browser(index_path)
    log_run(job_id, "packet_ready", [f"packet:{index_path.name}", f"listings:{len(postings)}"], "packet")


def run_job_listings(
    job_id: int,
    *,
    headless: bool = False,
    confirm_submit: bool = False,
    skip_pause: bool = False,
    max_listings: int = 30,
    threshold: float = 3.0,
    use_profile: bool = False,
) -> None:
    from playwright.sync_api import sync_playwright

    bundle = load_job(job_id)
    job = bundle["job"]
    listing_url = bundle["apply_url"]

    print(f"Apply assistant (all listings): {job['company']} — {job['role']}")
    print(f"Listing URL: {listing_url}")
    print(f"CV: {bundle['cv_path']}")
    if use_profile:
        print("Using saved browser profile (apply-bot/chrome-profile/) — sign-in should be skipped.")
    elif not profile_ready():
        print("Tip: run save_login.py once, or use --packets to apply in your own browser.")

    with sync_playwright() as p:
        browser = launch_browser(p, headless=headless, use_profile=use_profile)
        page = new_page(browser, url=listing_url, use_profile=use_profile)
        try:
            page.goto(listing_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(2)
            if is_likely_listing_page(listing_url):
                scroll_load_more(page, [])
                postings = discover_all_listings(
                    page,
                    listing_url,
                    job["role"],
                    job.get("notes", ""),
                    threshold=threshold,
                    max_results=max_listings,
                )
            else:
                postings = []

            if not postings:
                if is_likely_listing_page(listing_url):
                    print("No exact role-aligned posting found on listing page; skipping submit.")
                    log_run(
                        job_id,
                        "needs_human",
                        ["no_exact_role_aligned_posting", f"listing_page:{listing_url[:120]}"],
                        detect_platform_from_url(listing_url),
                        listing_title=job["role"],
                        listing_url=listing_url,
                    )
                    return
                print("Using dashboard URL as the exact posting.")
                postings = [{"title": job["role"], "url": listing_url, "score": 0}]

            print(f"\nFound {len(postings)} matching role(s) to apply:")
            for i, post in enumerate(postings, 1):
                print(f"  {i}. [{post['score']}] {post['title'][:70]}")
                print(f"     {post['url'][:100]}")

            total = len(postings)
            for i, post in enumerate(postings, 1):
                status = apply_one_posting(
                    page,
                    bundle,
                    post["url"],
                    post["title"],
                    job_id,
                    confirm_submit=confirm_submit,
                    skip_pause=skip_pause,
                    index=i,
                    total=total,
                )
                print(f"  Listing {i}/{total} status: {status}")
                if status in ("cancelled", "skipped_rest"):
                    print("Stopping remaining listings.")
                    break
                if i < total:
                    time.sleep(3)
        finally:
            try:
                if use_profile:
                    browser.close()
                else:
                    browser.close()
            except Exception:
                pass

    print(f"\nDone job_id={job_id}. Log: {APPLY_LOG}")


def run_job_single(
    job_id: int,
    *,
    headless: bool = False,
    confirm_submit: bool = False,
    skip_pause: bool = False,
    use_profile: bool = False,
) -> None:
    from playwright.sync_api import sync_playwright

    bundle = load_job(job_id)
    job = bundle["job"]
    url = bundle["apply_url"]

    print(f"Apply assistant (single URL): {job['company']} — {job['role']}")
    print(f"URL: {url}")

    with sync_playwright() as p:
        browser = launch_browser(p, headless=headless, use_profile=use_profile)
        page = new_page(browser, url=url, use_profile=use_profile)
        try:
            status = apply_one_posting(
                page,
                bundle,
                url,
                job["role"],
                job_id,
                confirm_submit=confirm_submit,
                skip_pause=skip_pause,
                index=1,
                total=1,
            )
        finally:
            try:
                browser.close()
            except Exception:
                pass

    print(f"Done. Status: {status}")


def run_all_dashboard_packets(
    *,
    max_listings: int = 30,
    threshold: float = 3.0,
    limit_jobs: int = 0,
    open_browser: bool = True,
) -> None:
    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    jobs = snap.get("jobs", [])
    if limit_jobs:
        jobs = jobs[:limit_jobs]
    print(f"Building apply packets for {len(jobs)} dashboard jobs...")
    entries: list[dict] = []
    for j in jobs:
        print(f"\n--- Job {j['id']}: {j['company']} ---")
        try:
            bundle, postings = discover_postings_for_job(
                j["id"], headless=True, max_listings=max_listings, threshold=threshold
            )
            index_path = build_packet_page(
                j["id"], j["company"], j["role"], bundle["cv_path"], bundle["answers"], postings,
                bundle.get("cover_letter_path")
            )
            entries.append({
                "job_id": j["id"],
                "company": j["company"],
                "posting_count": len(postings),
                "index_html": str(index_path),
            })
            print(f"  Packet: {len(postings)} roles -> {index_path}")
        except Exception as exc:
            print(f"  FAILED: {exc}")
    if entries:
        master = build_master_index(entries)
        print(f"\nMaster index: {master}")
        if open_browser:
            open_packet_in_browser(master)
    print("Done.")


def run_all_dashboard(
    *,
    headless: bool = False,
    confirm_submit: bool = False,
    max_listings: int = 20,
    limit_jobs: int = 0,
) -> None:
    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    jobs = snap.get("jobs", [])
    if limit_jobs:
        jobs = jobs[:limit_jobs]
    print(f"Processing {len(jobs)} dashboard jobs (expand all listings on each careers URL)...")
    for j in jobs:
        print(f"\n{'='*60}\nDashboard job {j['id']}: {j['company']}\n{'='*60}")
        try:
            run_job_listings(
                j["id"],
                headless=headless,
                confirm_submit=confirm_submit,
                max_listings=max_listings,
            )
        except Exception as exc:
            print(f"FAILED job {j['id']}: {exc}")
        time.sleep(5)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Apply assistant — default is apply packets (your browser, no sign-in)"
    )
    parser.add_argument("--job-id", type=int, help="Manifest job id (e.g. 1 for HubSpot)")
    parser.add_argument("--automate", action="store_true",
                        help="Bot fills forms in Playwright (use --use-profile after save_login.py)")
    parser.add_argument("--packets", action="store_true",
                        help="Apply packet mode (default when --job-id is used)")
    parser.add_argument("--single", action="store_true",
                        help="With --automate: apply only to manifest URL")
    parser.add_argument("--use-profile", action="store_true",
                        help="With --automate: reuse saved logins from save_login.py")
    parser.add_argument("--all-dashboard", action="store_true",
                        help="Build apply packets for every job in db_snapshot.json (default: packets)")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--confirm-submit", action="store_true")
    parser.add_argument("--skip-pause", action="store_true",
                        help="Do not wait for Enter between listings (faster, less safe)")
    parser.add_argument("--max-listings", type=int, default=30, help="Max roles per careers page")
    parser.add_argument("--threshold", type=float, default=3.0, help="Min match score for a listing")
    parser.add_argument("--limit-jobs", type=int, default=0, help="With --all-dashboard, max jobs to process")
    parser.add_argument("--queue", action="store_true")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()

    if args.all_dashboard:
        if args.automate:
            run_all_dashboard(
                headless=args.headless,
                confirm_submit=args.confirm_submit,
                max_listings=args.max_listings,
                limit_jobs=args.limit_jobs,
            )
        else:
            run_all_dashboard_packets(
                max_listings=args.max_listings,
                threshold=args.threshold,
                limit_jobs=args.limit_jobs,
            )
        return

    if args.queue:
        snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        ready = [a["job_id"] for a in snap.get("applications", []) if a.get("status") == "ready"][: args.limit]
        if args.automate:
            for jid in ready:
                run_job_listings(jid, headless=args.headless, confirm_submit=args.confirm_submit,
                                 max_listings=args.max_listings, threshold=args.threshold)
                time.sleep(10)
        else:
            entries: list[dict] = []
            for jid in ready:
                bundle, postings = discover_postings_for_job(
                    jid, headless=True, max_listings=args.max_listings, threshold=args.threshold
                )
                job = bundle["job"]
                index_path = build_packet_page(
                    jid, job["company"], job["role"], bundle["cv_path"], bundle["answers"], postings,
                    bundle.get("cover_letter_path")
                )
                entries.append({
                    "job_id": jid, "company": job["company"],
                    "posting_count": len(postings), "index_html": str(index_path),
                })
            if entries:
                master = build_master_index(entries)
                open_packet_in_browser(master)
        return

    if not args.job_id:
        parser.error("--job-id is required unless using --all-dashboard or --queue")

    use_packets = not args.automate
    if use_packets:
        run_job_packets(args.job_id, max_listings=args.max_listings, threshold=args.threshold)
        return

    if args.single:
        run_job_single(args.job_id, headless=args.headless, confirm_submit=args.confirm_submit,
                       skip_pause=args.skip_pause, use_profile=args.use_profile)
    else:
        run_job_listings(
            args.job_id,
            headless=args.headless,
            confirm_submit=args.confirm_submit,
            skip_pause=args.skip_pause,
            max_listings=args.max_listings,
            threshold=args.threshold,
            use_profile=args.use_profile,
        )


if __name__ == "__main__":
    main()
