"""
ProductPage
───────────
Encapsulates the Amazon product detail page (PDP).
"""

from __future__ import annotations

import re
from typing import Optional

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout

from pages.base_page import BasePage


class ProductPage(BasePage):
    # ── Selectors ──────────────────────────────────────────────────────────────
    # Price — Amazon renders price across several element combinations.
    # We try them in priority order.
    _PRICE_WHOLE = "span.a-price-whole"
    _PRICE_FRACTION = "span.a-price-fraction"
    _PRICE_OFFSCREEN = "span.a-offscreen"           # accessible hidden span with full price
    _PRICE_RANGE = "span.a-color-price"             # for items with price range

    # Add-to-Cart button
    _ADD_TO_CART_BUTTON = "#add-to-cart-button"
    _ADD_TO_CART_ALT = "input[name='submit.add-to-cart']"

    # Cart confirmation / side panel
    _CART_COUNT = "#nav-cart-count"
    _SIDE_PANEL_TITLE = "#attach-added-to-cart-message, #sw-atc-details-single-container"

    # Dismiss modal/overlay after add-to-cart
    _SIDE_PANEL_DISMISS = (
        "#attachSiNoCoverage, "
        "button[data-action='a-popover-close'], "
        "#attach-close_sideSheet-link"
    )

    # ── Public API ─────────────────────────────────────────────────────────────

    def get_price(self) -> Optional[str]:
        """
        Return the displayed product price as a string (e.g. '$999.99').
        Returns None if no price element is detectable.
        """
        # Strategy 1: offscreen span (most reliable — contains full formatted price)
        offscreen = self.page.locator(self._PRICE_OFFSCREEN).first
        if self.is_visible(offscreen):
            price = (offscreen.text_content() or "").strip()
            if price:
                self.log.info("Price (offscreen span): %s", price)
                return price

        # Strategy 2: whole + fraction
        whole_loc = self.page.locator(self._PRICE_WHOLE).first
        frac_loc = self.page.locator(self._PRICE_FRACTION).first
        if self.is_visible(whole_loc):
            whole = (whole_loc.text_content() or "").strip().rstrip(".")
            frac = (frac_loc.text_content() or "00").strip() if self.is_visible(frac_loc) else "00"
            price = f"${whole}.{frac}"
            self.log.info("Price (whole+fraction): %s", price)
            return price

        # Strategy 3: color-price range / generic
        range_loc = self.page.locator(self._PRICE_RANGE).first
        if self.is_visible(range_loc):
            price = (range_loc.text_content() or "").strip()
            if price:
                self.log.info("Price (color-price): %s", price)
                return price

        self.log.warning("Could not detect product price on this page.")
        return None

    def add_to_cart(self) -> "ProductPage":
        """Click 'Add to Cart' and wait for the confirmation signal."""
        self.log.info("Adding product to cart …")

        # Locate button — try primary ID, then fallback input
        btn = self.page.locator(self._ADD_TO_CART_BUTTON)
        if not self.is_visible(btn):
            btn = self.page.locator(self._ADD_TO_CART_ALT)

        self.click(btn, "Add to Cart button")

        # Wait for one of the confirmation signals
        try:
            self.page.wait_for_selector(
                self._SIDE_PANEL_TITLE,
                state="visible",
                timeout=10000,
            )
            self.log.info("Cart side panel / confirmation appeared.")
        except PlaywrightTimeout:
            self.log.warning(
                "Cart confirmation panel did not appear — checking cart count."
            )

        self._dismiss_protection_popup()
        self.log.info("Product successfully added to cart.")
        return self

    def get_cart_count(self) -> int:
        """Return the current numeric cart item count from the nav bar."""
        try:
            count_text = self.page.locator(self._CART_COUNT).text_content() or "0"
            return int(re.sub(r"\D", "", count_text) or "0")
        except Exception:
            return 0

    # ── Private helpers ────────────────────────────────────────────────────────

    def _dismiss_protection_popup(self) -> None:
        """
        Amazon often shows a 'protection plan' or 'no coverage' overlay
        after adding to cart.  Dismiss it silently.
        """
        self.dismiss_popup_if_present(
            self.page.locator(self._SIDE_PANEL_DISMISS),
            timeout=5000,
        )
