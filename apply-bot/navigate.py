#!/usr/bin/env python3
"""Navigate career pages: open Apply, reach application form."""

from __future__ import annotations

import re
import time
from typing import Any

APPLY_PATTERN = re.compile(r"apply|submit application|start application", re.I)


GUEST_APPLY_PATTERN = re.compile(
    r"apply without|continue without|guest|no account|apply as external|"
    r"create account later|skip sign|not now",
    re.I,
)


COOKIE_PATTERN = re.compile(r"accept|agree|allow all|accept all|ok|continue", re.I)


def dismiss_cookie_banner(page: Any, log: list[str], timeout_ms: int = 3000) -> bool:
    selectors = [
        ('role', 'button', COOKIE_PATTERN),
        ('text', 'Accept All', None),
        ('text', 'Accept all', None),
        ('text', 'Accept Cookies', None),
        ('text', 'I Agree', None),
        ('css', '#truste-consent-button', None),
        ('css', 'button[id*="accept" i]', None),
        ('css', 'button[class*="accept" i]', None),
    ]
    contexts = [page]
    try:
        contexts.extend([frame for frame in page.frames if frame is not page.main_frame])
    except Exception:
        pass
    for context in contexts:
        for kind, *rest in selectors:
            try:
                if kind == 'role':
                    loc = context.get_by_role(rest[0], name=rest[1]).first
                elif kind == 'text':
                    loc = context.get_by_text(rest[0], exact=False).first
                else:
                    loc = context.locator(rest[0]).first
                if loc.is_visible(timeout=1000):
                    loc.click(timeout=timeout_ms)
                    log.append(f"cookie_dismissed:{kind}")
                    time.sleep(1)
                    return True
            except Exception:
                continue
    return False


def skip_sign_in_wall(page: Any, log: list[str], timeout_ms: int = 5000) -> bool:
    """Prefer guest / external apply so you don't need to sign in to the careers portal."""
    guest_selectors = [
        ('text', 'Apply without account', None),
        ('text', 'Continue without signing in', None),
        ('text', 'Apply as external candidate', None),
        ('text', 'Apply as a guest', None),
        ('text', 'Continue as guest', None),
        ('role', 'link', GUEST_APPLY_PATTERN),
        ('role', 'button', GUEST_APPLY_PATTERN),
        ('css', 'a[href*="apply"][href*="guest"]', None),
    ]
    for kind, *rest in guest_selectors:
        try:
            if kind == 'role':
                loc = page.get_by_role(rest[0], name=rest[1]).first
            elif kind == 'text':
                loc = page.get_by_text(rest[0], exact=False).first
            else:
                loc = page.locator(rest[0]).first
            if loc.is_visible(timeout=1500):
                loc.click(timeout=timeout_ms)
                log.append(f"skipped_signin:{kind}")
                time.sleep(2)
                return True
        except Exception:
            continue
    log.append("signin_wall:none")
    return False


def click_apply_button(page: Any, log: list[str], timeout_ms: int = 8000) -> bool:
    """Try to open the application form from a job detail or listing page."""
    selectors = [
        ('role', 'link', APPLY_PATTERN),
        ('role', 'button', APPLY_PATTERN),
        ('text', 'Apply', None),
        ('text', 'Apply now', None),
        ('text', 'Apply for this job', None),
        ('css', 'a[href*="apply"]', None),
        ('css', 'button[data-automation-id="applyButton"]', None),
    ]
    for _ in range(4):
        contexts = [page]
        try:
            contexts.extend([frame for frame in page.frames if frame is not page.main_frame])
        except Exception:
            pass

        for context in contexts:
            for kind, *rest in selectors:
                try:
                    if kind == 'role':
                        loc = context.get_by_role(rest[0], name=rest[1]).first
                    elif kind == 'text':
                        loc = context.get_by_text(rest[0], exact=False).first
                    else:
                        loc = context.locator(rest[0]).first
                    if loc.is_visible(timeout=2000):
                        loc.click(timeout=timeout_ms)
                        log.append(f"clicked_apply:{kind}")
                        time.sleep(2)
                        return True
                except Exception:
                    continue
        time.sleep(1)
    log.append("apply_button:not_found")
    return False


def scroll_load_more(page: Any, log: list[str], max_clicks: int = 3) -> None:
    """Click 'Load more' / 'Show more' on listing pages."""
    for _ in range(max_clicks):
        try:
            btn = page.get_by_role("button", name=re.compile(r"load more|show more|see more", re.I)).first
            if btn.is_visible(timeout=1500):
                btn.click()
                log.append("listing:load_more")
                time.sleep(2)
            else:
                break
        except Exception:
            break
    try:
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(1)
        log.append("listing:scrolled")
    except Exception:
        pass
