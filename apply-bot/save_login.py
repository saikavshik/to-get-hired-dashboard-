#!/usr/bin/env python3
"""One-time login — sign in once; future apply runs reuse this browser profile."""

from __future__ import annotations

import argparse
import time
from urllib.parse import urlparse

from browser_session import CHROME_PROFILE, launch_browser, save_session_from_context, site_slug_from_url


DEFAULT_SITES = {
    "hubspot": "https://www.hubspot.com/careers/jobs?q=marketing",
    "google": "https://careers.google.com/jobs/results/?q=marketing",
    "workday": "https://salesforce.wd12.myworkdayjobs.com/External_Career_Site",
    "linkedin": "https://www.linkedin.com/jobs/",
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sign in once — saved to apply-bot/chrome-profile/ for all future runs"
    )
    parser.add_argument("--url", help="Careers page URL to open (e.g. HubSpot careers)")
    parser.add_argument("--site", choices=sorted(DEFAULT_SITES), help="Preset site shortcut")
    args = parser.parse_args()

    url = args.url or (DEFAULT_SITES[args.site] if args.site else None)
    if not url:
        parser.error("Provide --url or --site (hubspot, google, workday, linkedin)")

    slug = site_slug_from_url(url)
    print(f"Opening browser for: {url}")
    print(f"Profile folder: {CHROME_PROFILE}")
    print()
    print("1. Sign in to the careers site (Google SSO, email, etc.)")
    print("2. When you see the careers/jobs page while logged in, return here")
    print("3. Press Enter to save and close")
    print()

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        context = launch_browser(p, headless=False, use_profile=True)
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        try:
            input("Press Enter after you are logged in... ")
        except KeyboardInterrupt:
            print("\nCancelled.")
            return
        try:
            save_session_from_context(context, url)
        except Exception:
            pass
        try:
            context.close()
        except Exception:
            pass

    print(f"\nSaved. Future runs with --use-profile skip sign-in for {urlparse(url).netloc}.")
    print(f"Try: python apply-bot\\runner.py --job-id 1 --use-profile")


if __name__ == "__main__":
    main()
