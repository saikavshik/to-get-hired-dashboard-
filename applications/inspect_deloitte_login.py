from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page()
    page.goto("https://apply.deloitte.com/en_US/careers/Login")
    page.wait_for_timeout(3000)
    print("title", page.title())
    inputs = page.locator("input").evaluate_all(
        "els => els.map(e => ({type:e.type,id:e.id,name:e.name,placeholder:e.placeholder}))"
    )
    print("inputs", inputs)
    print("buttons", page.locator("button").all_inner_texts())
    b.close()
