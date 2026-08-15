import re
from playwright.sync_api import Page, Playwright, sync_playwright, expect

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(channel="chrome", headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("http://127.0.0.1:8501/")
    page.get_by_role("button", name="Open Manual SSE Component").click()

    page.wait_for_timeout(2000)

    page.locator(".st-emotion-cache-6mn6c9").click()

    page.wait_for_timeout(2000)
    

    page.get_by_test_id("stChatInputTextArea").fill("hi")

    page.wait_for_timeout(2000)
    
    page.get_by_test_id("stChatInputSubmitButton").click()
    page.wait_for_timeout(2000)
    page.get_by_role("link", name="Event Object SSE").click()

    page.wait_for_timeout(2000)

    page.get_by_test_id("stChatInputTextArea").click()

    page.wait_for_timeout(2000)

    page.get_by_test_id("stChatInputTextArea").fill("hi starlette")

    page.wait_for_timeout(2000)

    page.get_by_test_id("stChatInputSubmitButton").click()

    page.wait_for_timeout(2000)

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
