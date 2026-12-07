"""Verify public Pages bytes before exercising read-only browser interactions."""
import time
from playwright.sync_api import sync_playwright
from live_catalog import PAGES_URL, verify_files, verify_origin_robots
from browser_catalog import test_layout

for attempt in range(12):
    try:
        verify_files(PAGES_URL)
        verify_origin_robots(PAGES_URL)
        break
    except (OSError, ValueError) as error:
        if attempt == 11:
            raise
        print(f"Pages not yet at the checked-out release ({attempt + 1}/12): {error}", flush=True)
        time.sleep(10)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (360, 390, 1280):
        for theme in ("light", "dark"):
            test_layout(browser, PAGES_URL, width, theme)
    browser.close()
# Catch a deployment that changed during browser tests.
verify_files(PAGES_URL)
