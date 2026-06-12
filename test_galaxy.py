"""
Test Case 2 — Galaxy Search & Add to Cart
──────────────────────────────────────────
1. Navigate to Amazon.com
2. Search for "Galaxy"
3. Open the first valid organic product
4. Add the product to cart
5. Retrieve and print the product price
"""

from __future__ import annotations

import pytest
from playwright.sync_api import Page

from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from pages.product_page import ProductPage
from utils.logger import get_logger

log = get_logger("test_galaxy")


@pytest.mark.amazon
@pytest.mark.galaxy
class TestGalaxySearch:
    """End-to-end test: search for Galaxy, add to cart, verify price."""

    def test_search_galaxy_add_to_cart_and_get_price(
        self,
        page: Page,
        home_page: HomePage,
        search_results_page: SearchResultsPage,
        product_page: ProductPage,
    ) -> None:
        """
        GIVEN Amazon.com is accessible
        WHEN  the user searches for 'Galaxy'
        AND   opens the first organic result
        AND   adds it to the cart
        THEN  the cart count is at least 1
        AND   the product price is retrievable and non-empty
        """
        search_query = "Galaxy"
        log.info("=" * 60)
        log.info("TEST START: %s", search_query)
        log.info("=" * 60)

        # Step 1 — Navigate to Amazon
        home_page.open()
        log.info("Step 1 ✓ — Amazon home page opened")

        # Step 2 — Search for Galaxy
        home_page.search_for(search_query)
        log.info("Step 2 ✓ — Searched for '%s'", search_query)

        # Step 3 — Open first valid product
        search_results_page.open_first_valid_product()
        log.info("Step 3 ✓ — Product page opened: %s", page.title())

        # Step 4 — Add to cart
        product_page.add_to_cart()
        cart_count = product_page.get_cart_count()
        log.info("Step 4 ✓ — Product added to cart. Cart count: %d", cart_count)
        assert cart_count >= 1, (
            f"Expected cart count ≥ 1 after adding product, got {cart_count}"
        )

        # Step 5 — Retrieve and print price
        price = product_page.get_price()
        log.info("Step 5 ✓ — Product price: %s", price)
        print(f"\n[Galaxy Test] Product price: {price}")

        assert price is not None, "Product price should not be None"
        assert len(price.strip()) > 0, "Product price string should not be empty"

        log.info("TEST PASSED ✓ — Galaxy search & add-to-cart | price: %s", price)
