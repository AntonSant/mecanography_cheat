from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    page = p.chromium.launch().new_page()
    page.goto("https://www.edclub.com/sportal/program-3.placement")

    spans = page.locator("span.line.active span.token_unit")
    text = "".join(spans.all_inner_texts())

    print(text)
