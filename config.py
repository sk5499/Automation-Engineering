"""
Global configuration for the automation framework.
All environment-level settings are centralized here.
"""

import os


class Config:
    # ── Browser ────────────────────────────────────────────────────────────────
    BROWSER: str = os.getenv("BROWSER", "chromium")          # chromium | firefox | webkit
    HEADLESS: bool = os.getenv("HEADLESS", "true").lower() == "true"
    SLOW_MO: int = int(os.getenv("SLOW_MO", "0"))            # ms between actions

    # ── Timeouts (ms) ──────────────────────────────────────────────────────────
    DEFAULT_TIMEOUT: int = int(os.getenv("DEFAULT_TIMEOUT", "30000"))
    NAVIGATION_TIMEOUT: int = int(os.getenv("NAV_TIMEOUT", "60000"))

    # ── URLs ───────────────────────────────────────────────────────────────────
    BASE_URL: str = os.getenv("BASE_URL", "https://www.amazon.com")

    # ── Paths ──────────────────────────────────────────────────────────────────
    SCREENSHOT_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")
    LOG_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    REPORT_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")

    # ── Retry ──────────────────────────────────────────────────────────────────
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "2"))


config = Config()
