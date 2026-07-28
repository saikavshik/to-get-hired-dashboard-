#!/usr/bin/env python3
"""Discover all CV-aligned job postings on a careers listing page (Playwright)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

APP = Path(__file__).resolve().parent.parent / "applications"
sys.path.insert(0, str(APP))

from scrape_jobs import (  # noqa: E402
    is_job_link,
    score_listing,
    SENIOR_TERMS,
    tokenize_role,
)

SKIP_URL_PARTS = (
    "linkedin.com", "facebook.com", "twitter.com", "instagram.com",
    "privacy", "cookie", "terms", "login", "signin", "signup",
    "/blog/", "/news/", "/press/", "/products/", "#",
)

SKIP_TITLE_PARTS = (
    "learn more about", "privacy", "cookie", "sign in", "log in",
    "careers home", "back to", "view all",
)

ROLE_STOP_TERMS = {
    "associate", "analyst", "manager", "specialist", "senior", "lead",
    "digital", "performance", "remote", "india", "global", "team",
}


def _role_signal_ok(title: str, url: str, target_role: str) -> bool:
    target_terms = set(tokenize_role(target_role)) - ROLE_STOP_TERMS
    if not target_terms:
        return True
    parsed = urlparse(url)
    haystack_terms = set(tokenize_role(f"{title} {parsed.netloc} {parsed.path}"))
    overlap = target_terms & haystack_terms
    if len(overlap) >= min(2, len(target_terms)):
        return True

    target_is_marketing = bool({"marketing", "growth", "demand", "generation", "gtm"} & target_terms)
    marketing_signal = {"marketing", "growth", "demand", "generation", "gtm", "go", "market"} & haystack_terms
    return target_is_marketing and bool(marketing_signal) and bool(overlap)


def _same_host(base: str, url: str) -> bool:
    try:
        return urlparse(base).netloc.replace("www.", "") == urlparse(url).netloc.replace("www.", "")
    except Exception:
        return True


def _collect_links_playwright(page: Any, base_url: str) -> list[tuple[str, str]]:
    try:
        raw: list[dict] = page.evaluate(
            """() => Array.from(document.querySelectorAll('a[href]')).map(a => ({
                title: (a.innerText || a.getAttribute('aria-label') || a.title || '').trim().replace(/\\s+/g, ' '),
                href: a.href
            })).filter(x => x.href && x.href.startsWith('http'))"""
        )
    except Exception:
        raw = []

    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    for item in raw:
        title = (item.get("title") or "").strip()
        href = (item.get("href") or "").strip()
        if not href or href in seen:
            continue
        seen.add(href)
        out.append((title, href))
    return out


def discover_all_listings(
    page: Any,
    listing_url: str,
    target_role: str,
    target_notes: str,
    *,
    threshold: float = 3.0,
    max_results: int = 30,
    same_domain_only: bool = True,
) -> list[dict]:
    """
    Return scored postings: [{title, url, score}, ...] sorted best-first.
    """
    links = _collect_links_playwright(page, listing_url)
    candidates: list[tuple[float, str, str]] = []
    seen_urls: set[str] = set()

    for title, url in links:
        if any(s in url.lower() for s in SKIP_URL_PARTS):
            continue
        if title and any(s in title.lower() for s in SKIP_TITLE_PARTS):
            continue
        if same_domain_only and not _same_host(listing_url, url):
            if not is_job_link(url):
                continue
        if not is_job_link(url) and not any(
            k in url.lower() for k in ("/jobs/", "/job/", "/careers/", "greenhouse", "lever", "workday")
        ):
            continue
        if SENIOR_TERMS.search(f"{title} {url}"):
            continue
        title_lower = title.lower()
        target_lower = target_role.lower()
        if re.search(r"\b(sr|sr\.|senior|principal|staff|director|vp)\b", title_lower):
            continue
        if re.search(r"\b(lead|head)\b", title_lower) and not re.search(r"\b(lead|head)\b", target_lower):
            continue
        if not _role_signal_ok(title, url, target_role):
            continue
        score = score_listing(title, url, target_role, target_notes)
        if score < threshold:
            continue
        norm = url.split("#")[0].rstrip("/")
        if norm in seen_urls:
            continue
        seen_urls.add(norm)
        candidates.append((score, title or norm, url))

    candidates.sort(key=lambda x: (-x[0], x[1]))
    results: list[dict] = []
    for score, title, url in candidates[:max_results]:
        results.append({"title": title, "url": url, "score": round(score, 2)})
    return results


def is_likely_listing_page(url: str) -> bool:
    u = url.lower()
    parsed = urlparse(u)
    if parsed.netloc.startswith("careers.") and parsed.path in ("", "/"):
        return True
    if parsed.path.lower() in ("/jobs/careers", "/jobs/careers/"):
        return True
    if "/jobs/gtm-strategy-operations/" in u:
        return True
    direct_patterns = (
        "/jobs/results/",
        "/en/jobs/",
        "/pt/jobs/",
        "/job/",
        "/jobs/",
        "greenhouse.io/",
        "jobs.lever.co/",
        "oraclecloud.com/",
    )
    if any(x in u for x in direct_patterns) and not any(
        x in u for x in ("search?", "?search", "?q=", "search=", "search-results", "searchjobs", "/jobs?q=", "/jobs/?q=", "query=")
    ):
        return False
    if any(x in u for x in ("?q=", "?search", "search=", "search", "results", "keyword=", "query=", "/jobs?q", "/jobs/?q")):
        return True
    if "open-positions" in u or "department=" in u:
        return True
    if u.endswith("/jobs") or u.endswith("/careers"):
        return True
    return False
