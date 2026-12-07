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

from live_catalog import verify_files

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
TOTAL = len(ROWS)
ONLINE = sum(bool(row.get("online_url")) for row in ROWS)
FIRST = next(row for row in ROWS if row["name"] == "FreeLocalAI")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def test_layout(browser, url, width, theme="light"):
    ctx = browser.new_context(viewport={"width": width, "height": 820}, color_scheme=theme, reduced_motion="reduce")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    expect(page.locator(".project:visible")).to_have_count(TOTAL)
    assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == theme
    assert page.locator(".project").first.evaluate("(e)=>getComputedStyle(e).backgroundColor") == ("rgb(34, 35, 43)" if theme == "dark" else "rgb(255, 255, 255)")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_be_focused()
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
    print(f"PASS {width}px {theme} directory, primary URLs, filters, favorites, keyboard, locales and no overflow")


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


def test_legacy_favorites(browser, url):
    fixture = ROOT / "tests/fixtures/legacy-favorites-v02.json"
    snapshot = json.loads(fixture.read_text(encoding="utf-8"))
    keys = set(snapshot["keys"])
    assert len(snapshot["keys"]) == len(keys) == 138
    ctx = browser.new_context()
    page = ctx.new_page()
    page.goto(url)
    # Seed the exact JSON array stored by public v0.2, then boot the new page.
    page.evaluate(
        """(snapshot) => {
            localStorage.setItem(snapshot.storage_key, JSON.stringify(snapshot.keys));
        }""",
        snapshot,
    )
    page.reload()
    saved = page.locator('.project:has(.star[aria-pressed="true"])')
    expect(saved).to_have_count(138)
    assert set(saved.evaluate_all("(cards) => cards.map(card => card.dataset.name)")) == keys
    page.locator("#favorites").click()
    expect(page.locator(".project:visible")).to_have_count(138)
    page.locator("#language").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator(".project:visible")).to_have_count(138)
    assert set(saved.evaluate_all("(cards) => cards.map(card => card.dataset.name)")) == keys
    original = page.evaluate("(key) => JSON.parse(localStorage.getItem(key))", snapshot["storage_key"])
    assert original == snapshot["keys"]

    page.locator('.project[data-name="FreeCover"] .star').click()
    expect(page.locator(".project:visible")).to_have_count(137)
    page.reload()
    expect(saved).to_have_count(137)
    assert set(saved.evaluate_all("(cards) => cards.map(card => card.dataset.name)")) == keys - {"FreeCover"}
    ctx.close()
    print("PASS v0.2 favorites: 138/138 restored across locales, changes retained after refresh")


def test_clipboard(browser, url):
    ctx = browser.new_context(permissions=["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for suffix, expected in (
        ("", ("复制微信号", "已复制微信号 AIPMAndy。", "请手动复制微信号 AIPMAndy。")),
        ("en/", ("Copy WeChat ID", "Copied WeChat ID AIPMAndy.", "Copy the WeChat ID AIPMAndy manually.")),
    ):
        page.goto(url + suffix)
        section = page.locator(".brand-entries [data-wechat]")
        button = section.get_by_role("button", name=expected[0], exact=True)
        status = section.get_by_role("status")
        expect(button).to_have_attribute("aria-describedby", "hero-copy-status")
        expect(status).to_have_attribute("id", "hero-copy-status")
        button.press("Enter")
        expect(status).to_have_text(expected[1])
        expect(button).to_be_focused()
        assert page.evaluate("() => navigator.clipboard.readText()") == "AIPMAndy"

        # A block with no return value installs the rejection for the next click.
        page.evaluate(
            """() => {
                navigator.clipboard.writeText = async () => { throw new Error('denied'); };
                document.execCommand = () => false;
            }"""
        )
        button.press("Enter")
        expect(status).to_have_text(expected[2])
        expect(button).to_be_focused()
        assert page.evaluate("() => getSelection().toString()") == "AIPMAndy"

        footer_button = page.locator("footer [data-wechat] button")
        expect(footer_button).to_have_attribute("aria-describedby", "footer-copy-status")
        footer_button.press("Enter")
        expect(page.locator("#footer-copy-status")).to_have_text(expected[2])
        expect(footer_button).to_be_focused()

    assert not errors, errors
    ctx.close()
    print("PASS WeChat: native clipboard success, denied fallback, live feedback and keyboard focus in both languages")


def main():
    generated = [ROOT / path for path in ("index.html", "en/index.html", "sitemap.xml", "llms.txt", "favicon.png")]
    before = [file.read_bytes() for file in generated]
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/build.py")], check=True)
    assert before == [file.read_bytes() for file in generated], "Generated output differs from the checkout"
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/"
            verify_files(url)
            print(f"PASS isolated directory: {TOTAL} projects, {ONLINE} verified online entries")
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
                for width in (320, 360, 390, 1280):
                    test_layout(browser, url, width)
                    test_layout(browser, url, width, "dark")
                for mode in ("blocked", "corrupt"):
                    test_storage(browser, url, mode)
                test_legacy_favorites(browser, url)
                test_clipboard(browser, url)
                browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
