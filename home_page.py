"""
HomePage
────────
Encapsulates interactions with Amazon's main landing page.
"""

from __future__ import annotations

from playwright.sync_api import Page

from pages.base_page import BasePage
from utils.config import config


class HomePage(BasePage):
    # ── Selectors ──────────────────────────────────────────────────────────────
    _SEARCH_BOX = "#twotabsearchtextbox"
    _SEARCH_BUTTON = "#nav-search-submit-button"
    _DISMISS_SIGNIN = "[data-action='a-popover-close']"
    _LOCATION_DISMISS = "#glow-ingress-close"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # ── Actions ────────────────────────────────────────────────────────────────

    def open(self) -> "HomePage":
        self.navigate(config.BASE_URL)
        self._handle_overlays()
        self.log.info("Amazon home page loaded. Title: %s", self.get_title())
        return self

    def _handle_overlays(self) -> None:
        """Silently dismiss common Amazon popups that appear on cold loads."""
        self.dismiss_popup_if_present(
            self.page.locator(_cls(self._DISMISS_SIGNIN))
        )
        self.dismiss_popup_if_present(
            self.page.locator(_cls(self._LOCATION_DISMISS))
        )

    def search_for(self, query: str) -> "HomePage":
        self.log.info("Searching for: '%s'", query)
        search_box = self.page.locator(self._SEARCH_BOX)
        self.fill(search_box, query, "search box")
        self.click(self.page.locator(self._SEARCH_BUTTON), "search button")
        self.page.wait_for_load_state("domcontentloaded")
        return self


def _cls(selector: str):
    """Pass-through — kept for readability."""
    return selector
