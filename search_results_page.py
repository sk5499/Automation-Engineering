"""
SearchResultsPage
─────────────────
Encapsulates the Amazon search-results (SERP) page.
"""

from __future__ import annotations

from playwright.sync_api import Page

from pages.base_page import BasePage


class SearchResultsPage(BasePage):
    # ── Selectors ──────────────────────────────────────────────────────────────
    # Product cards in organic results — exclude sponsored rows that have
    # no real product detail page.
    _RESULT_ITEMS = (
        "div[data-component-type='s-search-result']:not([data-asin='']) "
        "a.a-link-normal.s-no-outline"
    )
    # Fallback: broader product title links
    _RESULT_ITEMS_FALLBACK = "h2 a.a-link-normal"

    # ── Actions ────────────────────────────────────────────────────────────────

    def open_first_valid_product(self) -> None:
        """
        Click the first organic (non-sponsored) product result.
        Falls back to the broader selector if no exact match is found.
        """
        self.log.info("Looking for the first valid product on the SERP …")
        self.page.wait_for_load_state("domcontentloaded")

        primary = self.page.locator(self._RESULT_ITEMS)
        fallback = self.page.locator(self._RESULT_ITEMS_FALLBACK)

        if primary.count() > 0:
            self.log.debug("Using primary SERP selector — %d results found", primary.count())
            target = primary.first
        else:
            self.log.debug("Primary selector empty; falling back to: %s", self._RESULT_ITEMS_FALLBACK)
            target = fallback.first

        target.wait_for(state="visible")
        product_url = target.get_attribute("href") or ""
        self.log.info("Opening product: %s", product_url[:80])

        with self.page.context.expect_page() as _:
            # Some results open in the same tab; handle both.
            pass

        target.click()
        self.page.wait_for_load_state("domcontentloaded")
        self.log.info("Product page loaded — title: %s", self.get_title())
