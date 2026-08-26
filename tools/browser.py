from __future__ import annotations

import asyncio
from urllib.parse import urlparse

from agents.decorators import tool
from playwright.async_api import BrowserContext, Page, Playwright, async_playwright

from activity_log import log_action
from config import get_settings


class BrowserManager:
    def __init__(self) -> None:
        self.playwright: Playwright | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None
        self.lock = asyncio.Lock()

    async def ensure_page(self) -> Page:
        async with self.lock:
            if self.page and not self.page.is_closed():
                return self.page

            settings = get_settings()
            settings.browser_profile.mkdir(parents=True, exist_ok=True)
            self.playwright = await async_playwright().start()
            self.context = await self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(settings.browser_profile),
                headless=settings.browser_headless,
                viewport={"width": 1440, "height": 1000},
            )
            self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
            return self.page

    async def close(self) -> None:
        async with self.lock:
            if self.context:
                await self.context.close()
            if self.playwright:
                await self.playwright.stop()
            self.page = None
            self.context = None
            self.playwright = None


_MANAGER = BrowserManager()


def _safe_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http:// and https:// URLs are allowed.")
    return url


async def _page_summary(page: Page, max_chars: int = 8000) -> str:
    title = await page.title()
    text = await page.locator("body").inner_text(timeout=10000)
    if len(text) > max_chars:
        text = text[:max_chars] + "\n[TRUNCATED]"
    return f"TITLE: {title}\nURL: {page.url}\n\n{text}"


@tool
async def browser_open(url: str) -> str:
    """Open a public http/https URL in the agent's dedicated browser profile and read the page."""
    page = await _MANAGER.ensure_page()
    url = _safe_url(url)
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    log_action("browser_open", url=page.url)
    return await _page_summary(page)


@tool
async def browser_read(max_chars: int = 8000) -> str:
    """Read visible text from the currently open browser page."""
    page = await _MANAGER.ensure_page()
    log_action("browser_read", url=page.url)
    return await _page_summary(page, max_chars=max_chars)


@tool
async def browser_links(max_links: int = 40) -> str:
    """Return visible links from the current page as label + href pairs."""
    page = await _MANAGER.ensure_page()
    anchors = page.locator("a")
    count = min(await anchors.count(), max_links)
    lines = []
    for i in range(count):
        anchor = anchors.nth(i)
        text = (await anchor.inner_text()).strip().replace("\n", " ")
        href = await anchor.get_attribute("href")
        if href:
            lines.append(f"{text[:120] or '[no label]'}\t{href}")
    log_action("browser_links", url=page.url, count=len(lines))
    return "\n".join(lines) if lines else "No links found."


@tool(needs_approval=True)
async def browser_click(text: str) -> str:
    """Click a visible element by its text. Requires approval because clicks can trigger actions."""
    page = await _MANAGER.ensure_page()
    locator = page.get_by_text(text, exact=False).first
    await locator.click(timeout=10000)
    await page.wait_for_timeout(500)
    log_action("browser_click", text=text, url=page.url)
    return await _page_summary(page)


@tool(needs_approval=True)
async def browser_type(selector: str, text: str) -> str:
    """Fill an input selected by a CSS selector. Requires approval before entering data."""
    page = await _MANAGER.ensure_page()
    await page.locator(selector).fill(text, timeout=10000)
    log_action("browser_type", selector=selector, chars=len(text), url=page.url)
    return f"Filled selector {selector!r} on {page.url}. Nothing was submitted."


@tool
async def browser_close() -> str:
    """Close the agent browser session."""
    await _MANAGER.close()
    log_action("browser_close")
    return "Browser closed."
