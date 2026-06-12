# Amazon Automation Testing Framework

A production-quality end-to-end automation framework built with **Python · Playwright · Pytest**.

## Architecture

```
automation-framework/
├── conftest.py                 # Fixtures: browser, context, page, page-objects, screenshot hook
├── pytest.ini                  # Pytest configuration, markers, logging, HTML report path
├── requirements.txt            # Pinned dependencies
│
├── pages/                      # Page Object Model layer
│   ├── base_page.py            # BasePage — shared actions, waits, logging, screenshots
│   ├── home_page.py            # Amazon home page: open(), search_for()
│   ├── search_results_page.py  # SERP: open_first_valid_product()
│   └── product_page.py        # PDP: get_price(), add_to_cart(), get_cart_count()
│
├── tests/
│   ├── test_iphone.py          # Test Case 1 — iPhone search → add to cart → price
│   └── test_galaxy.py          # Test Case 2 — Galaxy search → add to cart → price
│
├── utils/
│   ├── config.py               # All environment/config values (env-var overridable)
│   └── logger.py               # Named rotating-file + console logger factory
│
├── reports/                    # pytest-html output (auto-generated)
├── screenshots/                # Failure screenshots (auto-captured)
└── logs/                       # Rotating log files
```

## Prerequisites

| Tool | Minimum version |
|------|----------------|
| Python | 3.9+ |
| pip | latest |

## Installation

```bash
# 1. Clone or unzip the project
cd automation-framework

# 2. Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install Playwright browser binaries
playwright install chromium
# Optional (also install firefox and webkit):
# playwright install
```

## Running Tests

### Run all tests (sequential)

```bash
pytest
```

### Run all tests with verbose output

```bash
pytest -v
```

### Run a specific test file

```bash
pytest tests/test_iphone.py -v
pytest tests/test_galaxy.py -v
```

### Run a specific test by name

```bash
pytest -k "test_search_iphone" -v
pytest -k "test_search_galaxy" -v
```

### Run by marker

```bash
pytest -m amazon -v          # all Amazon tests
pytest -m iphone -v          # iPhone tests only
pytest -m galaxy -v          # Galaxy tests only
```

## Parallel Execution (pytest-xdist)

Both tests are fully independent — each gets its own isolated browser context — so they run simultaneously without interference.

### Run both tests in parallel (2 workers)

```bash
pytest -n 2
```

### Run with auto-detected worker count

```bash
pytest -n auto
```

### Parallel + verbose + HTML report

```bash
pytest -n 2 -v --html=reports/report.html --self-contained-html
```

> **Note:** When using `-n auto`, pytest-xdist spawns one worker per CPU core.  
> For this two-test suite, `-n 2` is the optimal setting.

## Configuration via Environment Variables

All settings in `utils/config.py` can be overridden without touching code:

| Variable | Default | Description |
|----------|---------|-------------|
| `BROWSER` | `chromium` | Browser to use (`chromium`, `firefox`, `webkit`) |
| `HEADLESS` | `true` | Run headless (`true`/`false`) |
| `SLOW_MO` | `0` | Milliseconds between actions (useful for debugging) |
| `DEFAULT_TIMEOUT` | `30000` | Default element timeout in ms |
| `NAV_TIMEOUT` | `60000` | Navigation timeout in ms |
| `BASE_URL` | `https://www.amazon.com` | Base URL |
| `MAX_RETRIES` | `2` | Max retry attempts |

### Example — run headed with slow motion for debugging

```bash
HEADLESS=false SLOW_MO=500 pytest tests/test_iphone.py -v
```

### Example — use Firefox

```bash
BROWSER=firefox pytest -n 2 -v
```

## Reports & Artifacts

| Artifact | Location | Trigger |
|----------|----------|---------|
| HTML report | `reports/report.html` | Every run |
| Console log | stdout | Every run |
| File log | `logs/test_run.log` + `logs/pytest.log` | Every run |
| Failure screenshot | `screenshots/FAIL_*.png` | On test failure only |

Open the HTML report after a run:

```bash
open reports/report.html           # macOS
xdg-open reports/report.html      # Linux
start reports/report.html         # Windows
```

## CI / GitHub Actions

Add `.github/workflows/tests.yml`:

```yaml
name: E2E Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          playwright install chromium --with-deps

      - name: Run tests in parallel
        run: pytest -n 2 -v

      - name: Upload HTML report
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: html-report
          path: reports/report.html

      - name: Upload failure screenshots
        uses: actions/upload-artifact@v4
        if: failure()
        with:
          name: failure-screenshots
          path: screenshots/
```

## Design Decisions

- **Page Object Model** — every page encapsulates its own selectors and actions; tests read like plain English.  
- **Isolated contexts** — each test gets its own `BrowserContext` (cookies, storage), enabling true parallel execution without state bleed.  
- **Resilient selectors** — CSS attribute selectors (`[data-component-type]`, `[data-asin]`, ID-based) are preferred over XPath; multiple fallbacks are layered.  
- **Explicit waits** — `wait_for(state="visible")` and `wait_for_load_state()` everywhere; no `time.sleep()`.  
- **Price strategy** — three-tier fallback: offscreen accessible span → whole+fraction spans → color-price range, covering all known Amazon PDP layouts.  
- **Overlay handling** — sign-in nags, location prompts, and protection-plan popups are silently dismissed via `dismiss_popup_if_present()`.  
- **Rotating logs** — 5 MB cap × 3 backup files; console shows INFO+, file captures DEBUG+.
