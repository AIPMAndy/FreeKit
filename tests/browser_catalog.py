"""Regression checks against the real generated FreeKit catalog, no external sites."""
import os
import hashlib
import time
from urllib.request import Request, urlopen
from urllib.error import URLError
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
before = (ROOT / "index.html").read_bytes()
subprocess.run([sys.executable, str(ROOT / "scripts/build.py")], check=True)
assert before == (ROOT / "index.html").read_bytes(), "Generated index differs from source"
url = (ROOT / "index.html").as_uri()
live = os.getenv("FREEKIT_LIVE") == "1"
if live:
    base = "https://aipmandy.github.io/FreeKit/"
    # Pages branch deployments are asynchronous. Wait for exact bytes, never
    # accept an older deployment just because it responds with HTTP 200.
    files = {"": "index.html", "projects.json": "projects.json", "review.json": "review.json"}
    for attempt in range(18):
        try:
            for relative, local in files.items():
                expected = (ROOT / local).read_bytes()
                address = base + relative + "?qa=" + hashlib.sha256(expected).hexdigest()
                request = Request(address, headers={"Cache-Control": "no-cache", "User-Agent": "FreeKit-public-QA"})
                with urlopen(request, timeout=10) as response:
                    assert response.status == 200 and response.geturl() == address, "Unexpected public response"
                    actual = response.read(len(expected) + 1)
                assert actual == expected, f"Public bytes do not match: {local}"
            break
        except (URLError, TimeoutError, AssertionError) as exc:
            print(f"Pages verification attempt {attempt + 1}: {exc}", flush=True)
            if attempt == 17:
                raise
            time.sleep(15)
    for local in files.values():
        print(f"PASS public HTTP 200 and SHA-256 {local}: {hashlib.sha256((ROOT / local).read_bytes()).hexdigest()}")
    url = base + "?qa=" + hashlib.sha256(before).hexdigest()

def navigate(page, reload=False):
    response = page.reload() if reload else page.goto(url)
    if live:
        assert response is not None and response.status == 200 and response.url == url
        assert response.body() == before, "Browser received a different deployed homepage"

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
    for width in (360, 390, 1280):
        ctx = browser.new_context(viewport={"width": width, "height": 820}, reduced_motion="reduce")
        if live:
            ctx.route('**/*', lambda route: route.continue_())  # disable HTTP cache
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        navigate(page)
        expect(page.locator(".tool")).to_have_count(138)
        expect(page.locator(".tool:visible")).to_have_count(138)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator(".tool").first.evaluate("(e) => getComputedStyle(e).transitionDuration === '0s'")
        page.keyboard.press("Tab")
        expect(page.locator(".skip")).to_be_focused()
        page.keyboard.press("Control+k")
        expect(page.locator("#q")).to_be_focused()
        page.locator("#q").fill("FreeCover")
        expect(page.locator(".tool[data-name=FreeCover]")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator(".tool:visible")).to_have_count(138)
        page.locator("[data-kind=online]").click()
        expect(page.locator(".tool:visible")).to_have_count(7)
        page.locator(".kind[data-kind=all]").click()
        star = page.locator("[data-fav=FreeCover]")
        star.click()
        expect(star).to_have_attribute("aria-pressed", "true")
        expect(star).to_be_focused()
        page.locator("#fav").click()
        expect(page.locator(".tool:visible")).to_have_count(1)
        page.locator("#lang").click()
        expect(page.locator("html")).to_have_attribute("lang", "en")
        expect(page.locator("footer a[href='https://metaver.vip/']")).to_have_text("Personal site")
        navigate(page, reload=True)
        expect(star).to_have_attribute("aria-pressed", "true")
        expect(page.locator("html")).to_have_attribute("lang", "en")
        for href in ("https://metaver.vip/", "https://www.a6no1.cn/", "https://metaver.vip/services"):
            expect(page.locator(f"footer a[href='{href}']")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        ctx.close()
        print(f"PASS {width}px search, filters, favorites, keyboard, language, links, reduced motion, overflow")
    for mode in ("blocked", "corrupt"):
        ctx = browser.new_context()
        if mode == "blocked":
            ctx.add_init_script("Object.defineProperty(Storage.prototype,'setItem',{value(){throw new Error('blocked')}})")
        else:
            ctx.add_init_script("localStorage.setItem('freekit.favorites',JSON.stringify('invalid record'))")
        if live:
            ctx.route('**/*', lambda route: route.continue_())  # disable HTTP cache
        page = ctx.new_page()
        navigate(page)
        star = page.locator("[data-fav=FreeCover]")
        star.click()
        expect(star).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#storage-status")).to_be_visible()
        if mode == "corrupt":
            assert page.evaluate("localStorage.getItem('freekit.favorites')") == '"invalid record"'
        page.locator("#lang").click()
        expect(page.locator("#storage-status")).to_contain_text("session-only")
        ctx.close()
        print(f"PASS {mode} storage disclosure and session functionality")
    browser.close()
