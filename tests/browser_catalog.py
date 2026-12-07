"""Regression checks against the real generated FreeKit catalog, no external sites."""
import os
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
before = (ROOT / "index.html").read_bytes()
subprocess.run([sys.executable, str(ROOT / "scripts/build.py")], check=True)
assert before == (ROOT / "index.html").read_bytes(), "Generated index differs from source"
url = os.getenv("FREEKIT_TEST_URL") or (ROOT / "index.html").as_uri()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
    for width in (360, 390, 1280):
        ctx = browser.new_context(viewport={"width": width, "height": 820}, reduced_motion="reduce")
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url)
        expect(page.locator(".tool")).to_have_count(138)
        expect(page.locator(".tool:visible")).to_have_count(138)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator(".tool").first.evaluate("(e) => getComputedStyle(e).transitionDuration === '0s'")
        page.locator('[data-jump="ai"]').click()
        expect(page.locator('.filter[data-cat="ai"]')).to_have_attribute("aria-pressed", "true")
        assert page.locator(".tool:visible").count() > 0
        assert page.locator(".tool:visible").count() < 138
        page.locator('.filter[data-cat="all"]').click()
        page.reload()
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
        page.reload()
        expect(star).to_have_attribute("aria-pressed", "true")
        expect(page.locator("html")).to_have_attribute("lang", "en")
        for href in ("https://metaver.vip/", "https://www.a6no1.cn/", "https://metaver.vip/services"):
            expect(page.locator(f"footer a[href='{href}']")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        expect(page.locator('link[rel=canonical]')).to_have_attribute('href', 'https://aipmandy.github.io/FreeKit/')
        assert page.locator('script[type="application/ld+json"]').evaluate('(e) => JSON.parse(e.textContent).author.name') == 'AI 酋长 Andy'
        # Deterministically exercise both clipboard outcomes without writing a real user's clipboard.
        page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async v=>{window.__copied=v}}})")
        page.locator('#copy-wechat').click()
        expect(page.locator('#copy-status')).to_have_text('Copied')
        assert page.evaluate('window.__copied') == 'AIPMAndy'
        page.evaluate("() => { navigator.clipboard.writeText=async()=>{throw new Error('denied')}; }")
        page.locator('#copy-wechat').click()
        expect(page.locator('#copy-status')).to_contain_text('manually')
        expect(page.locator('#copy-wechat')).to_be_focused()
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
        page = ctx.new_page()
        page.goto(url)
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
