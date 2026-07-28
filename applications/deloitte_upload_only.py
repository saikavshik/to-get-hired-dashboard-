from playwright.sync_api import sync_playwright
from pathlib import Path

ROOT = Path(r"c:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired")
CV = ROOT / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
COVER = ROOT / "Cover Letter and Customized Cover Letters" / "61_Deloitte_US_Lead_Applied_AI_Engineer_II.pdf"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://apply.deloitte.com/en_US/careers/Login")
    page.locator("#username").fill("vsaikavshik2004@gmail.com")
    page.locator("#password").fill("#@Tinauto500")
    page.get_by_role("button", name="Log in").click()
    page.wait_for_load_state("networkidle")
    page.goto("https://apply.deloitte.com/en_US/careers/ApplicationForm?jobId=359655")
    page.wait_for_timeout(5000)
    page.locator('[id="901"]').set_input_files(str(CV))
    page.wait_for_timeout(3000)
    page.locator('[id="902"]').set_input_files(str(COVER))
    page.wait_for_timeout(3000)
    page.screenshot(path=str(ROOT / "applications" / "deloitte_after_upload.png"), full_page=True)
    print("resume value:", page.locator('[id="901"]').evaluate("e => e.files[0]?.name"))
    print("cover value:", page.locator('[id="902"]').evaluate("e => e.files[0]?.name"))
    browser.close()
