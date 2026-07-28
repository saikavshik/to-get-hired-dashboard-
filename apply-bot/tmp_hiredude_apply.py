#!/usr/bin/env python3
"""Complete HireDude application questions for GDUOCGWP."""

from __future__ import annotations

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PROFILE = json.loads((Path(__file__).resolve().parent / "profile.json").read_text(encoding="utf-8"))
CV = ROOT / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
URL = "https://companies.hiredude.ai/jobs/GDUOCGWP/apply"

Q1 = """I have about 1.5–2 years of hands-on performance marketing experience built alongside my B.Tech, across agency-style client work (Marga Consultancy / QD & Co.) and my own D2C business (QD Prints LLP).

At peak, I managed Rs. 6+ lakhs/month in paid media across 5 active client retainers. Platforms: Meta Ads (Facebook + Instagram), Google Ads (Search, Performance Max, Display/Remarketing), GA4, GTM, and LinkedIn Ads where relevant.

Industries: real estate, education/admissions, SaaS, F&B/franchise, and D2C merchandise.

Notable result — Indium Group (real estate): with a Rs. 40,000 controlled test budget, generated 150+ leads at Rs. 266 CPL (54% lower than the previous benchmark), 51% sales-ready leads, 27 site visits at Rs. 1,482 each, and Rs. 2.75 Cr+ pipeline influenced in 14 days.

I own the full loop: media planning, campaign setup, creative briefs, tracking, daily optimisation, funnel CRO, and reporting — not just dashboard monitoring."""

Q2 = """Hook: "The previous agency spent Rs. 24 lakhs in 6 months and got 141 site visits. We spent Rs. 40,000 in 14 days and booked 27."

Product/service: Premium residential project launch — Indium Group (real estate), via Marga Consultancy.

Target audience: Bangalore homebuyers and investors actively comparing new launches in North Bangalore.

Why it worked: It led with a painful contrast the audience already felt — wasted ad spend and poor lead quality — then promised proof, not hype. We paired it with message-matched landing pages, tighter audience stacks, and retargeting for warm visitors. The hook earned attention; the funnel and sales-ready lead quality made it convert."""

Q3 = """Yes. Through Roboprenr (coding/STEAM education franchise), I worked with the Yelahanka center team on parent-facing enrollment conversations, demo-class positioning, and local digital presence — helping convert walk-ins and inquiries into enrollments (27+ students, ~Rs. 19L, zero ad spend).

Through Daksha School of Design and Netri LMS consulting, I trained client teams on admissions funnel basics, lead follow-up, and how to use campaign insights in parent conversations.

I also regularly explain performance marketing, CRM workflows, and reporting to non-marketing stakeholders during client handoffs at Marga Consultancy."""


def main() -> None:
    if not CV.exists():
        raise SystemExit(f"CV not found: {CV}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        time.sleep(2)

        page.get_by_placeholder("Priya Sharma").fill("V. Sai Kavshik")
        page.get_by_placeholder("priya@example.com").fill(PROFILE["email"])
        page.get_by_placeholder("98765 43210").fill("78928 48358")
        page.get_by_placeholder("https://www.linkedin.com/...").fill(PROFILE["linkedin"])
        page.get_by_role("button", name="Continue to resume").click()
        page.wait_for_url("**/apply/resume", timeout=15000)
        time.sleep(1)

        page.locator('input[type="file"]').set_input_files(str(CV))
        time.sleep(2)
        page.get_by_role("button", name="Continue to questions").click()
        page.wait_for_url("**/apply/questions", timeout=15000)
        time.sleep(1)

        textareas = page.locator("textarea")
        textareas.nth(0).fill(Q1)
        textareas.nth(1).fill(Q2)
        page.get_by_role("textbox", name="Your answer", exact=True).fill(Q3)

        page.screenshot(path=str(Path(__file__).parent / "tmp_hiredude_filled.png"), full_page=True)
        print("FORM_FILLED: https://companies.hiredude.ai/jobs/GDUOCGWP/apply/questions")
        print("Ready for review. Submit requires WhatsApp verification.")
        print("Browser left open for 180s...")
        time.sleep(180)
        browser.close()


if __name__ == "__main__":
    main()
