from playwright.sync_api import sync_playwright
import re, time
from pathlib import Path

ROOT = Path(r"c:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired")
CV = ROOT / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
COVER = ROOT / "Cover Letter and Customized Cover Letters" / "61_Deloitte_US_Lead_Applied_AI_Engineer_II.pdf"

with sync_playwright() as p:
    page = p.chromium.launch(headless=True).new_page()
    page.goto("https://apply.deloitte.com/en_US/careers/Login")
    page.locator("#username").fill("vsaikavshik2004@gmail.com")
    page.locator("#password").fill("#@Tinauto500")
    page.get_by_role("button", name="Log in").click()
    page.wait_for_load_state("networkidle")
    page.goto("https://apply.deloitte.com/en_US/careers/ApplicationForm?jobId=359655")
    page.wait_for_timeout(3000)
    page.locator('[id="901"]').set_input_files(str(CV))
    page.locator('[id="902"]').set_input_files(str(COVER))
    page.locator('[id="1491"]').select_option(label="Bengaluru - Karnataka")
    page.locator('[id="880"]').select_option(label="100%")
    page.locator('[id="1492"]').select_option(label="Bengaluru - Karnataka")
    page.locator('[id="885"]').select_option(label="0%")
    page.locator('[id="17979"]').select_option(label="No")
    page.locator('[id="17980"]').select_option(label="No")
    page.locator('[id="884"]').select_option(label="Up to 25%")
    for inp in page.locator('input[type="text"]').all():
        label = inp.evaluate("e => e.labels?.[0]?.innerText || ''")
        if 'salary' in label.lower():
            inp.fill('3500000')
    page.get_by_role("button", name="Save and continue").click()
    page.wait_for_timeout(4000)
    print('EEO title:', page.title())
    selects = page.locator('select').evaluate_all('els => els.map(e => ({id:e.id, name:e.name, opts:[...e.options].map(o=>o.text).slice(0,8)}))')
    print('EEO selects', selects)
    print('buttons', page.locator('button').all_inner_texts())
