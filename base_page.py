"""
BasePage
────────
All page objects inherit from this class.  It wraps common Playwright
actions with explicit waits, logging, and a consistent error surface.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeout

from utils.config import config
from utils.logger import get_logger


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(self.__class__.__name__)
        self.page.set_default_timeout(config.DEFAULT_TIMEOUT)
        self.page.set_default_navigation_timeout(config.NAVIGATION_TIMEOUT)

    # ── Navigation ─────────────────────────────────────────────────────────────

    def navigate(self, url: str) -> None:
        self.log.info("Navigating to: %s", url)
        self.page.goto(url, wait_until="domcontentloaded")

    def get_title(self) -> str:
        return self.page.title()

    # ── Element interactions ───────────────────────────────────────────────────

    def click(self, locator: Locator, description: str = "") -> None:
        label = description or str(locator)
        self.log.debug("Clicking: %s", label)
        locator.wait_for(state="visible")
        locator.click()

    def fill(self, locator: Locator, text: str, description: str = "") -> None:
        label = description or str(locator)
        self.log.debug("Filling '%s' into: %s", text, label)
        locator.wait_for(state="visible")
        locator.clear()
        locator.fill(text)

    def get_text(self, locator: Locator, description: str = "") -> str:
        label = description or str(locator)
        locator.wait_for(state="visible")
        text = (locator.text_content() or "").strip()
        self.log.debug("Text of '%s': %s", label, text)
        return text

    def is_visible(self, locator: Locator) -> bool:
        try:
            locator.wait_for(state="visible", timeout=5000)
            return True
        except PlaywrightTimeout:
            return False

    def wait_for_url_contains(self, fragment: str, timeout: int = 15000) -> None:
        self.log.debug("Waiting for URL to contain: %s", fragment)
        self.page.wait_for_url(f"**{fragment}**", timeout=timeout)

    # ── Screenshots ────────────────────────────────────────────────────────────

    def take_screenshot(self, name: Optional[str] = None) -> str:
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{name or 'screenshot'}_{ts}.png"
        path = os.path.join(config.SCREENSHOT_DIR, filename)
        self.page.screenshot(path=path, full_page=True)
        self.log.info("Screenshot saved: %s", path)
        return path

    # ── Dismiss overlays ───────────────────────────────────────────────────────

    def dismiss_popup_if_present(self, locator: Locator, timeout: int = 3000) -> None:
        """
        Silently dismiss an optional overlay (cookie banner, location prompt,
        sign-in nag, etc.) if it appears within *timeout* ms.
        """
        try:
            locator.wait_for(state="visible", timeout=timeout)
            locator.click()
            self.log.debug("Dismissed popup: %s", locator)
        except PlaywrightTimeout:
            pass
