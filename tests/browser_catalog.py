"""Browser regression for the generated candidate. Uses only a local test server."""

import functools
import json
import os
import re
import subprocess
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from live_catalog import ASSETS, verify_files
from photo_flow import check_png_fallback, exercise

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
TOTAL = len(ROWS)
ONLINE = sum(bool(row.get("online_url")) for row in ROWS)
FIRST = next(row for row in ROWS if row["name"] == "FreeLocalAI")


class QuietHandler(SimpleHTTPRequestHandler):
    # Python 3.9's MIME database lacks Markdown on some systems. Match the Pages response.
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".md": "text/markdown"}

    def log_message(self, *_args):
        pass


def test_layout(browser, url, width):
    ctx = browser.new_context(locale="zh-CN", viewport={"width": width, "height": 820}, reduced_motion="reduce")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    expect(page.locator(".project:visible")).to_have_count(TOTAL)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_be_focused()
    page.keyboard.press("Control+k")
    expect(page.locator("#q")).to_be_focused()
    # Pasted names may contain invisible line-breaking characters.
    for mark in ("\u00ad", "\u200b", "\u2060", "\ufeff"):
        page.locator("#q").fill("Free" + mark + "Photo")
        expect(page.locator(".project:visible").first).to_have_attribute("data-name", "FreePhoto")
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
    for href in ("https://x.com/AIPMAndy", "https://metaver.vip/", "https://www.a6no1.cn/"):
        expect(page.locator(f'.brand-entries a[href="{href}"]')).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    ctx.close()
    print(f"PASS {width}px directory, primary URLs, filters, favorites, keyboard, locales and no overflow")


