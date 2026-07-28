#!/usr/bin/env python3
"""Scrape job descriptions via Firecrawl with best-match resolution."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
SCRAPE_DIR = ROOT / ".firecrawl" / "applications"
PROGRESS_PATH = APP_DIR / "scrape_progress.json"

SENIOR_TERMS = re.compile(
    r"\b(senior|sr\.|director|vp|principal|staff|10\+|8\+|5\+ years|mba|pgdm|lead architect)\b",
    re.I,
)

MATCH_WEIGHTS = {
    "growth": 3, "performance": 3, "marketing": 2, "analyst": 3, "associate": 3,
    "digital": 2, "demand": 2, "science": 2, "consult": 2, "strategy": 2,
    "ai": 2, "martech": 3, "analytics": 2, "acquisition": 2, "cloud": 1,
    "crm": 2, "automation": 2, "product": 1, "business": 1, "technology": 1,
    "management": 1, "consultant": 2, "executive": 1, "graduate": 2, "entry": 2,
}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_progress() -> dict:
    if PROGRESS_PATH.exists():
        return json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return {"completed": {}, "failed": {}}


def save_progress(progress: dict) -> None:
    PROGRESS_PATH.write_text(json.dumps(progress, indent=2), encoding="utf-8")


def detect_platform(url: str) -> str:
    u = url.lower()
    if "myworkdayjobs" in u or "workday" in u or "apply.deloitte" in u:
        return "workday"
    if "greenhouse.io" in u or "boards.greenhouse" in u:
        return "greenhouse"
    if "lever.co" in u:
        return "lever"
    if "careers.google.com" in u or "metacareers.com" in u:
        return "google_meta"
    if "amazon.jobs" in u:
        return "amazon"
    if "jobs.apple.com" in u:
        return "apple"
    if "eightfold.ai" in u:
        return "eightfold"
    return "generic"


def _firecrawl_executable() -> list[str]:
    """Resolve firecrawl CLI on Windows (firecrawl.cmd) and via node fallback."""
    for name in ("firecrawl.cmd", "firecrawl"):
        found = shutil.which(name)
        if found:
            return [found]
    npm_cmd = Path(os.environ.get("APPDATA", "")) / "npm" / "firecrawl.cmd"
    if npm_cmd.exists():
        return [str(npm_cmd)]
    node = shutil.which("node")
    script = (
        Path(os.environ.get("APPDATA", ""))
        / "npm" / "node_modules" / "firecrawl-cli" / "dist" / "index.js"
    )
    if node and script.exists():
        return [node, str(script)]
    return ["firecrawl"]


def firecrawl_scrape(url: str, out_file: Path, wait_ms: int = 3000) -> tuple[bool, str]:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    exe = _firecrawl_executable()
    cmd = [*exe, "scrape", url, "-o", str(out_file), "--wait-for", str(wait_ms)]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=120,
            encoding="utf-8", errors="replace",
        )
        if result.returncode != 0:
            return False, (result.stderr or result.stdout or "firecrawl failed").strip()
        if out_file.exists() and out_file.stat().st_size > 100:
            return True, out_file.read_text(encoding="utf-8", errors="replace")
        return False, "empty scrape output"
    except subprocess.TimeoutExpired:
        return False, "firecrawl timeout"
    except FileNotFoundError:
        return False, "firecrawl CLI not found"
    except OSError as exc:
        return False, str(exc)


def extract_links(markdown: str, base_url: str) -> list[tuple[str, str]]:
    """Return (title, url) pairs from markdown links."""
    links: list[tuple[str, str]] = []
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", markdown):
        title, href = m.group(1).strip(), m.group(2).strip()
        if href.startswith("#") or href.startswith("mailto:"):
            continue
        full = urljoin(base_url, href)
        links.append((title, full))
    # bare URLs on job-like paths
    for m in re.finditer(r"https?://[^\s\)\]\"']+", markdown):
        u = m.group(0).rstrip(".,)")
        if any(k in u.lower() for k in ("job", "career", "position", "opening", "requisition")):
            links.append(("", u))
    return links


def is_job_link(url: str) -> bool:
    u = url.lower()
    if any(x in u for x in ("linkedin.com", "facebook.com", "twitter.com", "instagram.com")):
        return False
    patterns = (
        "/jobs/", "/job/", "/careers/", "/career/", "/position/", "/opening/",
        "jobdetail", "job-detail", "requisition", "greenhouse.io", "lever.co",
        "myworkdayjobs", "results/", "listing/", "search-results",
    )
    return any(p in u for p in patterns)


def tokenize_role(text: str) -> set[str]:
    words = set(re.findall(r"[a-z]{3,}", text.lower()))
    return words


def score_listing(title: str, url: str, target_role: str, target_notes: str) -> float:
    blob = f"{title} {url}".lower()
    if SENIOR_TERMS.search(blob):
        return -10.0
    target_tokens = tokenize_role(f"{target_role} {target_notes}")
    score = 0.0
    for tok in target_tokens:
        if tok in MATCH_WEIGHTS and tok in blob:
            score += MATCH_WEIGHTS[tok]
    # title overlap bonus
    title_l = title.lower()
    for tok in target_tokens:
        if len(tok) > 4 and tok in title_l:
            score += 1.5
    return score


def pick_best_listing(
    links: list[tuple[str, str]],
    target_role: str,
    target_notes: str,
    threshold: float = 4.0,
) -> tuple[str, str, float] | None:
    candidates: list[tuple[float, str, str]] = []
    for title, url in links:
        if not is_job_link(url):
            continue
        s = score_listing(title, url, target_role, target_notes)
        if s > 0:
            candidates.append((s, title or url, url))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    best_score, best_title, best_url = candidates[0]
    if best_score < threshold:
        return None
    return best_title, best_url, best_score


def fallback_jd(job: dict) -> str:
    return (
        f"# {job['role']}\n\n"
        f"**Company:** {job['co']}\n"
        f"**Location:** {job.get('region', '')}\n"
        f"**Type:** {job.get('type', '')}\n"
        f"**Salary:** {job.get('sal', '')}\n\n"
        f"## Overview\n\n{job.get('notes', '')}\n\n"
        f"## Apply\n\n{job.get('url', '')}\n"
    )


def default_screening_questions(job: dict, platform: str) -> list[dict]:
    loc = job.get("loc", "")
    sal = job.get("sal", "")
    abroad = loc == "ABROAD"
    return [
        {"question": "Years of relevant experience", "answer": "0-2 years (founder + consulting since 2023)"},
        {"question": "Highest education", "answer": "B.Tech Computer Science Engineering (AI/ML), Presidency University, 2026"},
        {"question": "Work authorization", "answer": (
            "Indian citizen. Open to remote from India. "
            + ("Seeking visa sponsorship for international roles." if abroad else "Eligible to work in India.")
        )},
        {"question": "Willing to relocate", "answer": "Yes for the right role; prefer remote where offered."},
        {"question": "Expected compensation", "answer": f"Top of stated band ({sal}) given Rs. 2.75 Cr+ pipeline on Rs. 40K test spend track record and Rs. 2.75 Cr+ pipeline delivered."},
        {"question": "Notice period / availability", "answer": "Available immediately upon graduation (2026)."},
        {"question": "Why this role", "answer": job.get("notes", "")[:500]},
        {"question": "Platform notes", "answer": f"ATS platform detected: {platform}. Prepare knockout answers before applying."},
    ]


def scrape_job(job: dict, folder: Path, *, force: bool = False) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    job_id = str(job["id"])
    meta_path = folder / "job_meta.json"
    jd_path = folder / "job_description.md"
    log_path = folder / "scrape_log.txt"

    if meta_path.exists() and jd_path.exists() and not force:
        return json.loads(meta_path.read_text(encoding="utf-8"))

    url = job["url"]
    platform = detect_platform(url)
    logs: list[str] = [f"[{_now()}] start id={job_id} platform={platform} url={url}"]

    scrape_file = SCRAPE_DIR / f"job_{job_id}_listing.md"
    ok, content = firecrawl_scrape(url, scrape_file)
    status = "resolved"
    resolved_url = url
    resolved_title = job["role"]
    match_score = 0.0
    jd_text = ""
    screening = default_screening_questions(job, platform)

    if ok:
        links = extract_links(content, url)
        logs.append(f"[{_now()}] listing links found: {len(links)}")
        pick = pick_best_listing(links, job["role"], job.get("notes", ""))
        if pick:
            resolved_title, resolved_url, match_score = pick
            logs.append(f"[{_now()}] best match score={match_score} url={resolved_url}")
            detail_file = SCRAPE_DIR / f"job_{job_id}_detail.md"
            ok2, detail = firecrawl_scrape(resolved_url, detail_file, wait_ms=4000)
            if ok2:
                jd_text = f"# {resolved_title}\n\nSource: {resolved_url}\n\n{detail}"
                status = "resolved"
            else:
                logs.append(f"[{_now()}] detail scrape failed: {detail}")
                jd_text = f"# {resolved_title}\n\nSource: {resolved_url}\n\n{content[:12000]}"
                status = "partial"
        else:
            logs.append(f"[{_now()}] no listing match above threshold; using page content")
            if len(content.strip()) > 300:
                jd_text = f"# {job['role']}\n\nSource: {url}\n\n{content[:15000]}"
                status = "partial"
            else:
                jd_text = fallback_jd(job)
                status = "fallback_metadata"
    else:
        logs.append(f"[{_now()}] listing scrape failed: {content}")
        jd_text = fallback_jd(job)
        status = "fallback_metadata"

    jd_path.write_text(jd_text, encoding="utf-8")
    log_path.write_text("\n".join(logs) + "\n", encoding="utf-8")

    meta = {
        "id": job["id"],
        "company": job["co"],
        "role": job["role"],
        "url": url,
        "resolved_posting_url": resolved_url,
        "resolved_title": resolved_title,
        "match_score": match_score,
        "platform": platform,
        "scrape_status": status,
        "scraped_at": _now(),
        "location": job.get("region", ""),
        "salary": job.get("sal", ""),
        "job_type": job.get("type", ""),
        "screening_questions": screening,
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    time.sleep(1.5)  # rate limit courtesy
    return meta
