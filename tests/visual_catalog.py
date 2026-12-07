"""Capture actual source pages without injecting mock content or external assets."""
import os, re, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
out = Path("/tmp/freekit-visual")
out.mkdir(parents=True, exist_ok=True)
before = out / "before.html"
base = os.getenv("BASE_SHA", "")
if re.fullmatch(r"[a-f0-9]{40}", base):
    old = subprocess.run(["git","show",f"{base}:index.html"],cwd=root,capture_output=True)
    if old.returncode == 0:
        before.write_bytes(old.stdout)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (360,390,1280):
        for theme in ("light","dark"):
            ctx = browser.new_context(viewport={"width":width,"height":900},color_scheme=theme,reduced_motion="reduce")
            page=ctx.new_page()
            if before.exists():
                page.goto(before.as_uri())
                page.screenshot(path=str(out/f"before-{width}-{theme}.png"),animations="disabled")
            errors=[]
            page.on("pageerror",lambda err: errors.append(str(err)))
            page.goto((root/"index.html").as_uri())
            expect(page.locator(".tool")).to_have_count(138)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width,theme)
            assert page.locator(".tool").first.evaluate("(e)=>getComputedStyle(e).transitionDuration==='0s'")
            bg = page.locator(".tool").first.evaluate("(e)=>getComputedStyle(e).backgroundColor")
            assert bg == ("rgb(255, 255, 255)" if theme=="light" else "rgb(32, 33, 39)"), (theme,bg)
            page.screenshot(path=str(out/f"after-{width}-{theme}.png"),animations="disabled")
            page.locator('[data-jump="design"]').click()
            expect(page.locator('.filter[data-cat="design"]')).to_be_focused()
            expect(page.locator('.filter[data-cat="design"]')).to_have_attribute("aria-pressed","true")
            assert 0 < page.locator(".tool:visible").count() < 138
            assert not errors, errors
            ctx.close()
            print(f"PASS visual {width}px {theme}")
    browser.close()
