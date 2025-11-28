"""
Web scraper tool using Playwright
Renders JavaScript-heavy pages and returns HTML content
"""

from langchain_core.tools import tool
from playwright.sync_api import sync_playwright


@tool
def get_rendered_html(url: str) -> str:
    """
    Fetch and render a web page using a headless browser.
    This is essential for JavaScript-rendered quiz pages.
    
    Args:
        url: The URL to fetch and render
        
    Returns:
        The fully rendered HTML content as a string
    """
    try:
        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Navigate to URL
            page.goto(url, wait_until="networkidle", timeout=30000)

            # Wait a bit more for any delayed JavaScript
            page.wait_for_timeout(2000)

            # Get the rendered HTML
            html_content = page.content()

            # Close browser
            browser.close()

            return html_content

    except Exception as e:
        return f"Error fetching {url}: {str(e)}"