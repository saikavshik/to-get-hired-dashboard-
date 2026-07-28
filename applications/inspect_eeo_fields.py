from playwright.sync_api import sync_playwright
import time

DECLINE = "I do not wish to provide this information"

with sync_playwright() as p:
    page = p.chromium.launch(headless=True).new_page()
    page.goto("https://apply.deloitte.com/en_US/careers/Login")
    page.locator("#username").fill("vsaikavshik2004@gmail.com")
    page.locator("#password").fill("#@Tinauto500")
    page.get_by_role("button", name="Log in").click()
    page.wait_for_load_state("networkidle")
    page.goto("https://apply.deloitte.com/en_US/careers/EEODiversity?jobId=359655")
    page.wait_for_timeout(3000)
    inputs = page.locator('input, select, textarea').evaluate_all(
        "els => els.map(e => ({tag:e.tagName,type:e.type,id:e.id,name:e.name,label:e.labels?.[0]?.innerText?.slice(0,80)||'',required:e.required, value:e.value}))"
    )
    for row in inputs:
        print(row)
