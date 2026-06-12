"""
conftest.py
───────────
Pytest fixtures shared across the entire test suite.

Fixture hierarchy
─────────────────
browser_context_args  ← tweaks Playwright browser-context options
page                  ← yields a fresh Page per test
home_page             ← yields a HomePage bound to the page
search_results_page   ← yields a SearchResultsPage bound to the page
product_page          ← yields a ProductPage bound to the page
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Generator

import pytest
from playwright.sync_api import Page, Browser, BrowserContext, Playwright, sync_playwright

from pages.home_page import HomePage
from pages.search_results_page import SearchResultsPage
from pages.product_page import ProductPage
from utils.config import config
from utils.logger import get_logger

log = get_logger("conftest")


# ── Playwright launch / context ────────────────────────────────────────────────

@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Generator[Browser, None, None]:
    browser_type = getattr(playwright_instance, config.BROWSER)
    log.info(
        "Launching browser: %s  headless=%s  slow_mo=%s",
        config.BROWSER,
        config.HEADLESS,
        config.SLOW_MO,
    )
    b = browser_type.launch(headless=config.HEADLESS, slow_mo=config.SLOW_MO)
    yield b
    b.close()


@pytest.fixture(scope="function")
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    """
    Each test gets an isolated browser context (separate cookies / storage).
    This is the key to conflict-free parallel execution.
    """
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        locale="en-US",
        timezone_id="America/New_York",
        accept_downloads=False,
    )
    yield ctx
    ctx.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    p = context.new_page()
    yield p
    p.close()


# ── Page-object fixtures ───────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def home_page(page: Page) -> HomePage:
    return HomePage(page)


@pytest.fixture(scope="function")
def search_results_page(page: Page) -> SearchResultsPage:
    return SearchResultsPage(page)


@pytest.fixture(scope="function")
def product_page(page: Page) -> ProductPage:
    return ProductPage(page)


# ── Screenshot on failure ──────────────────────────────────────────────────────

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        page: Page | None = item.funcargs.get("page")
        if page:
            os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            safe_name = item.nodeid.replace("/", "_").replace("::", "__").replace(" ", "_")
            path = os.path.join(config.SCREENSHOT_DIR, f"FAIL_{safe_name}_{ts}.png")
            try:
                page.screenshot(path=path, full_page=True)
                log.error("Screenshot on failure saved: %s", path)
                # Attach to pytest-html report
                if hasattr(report, "extras"):
                    try:
                        from pytest_html import extras as html_extras
                        report.extras.append(html_extras.image(path))
                    except Exception:
                        pass
            except Exception as exc:
                log.warning("Could not capture failure screenshot: %s", exc)
