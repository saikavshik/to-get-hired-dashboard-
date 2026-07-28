from playwright.sync_api import sync_playwright
import time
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
    page.wait_for_timeout(4000)
    print("1 loaded")
    page.locator('[id="901"]').set_input_files(str(CV))
    page.locator('[id="902"]').set_input_files(str(COVER))
    print("2 uploaded")
    page.locator('[id="1491"]').select_option(label="Bengaluru - Karnataka")
    page.locator('[id="880"]').select_option(label="100%")
    page.locator('[id="1492"]').select_option(label="Bengaluru - Karnataka")
    page.locator('[id="885"]').select_option(label="0%")
    print("3 locations")
    page.locator('[id="17979"]').select_option(label="No")
    page.locator('[id="17980"]').select_option(label="No")
    page.locator('[id="884"]').select_option(label="Up to 25%")
    print("4 nyc travel")
    page.locator('input[type="text"]').filter(has=page.locator("xpath=..")).last
    page.fill('input[name="17981"], input[id="17981"]', "3500000") if page.locator('[id="17981"]').count() else None
    for inp in page.locator('input[type="text"]').all():
        label = inp.evaluate("e => e.labels?.[0]?.innerText || e.name || e.id")
        if 'salary' in str(label).lower():
            inp.fill('3500000')
            print('salary via', label)
            break
    print("5 salary")
    page.get_by_role("button", name="Save and continue").click(timeout=10000)
    print("6 clicked continue", page.title())
