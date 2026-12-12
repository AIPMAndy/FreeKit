"""Generate project-local 1200 x 630 social cards from the localized titles and original art."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
from html import escape
from lessons import LESSONS
from site_copy import COPY
ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
    page = browser.new_page(viewport={"width":1200,"height":630},device_scale_factor=1)
    for lang,code in enumerate(("cn","en")):
        for lesson in [None,*LESSONS.values()]:
            suffix = lesson["slug"]+"-" if lesson else ""
            if os.environ.get("COVER_SLUG") and suffix != os.environ["COVER_SLUG"] + "-":
                continue
            title = escape(lesson["title"][lang]) if lesson else escape(COPY["HERO_TITLE"][lang])+"<br>"+escape(COPY["HERO_END"][lang])
            subtitle = lesson["product"] if lesson else ["免费网页工具箱","Browser toolbox"][lang]
            if lesson and lesson["slug"] == "compress-image":
                subtitle = ["本地处理 · 分享压图设置","On-device · Share settings"][lang]
            markup=f"""<!doctype html><meta charset="UTF-8"><style>
              *{{box-sizing:border-box}}body{{margin:0;background:white;color:#161614;font:600 36px 'Helvetica Neue','PingFang SC',sans-serif;letter-spacing:-1.8px;overflow:hidden}}
              main{{padding:54px 0 54px 64px;display:grid;grid-template-columns:480px 640px;align-items:center;height:630px;gap:8px}}
              section{{display:flex;flex-direction:column;justify-content:space-between;height:494px}}header{{display:flex;gap:14px;align-items:center}}header img{{width:56px}}
              h1{{font-size:{(57 if lang else 66) if lesson else (77 if lang else 90)}px;line-height:1.13;letter-spacing:-.053em;margin:0;text-wrap:balance}}
              i{{display:inline-block;margin-left:.08em;background:#ff5b10;width:.19em;height:.19em;border-radius:50%}}footer{{font-size:25px;color:#50504b;letter-spacing:-.4px}}
              main>img{{width:640px}}</style><main><section><header><img src="brand-mark.webp">FreeKit</header>
              <h1>{title}<i></i></h1><footer>{escape(subtitle)}　/　Andy</footer></section><img src="toolbox.webp"></main>"""
            # A local, inert HTML file avoids any external asset fetches.
            import tempfile
            with tempfile.TemporaryDirectory() as temp:
                html=Path(temp)/"cover.html"
                html.write_text('<base href="'+(ROOT/'assets').as_uri()+'/">'+markup,encoding='utf8')
                page.goto(html.as_uri())
                assert page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
                assert page.evaluate("document.body.scrollWidth <= 1200 && document.querySelector('section').scrollHeight <= 494")
                page.screenshot(path=str(ROOT/f"assets/share-{suffix}{code}.jpg"),quality=91)
    browser.close()
