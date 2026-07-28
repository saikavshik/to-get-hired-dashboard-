#!/usr/bin/env python3
"""Submit Proofpoint Workday application (R14139)."""

from __future__ import annotations

import re
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CV = ROOT / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
ANSWERS = ROOT / "Job portal applications" / "Proofpoint__Product_Manager_Data_Security" / "application_answers.md"
URL = (
    "https://proofpoint.wd5.myworkdayjobs.com/en-US/ProofpointCareers/job/"
    "Bengaluru-India---Remote/Product-Manager---Data-Security_R14139/apply/applyManually"
    "?locationCountry=c4f78be1a8f14da0ab49ce1162348a5e&locations=9583fd2193be10020fb953c0035b0000"
)

PROFILE = {
    "first": "Sai",
    "last": "Kavshik",
    "email": "vsaikavshik2004@gmail.com",
    "phone": "7892848358",
    "linkedin": "https://www.linkedin.com/in/v-s-kavshik",
    "address": "Bangalore",
    "city": "Bangalore",
    "postal": "560064",
}


def extract_cover_letter() -> str:
    text = ANSWERS.read_text(encoding="utf-8")
    m = re.search(r"### Cover letter.*?```\n(.*?)```", text, re.S)
    return m.group(1).strip() if m else ""


def fill_step1(page) -> None:
    page.locator('input[name="legalName--firstName"]').click()
    page.locator('input[name="legalName--firstName"]').fill(PROFILE["first"])
    page.locator('input[name="legalName--lastName"]').fill(PROFILE["last"])
    page.locator('input[name="legalName--firstNameLocal"]').fill(PROFILE["first"])
    page.locator('input[name="legalName--lastNameLocal"]').fill(PROFILE["last"])
    page.locator('input[name="addressLine1"]').fill(PROFILE["address"])
    page.locator('input[name="city"]').fill(PROFILE["city"])
    page.locator('input[name="postalCode"]').fill(PROFILE["postal"])
    page.locator('input[name="emailAddress"]').fill(PROFILE["email"])
    page.locator('input[name="phoneNumber"]').fill(PROFILE["phone"])

    page.locator('[data-automation-id="formField-source"] button').click()
    page.get_by_role("option", name="Proofpoint Career Page").click()
    page.get_by_role("radio", name="No").click(force=True)
    page.locator('[data-automation-id="formField-phoneType"] button').click()
    page.get_by_role("option", name="Mobile").click()


def main() -> None:
    cover = extract_cover_letter()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=150)
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=120000)
        page.wait_for_timeout(2500)
        try:
            page.get_by_role("button", name="Accept Cookies").click(timeout=4000)
        except Exception:
            pass
        fill_step1(page)
        page.wait_for_timeout(1000)
        page.get_by_role("button", name="Next").click()
        page.wait_for_timeout(5000)
        print("STEP2_URL", page.url)
        print("STEP2_TITLE", page.title())

        # Upload resume if file input visible
        if CV.exists():
            try:
                page.locator('input[type="file"]').first.set_input_files(str(CV))
                print("CV_UPLOADED")
            except Exception as exc:
                print("CV_UPLOAD_FAIL", exc)

        # Try fill linkedin / website fields
        for label in ("LinkedIn", "LinkedIn URL", "Website"):
            try:
                page.get_by_label(label, exact=False).first.fill(PROFILE["linkedin"], timeout=2000)
                print("FILLED", label)
            except Exception:
                pass

        # Cover letter / additional info textareas
        if cover:
            for loc in page.locator("textarea").all():
                try:
                    if loc.is_visible():
                        loc.fill(cover[:4000])
                        print("COVER_LETTER_FILLED")
                        break
                except Exception:
                    pass

        out = ROOT / "_proofpoint_after_step2.png"
        page.screenshot(path=str(out), full_page=True)
        print("SCREENSHOT", out)
        time.sleep(30)
        browser.close()


if __name__ == "__main__":
    main()
