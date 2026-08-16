import asyncio
import pytest
import re
from playwright.async_api import async_playwright, expect

# Change this to the URL of the webchat UI you want to test
CHAT_UI_URL = "http://127.0.0.1:8501" 

@pytest.mark.asyncio
async def test_page_navigation():
    async with async_playwright() as p:
        # 1. Launch a browser (headless=False lets you watch the magic happen)
        browser = await p.chromium.launch(headless=False, slow_mo=1000)
        context = await browser.new_context()
        page = await context.new_page()
        
        # 2. slidebar navigation: Click links to navigate between pages and verify titles
        await page.goto(CHAT_UI_URL)
        await expect(page).to_have_title(re.compile("SSE Hub")) 

        await page.get_by_role("link", name="Manual String SSE").click()
        await expect(page.get_by_role("heading", level=1)).to_contain_text("Manual SSE")
        
        await page.get_by_role("link", name="Event Object SSE").click()
        await expect(page.get_by_role("heading", level=1)).to_contain_text("Starlette SSE")

        await page.get_by_role("link", name="Home Hub").click()
        await expect(page).to_have_title(re.compile("SSE Hub"))
                            
        # 3. Navigate to manual SSE page by button in the home page and verify the title
        await page.get_by_role("button", name="Open Manual SSE Component").click()
        await expect(page.get_by_role("heading", level=1)).to_contain_text("Manual SSE")

        # 4. Navigate to Home page by link  
        await page.get_by_role("link", name="Home Hub").click()
        await expect(page).to_have_title(re.compile("SSE Hub"))
    
        # 5. Navigate to starlette SSE page by button in the home page and verify the title
        await page.get_by_role("button", name="Open Event Object Component").click()
        await expect(page.get_by_role("heading", level=1)).to_contain_text("Starlette SSE")

        # Clean up
        await browser.close()


@pytest.mark.asyncio
async def test_starlette_sse():
    async with async_playwright() as p:
        # 1. Launch a browser (headless=False lets you watch the magic happen)
        browser = await p.chromium.launch(headless=False, slow_mo=1000)
        context = await browser.new_context()
        page = await context.new_page()

        
        # 2. go to the starlette SSE page and verify the title
        await page.goto(CHAT_UI_URL)
        await page.get_by_role("link", name="Event Object SSE").click()
        await expect(page.get_by_role("heading", level=1)).to_contain_text("Starlette SSE")

        # 3. Type a message into the chat widget and press enter to process layout rules
        await page.get_by_test_id("stChatInputTextArea").click()
        await page.get_by_test_id("stChatInputTextArea").fill("hi")
        await page.get_by_test_id("stChatInputTextArea").press("Enter")

        # 4. Wait and check if the expected text response streams/renders in the chat container
        # Playwright will automatically retry for up to 5 seconds until the text appears
        response_container = page.locator(".stMarkdown, [data-testid='stMarkdownContainer']").last
        await expect(response_container).to_contain_text("How", timeout=10000)

        # Clean up
        await browser.close()