#!/usr/bin/env python3
"""Complete Deloitte US application 359655 end-to-end."""

from __future__ import annotations

import re
import time
from datetime import date
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired")
CV = ROOT / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
COVER = ROOT / "Cover Letter and Customized Cover Letters" / "61_Deloitte_US_Lead_Applied_AI_Engineer_II.pdf"
EMAIL = "vsaikavshik2004@gmail.com"
PASSWORD = "#@Tinauto500"
APP_URL = "https://apply.deloitte.com/en_US/careers/ApplicationForm?jobId=359655"
LOGIN_URL = "https://apply.deloitte.com/en_US/careers/Login"
DECLINE = "I do not wish to provide this information"


def fill_salary(page) -> None:
    for inp in page.locator('input[type="text"]').all():
        label = inp.evaluate("e => e.labels?.[0]?.innerText || ''")
        if "salary" in label.lower():
            inp.fill("3500000")
            return


def fill_step3(page) -> None:
    page.locator('[id="901"]').set_input_files(str(CV))
    time.sleep(1)
    page.locator('[id="902"]').set_input_files(str(COVER))
    time.sleep(1)
    try:
        page.locator(".field:has-text('How did you hear') .select2-selection").click()
        page.locator(".select2-search__field").last.fill("LinkedIn")
        page.locator(".select2-results__option").filter(has_text="LinkedIn").first.click()
    except Exception:
        pass
    page.locator('[id="1491"]').select_option(label="Bengaluru - Karnataka")
    page.locator('[id="880"]').select_option(label="100%")
    page.locator('[id="1492"]').select_option(label="Bengaluru - Karnataka")
    page.locator('[id="885"]').select_option(label="0%")
    page.locator('[id="17979"]').select_option(label="No")
    page.locator('[id="17980"]').select_option(label="No")
    page.locator('[id="884"]').select_option(label="Up to 25%")
    fill_salary(page)


def fill_eeo(page) -> None:
    for sid in ("218", "219", "220", "221"):
        page.locator(f'[id="{sid}"]').select_option(label=DECLINE)
    page.get_by_role("button", name="Save and continue").click()
    page.wait_for_timeout(3000)
    page.locator('[id="231"]').fill("Sai Kavshik")
    page.locator('[id="232"]').fill(date.today().isoformat())
    page.locator('[id="230_578"]').check()
    page.get_by_role("button", name="Save and continue").click()
    page.wait_for_timeout(4000)


def main() -> None:
    with sync_playwright() as p:
        page = p.chromium.launch(headless=True).new_page()
        page.set_default_timeout(60000)

        page.goto(LOGIN_URL)
        page.locator("#username").fill(EMAIL)
        page.locator("#password").fill(PASSWORD)
        page.get_by_role("button", name="Log in").click()
        page.wait_for_load_state("networkidle")

        page.goto(APP_URL)
        page.wait_for_timeout(3000)

        fill_step3(page)
        page.get_by_role("button", name="Save and continue").click()
        page.wait_for_timeout(4000)
        print("After step 3:", page.title())

        fill_eeo(page)
        print("After EEO:", page.title(), page.url)

        submit = page.get_by_role("button", name=re.compile("^Submit", re.I))
        if submit.count():
            submit.first.click()
            page.wait_for_timeout(6000)
            print("Submitted:", page.title(), page.url)
            print(page.locator("body").inner_text()[:1000])
        else:
            print("No submit button. Buttons:", page.locator("button").all_inner_texts())
            print(page.locator("body").inner_text()[:1000])

        page.screenshot(path=str(ROOT / "applications" / "deloitte_submit_result.png"), full_page=True)


if __name__ == "__main__":
    main()
