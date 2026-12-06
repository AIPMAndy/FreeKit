"""Browser regression for the generated candidate. Uses only a local test server."""

import functools
import json
import os
import subprocess
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
TOTAL = len(ROWS)
ONLINE = sum(bool(row.get("online_url")) for row in ROWS)
FIRST = next(row for row in ROWS if row["name"] == "FreeLocalAI")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def test_layout(browser, url, width):
    ctx = browser.new_context(viewport={"width": width, "height": 820}, reduced_motion="reduce")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    expect(page.locator(".project:visible")).to_have_count(TOTAL)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Control+k")
    expect(page.locator("#q")).to_be_focused()
    page.locator("#q").fill(FIRST["name"])
    # The exact name always ranks first, even if another project's copy mentions it.
    expect(page.locator(".project:visible").first).to_have_attribute("data-name", FIRST["name"])
    card = page.locator(f'.project[data-name="{FIRST["name"]}"]')
    expect(card.locator("a.primary")).to_have_attribute("href", FIRST["online_url"])
    expect(card.locator(".project-foot a").last).to_have_attribute("href", FIRST["url"])
    page.keyboard.press("Escape")
    expect(page.locator(".project:visible")).to_have_count(TOTAL)
    page.locator("#kind").select_option("online")
    expect(page.locator(".project:visible")).to_have_count(ONLINE)
    for project_name, kind in (("FreePublish", "tool"), ("AI-Awareness-Club", "site"),
                               ("ai-era-survival-guide", "guide")):
        page.locator("#kind").select_option(kind)
        expect(page.locator(f'.project[data-name="{project_name}"]')).to_be_visible()
    page.locator("#kind").select_option("all")
    star = card.locator(".star")
    star.click()
    expect(star).to_have_attribute("aria-pressed", "true")
    expect(star).to_be_focused()
    page.locator("#favorites").click()
    expect(page.locator(".project:visible")).to_have_count(1)
    page.locator("#language").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator(".project:visible")).to_have_count(1)
    page.reload()
    expect(star).to_have_attribute("aria-pressed", "true")
    for href in ("https://metaver.vip/", "https://www.a6no1.cn/"):
        expect(page.locator(f'.brand-entries a[href="{href}"]')).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    ctx.close()
    print(f"PASS {width}px directory, primary URLs, filters, favorites, keyboard, locales and no overflow")


def test_storage(browser, url, mode):
    ctx = browser.new_context()
    if mode == "blocked":
        ctx.add_init_script("Object.defineProperty(Storage.prototype,'setItem',{value(){throw new Error('blocked')}})")
    else:
        ctx.add_init_script("if(!localStorage.getItem('freekit.favorites')) localStorage.setItem('freekit.favorites', 'broken-json')")
    page = ctx.new_page()
    page.goto(url)
    favorite = page.locator('.project[data-name="FreeCover"] .star')
    favorite.click()
    expect(favorite).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#storage-status")).to_be_visible()
    if mode == "corrupt":
        assert page.evaluate("localStorage.getItem('freekit.favorites')") == "broken-json"
    page.locator("#language").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("#storage-status")).to_contain_text("session-only")
    expect(favorite).to_have_attribute("aria-pressed", "true")
    ctx.close()
    print(f"PASS {mode} storage warning, session favorites and language navigation")


def main():
    generated = [ROOT / "index.html", ROOT / "en/index.html"]
    before = [file.read_bytes() for file in generated]
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/build.py")], check=True)
    assert before == [file.read_bytes() for file in generated], "Generated pages differ from source"
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/"
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
                for width in (320, 390, 1280):
                    test_layout(browser, url, width)
                for mode in ("blocked", "corrupt"):
                    test_storage(browser, url, mode)
                browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