def test_toolbox(browser, url):
    online_tools = {row["name"] for row in ROWS if row.get("entry_type") == "tool"}
    ctx = browser.new_context(locale="zh-CN", viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(url)
    # The WeChat response must never intercept the next tap on the primary action.
    page.locator(".brand-entries button").click()
    expect(page.locator("#hero-copy-status")).not_to_be_empty()
    page.locator("#start").click()
    expect(page.locator("#kind")).to_have_value("webtool")
    expect(page.locator("#catalog-title")).to_be_focused()
    visible = page.locator(".project:visible")
    assert set(visible.evaluate_all("cards => cards.map(c => c.dataset.name)")) == online_tools
    page.locator('[data-category="design"].chip').click()
    assert set(visible.evaluate_all("cards => cards.map(c => c.dataset.name)")) == {
        row["name"] for row in ROWS if row["name"] in online_tools and row["category"] == "design"
    }
    page.locator("#menu").click()
    expect(page.locator("#main-nav")).to_be_visible()
    page.locator(".find").click()
    expect(page.locator("#main-nav")).to_be_hidden()
    expect(page.locator("#q")).to_be_focused()
    page.locator("#q").fill("FreePhoto")
    expect(visible).to_have_count(1)
    page.locator("#q").fill("no-such-tool-abcdef")
    expect(page.locator("#empty")).to_be_visible()
    page.locator("#reset").click()
    expect(visible).to_have_count(TOTAL)
    assert page.evaluate("document.getAnimations().length === 0")
    for value, extension, signature in (("png", "png", b"\x89PNG"), ("jpeg", "jpg", b"\xff\xd8\xff")):
        page.locator(f'[data-format="{value}"]').click()
        save = page.locator("#save-sample")
        expect(save).to_have_attribute("download", "FreeKit." + extension)
        expect(save).to_have_attribute("href", re.compile("^blob:"))
        with page.expect_download() as pending:
            save.click()
        assert pending.value.path().read_bytes().startswith(signature)
    assert not errors, errors
    ctx.close()
    ctx = browser.new_context(java_script_enabled=False, viewport={"width": 320, "height": 740})
    page = ctx.new_page()
    page.goto(url)
    expect(page.locator(".project:visible")).to_have_count(TOTAL)
    expect(page.locator(".spotlight li a:visible")).to_have_count(4)
    expect(page.locator("#start")).to_have_attribute("href", "#tools")
    expect(page.locator("#q")).to_be_hidden()
    expect(page.locator(".converter")).to_be_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    ctx.close()
    print("PASS tool launch, combined filters, empty state, sample exports, reduced motion and no-JS")


def test_storage(browser, url, mode):
    ctx = browser.new_context(locale="zh-CN")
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
    ctx = browser.new_context(locale="zh-CN")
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
    ctx = browser.new_context(locale="zh-CN", permissions=["clipboard-read", "clipboard-write"])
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

    page.set_viewport_size({"width": 320, "height": 720})
    for suffix in ("404.html", "compress-image/", "redact-screenshot/", "validate-jsonl/",
                   "en/compress-image/", "en/redact-screenshot/", "en/validate-jsonl/"):
        page.goto(url + suffix)
        for href in ("https://x.com/AIPMAndy", "https://metaver.vip/", "https://www.a6no1.cn/",
                     "https://github.com/AIPMAndy"):
            expect(page.locator(f'a[href="{href}"]').first).to_be_visible()
        entry = page.locator("[data-wechat]")
        entry.locator("button").press("Enter")
        expect(entry.get_by_role("status")).to_contain_text("AIPMAndy")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if suffix == "404.html":
            page.locator("#locale").click()
            entry.get_by_role("button", name="Copy WeChat ID").click()
            expect(entry.get_by_role("status")).to_have_text("Copied WeChat ID AIPMAndy.")
    assert not errors, errors
    ctx.close()
    print("PASS WeChat: clipboard, fallback and keyboard focus, plus contacts on guides and 404")


def test_agent_examples(browser, url):
    """Open local guides from the standalone client's results using only their synthetic inputs."""
    page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    for key, lang in (("FreePhoto", "zh"), ("FreeRedact", "en"), ("FreeJSONL", "zh")):
        query = json.dumps({"q": key, "lang": lang})
        result = json.loads(subprocess.check_output(
            [sys.executable, "-I", str(ROOT / "scripts/freekit_search.py"), url, query]))
        item = result["results"][0]
        assert item["name"] == key and item["guide"].startswith(url)
        page.goto(item["guide"])
        data, expected = item["sample"]["input"], item["sample"]["expected"]
        if key == "FreePhoto":
            page.select_option("#long-side", str(data["long_edge"]))
            button = page.locator(f'[data-format="{data["format"]}"]')
            if button.is_visible():
                button.click()
            else:
                page.click("[data-format=png]")
            expect(page.locator("#save-sample")).to_have_attribute("href", re.compile("^blob:"))
            expect(page.locator("#proof-view")).to_have_attribute("aria-busy", "false")
            assert page.locator("#photo-output").evaluate(
                "img => Math.max(img.naturalWidth,img.naturalHeight)") in range(1, expected["max_long_edge"]+1)
            assert page.locator("#save-sample").get_attribute("download").split(".")[-1] in expected["formats"]
        elif key == "FreeRedact":
            page.fill("#coverage", str(data["coverage"]))
            expect(page.locator("#coverage-value")).to_have_text(expected["coverage_label"])
        else:
            page.fill("#code-area", data["text"])
            expect(page.locator("#code-area")).to_have_attribute("aria-invalid", "false")
            expect(page.locator("#check")).to_contain_text(str(expected["valid_rows"]))
            page.fill("#code-area", data["text"] + "\n{")
            expect(page.locator("#code-area")).to_have_attribute("aria-invalid", "true")
            expect(page.locator("#check")).to_contain_text(str(expected["valid_rows"] + 1))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        print(f"PASS {key}: standalone search → local guide → sample checked")
    page.context.close()


def main():
    generated = [ROOT / path for path in ("sitemap.xml", "robots.txt", "llms.txt", "favicon.png")]
    generated.extend(ROOT / path for _, path, types in ASSETS if set(types).intersection(
        {"text/html", "text/markdown", "application/json"}) or path == "llms-full.txt")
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
                for width in (320, 390, 1280):
                    test_layout(browser, url, width)
                for mode in ("blocked", "corrupt"):
                    test_storage(browser, url, mode)
                test_legacy_favorites(browser, url)
                test_clipboard(browser, url)
                test_toolbox(browser, url)
                test_agent_examples(browser, url)
                exercise(browser, url)
                check_png_fallback(browser, url)
                browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
