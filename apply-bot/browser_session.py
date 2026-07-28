#!/usr/bin/env python3
"""Reuse logins — persistent Chrome profile + optional per-site cookie files."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

BOT_DIR = Path(__file__).resolve().parent
CHROME_PROFILE = BOT_DIR / "chrome-profile"
SESSIONS_DIR = BOT_DIR / "sessions"


def site_slug_from_url(url: str) -> str:
    host = urlparse(url).netloc.lower().removeprefix("www.")
    return re.sub(r"[^\w.\-]+", "_", host) or "unknown"


def session_file_for_url(url: str) -> Path:
    return SESSIONS_DIR / f"{site_slug_from_url(url)}.json"


def session_exists_for_url(url: str) -> bool:
    return session_file_for_url(url).exists()


def profile_ready() -> bool:
    return CHROME_PROFILE.exists() and any(CHROME_PROFILE.iterdir())


def launch_browser(playwright: Any, *, headless: bool = False, use_profile: bool = True):
    """Launch Chromium. With use_profile, reuses saved logins in chrome-profile/."""
    if use_profile:
        CHROME_PROFILE.mkdir(parents=True, exist_ok=True)
        kwargs: dict[str, Any] = {
            "user_data_dir": str(CHROME_PROFILE),
            "headless": headless,
            "accept_downloads": True,
        }
        try:
            return playwright.chromium.launch_persistent_context(channel="chrome", **kwargs)
        except Exception:
            return playwright.chromium.launch_persistent_context(**kwargs)
    return playwright.chromium.launch(headless=headless)


def new_page(context_or_browser: Any, *, url: str = "", use_profile: bool = True):
    """Open a page, loading saved cookies for this site when not using persistent profile."""
    if use_profile:
        pages = context_or_browser.pages
        page = pages[0] if pages else context_or_browser.new_page()
    else:
        browser = context_or_browser
        context = browser.new_context()
        session_path = session_file_for_url(url) if url else None
        if session_path and session_path.exists():
            context = browser.new_context(storage_state=str(session_path))
        page = context.new_page()
    return page


def save_session_from_context(context: Any, url: str) -> Path:
    """Save cookies/localStorage for a site (used by save_login.py)."""
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    path = session_file_for_url(url)
    context.storage_state(path=str(path))
    meta = {
        "url": url,
        "slug": site_slug_from_url(url),
        "saved_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    }
    path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return path
