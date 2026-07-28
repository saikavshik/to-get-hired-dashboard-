from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.goto("https://apply.deloitte.com/en_US/careers/Login")
    page.locator("#username").fill("vsaikavshik2004@gmail.com")
    page.locator("#password").fill("#@Tinauto500")
    page.get_by_role("button", name="Log in").click()
    page.wait_for_load_state("networkidle")
    page.goto("https://apply.deloitte.com/en_US/careers/ApplicationForm?jobId=359655")
    page.wait_for_timeout(4000)
    selects = page.locator("select").evaluate_all(
        "els => els.map((e,i) => ({i, id:e.id, name:e.name, label:e.closest('label')?.innerText?.slice(0,60) || e.parentElement?.innerText?.slice(0,60)}))"
    )
    print("selects", selects)
    print("file inputs", page.locator('input[type=file]').evaluate_all("els => els.map(e => e.id)"))
    b.close()
