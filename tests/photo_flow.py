"""Browser contract for on-device encoding, a recipient and an unsent inquiry."""
from pathlib import Path
import re
from playwright.sync_api import expect
from live_catalog import PAGES_URL as PUBLIC

ROOT=Path(__file__).resolve().parents[1]

def exercise(browser, url, width=390, lang="en", output=None):
    path = ("en/" if lang=="en" else "") + "compress-image/"
    ctx=browser.new_context(locale=lang,viewport={"width":width,"height":844 if width<768 else 960},
        has_touch=width<768,is_mobile=width<768,reduced_motion="reduce",accept_downloads=True)
    escaped,errors=[],[]
    def gate(route):
        if route.request.url.startswith(url.split("/FreeKit/")[0].rstrip("/")+"/") and route.request.method=="GET":
            route.continue_()
        else:
            escaped.append(route.request.method)
            route.abort()
    ctx.route("**/*",gate)
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.copied=s}}})")
    p=ctx.new_page()
    p.set_default_timeout(18000)
    p.on("pageerror",lambda e: errors.append(str(e)[:130]))
    p.goto(url + ("en/" if lang=="en" else ""))
    p.locator(".photo-entry a").click()
    assert p.url==url+path,p.url
    # Finish loading navigation and the favicon before observing image handling.
    p.locator("#proof-view").wait_for(state="attached")
    p.wait_for_load_state("networkidle")
    save=p.locator("#save-sample")
    def ready():
        p.wait_for_function("document.querySelector('#proof-view').getAttribute('aria-busy') === 'false'")
        href = save.get_attribute("href")
        assert href and href.startswith("blob:"),(p.locator("#sample-size").inner_text(),p.locator("#photo-error").inner_text(),errors)
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    def snap(name):
        if output:
            p.screenshot(path=output/(name+"-"+lang+"-"+str(width)+".jpg"),quality=88)
    ready()
    req=[]
    p.on("request",lambda r:req.append(r.url)if r.url.startswith("http")else None)
    initial=p.locator("#sample-size").inner_text()
    with p.expect_file_chooser()as chooser:
        p.locator("#choose-photo").click()
    fixture=(ROOT/"assets/share-cn.jpg").read_bytes()
    image={"name":"private-name-A473.jpg","mimeType":"image/jpeg","buffer":fixture}
    chooser.value.set_files(image)
    expect(p.locator("#reset-photo")).to_be_visible()
    ready()
    assert p.evaluate("document.getElementById('photo-original').naturalWidth===1200")
    p.locator("#compare").press("ArrowRight")
    assert p.locator("#compare").input_value()=="51"
    p.locator("#long-side").select_option("1600")
    for fmt in ("png","webp","jpeg"):
        p.locator("[data-format="+fmt+"]").click()
    ready()
    expect(p.locator("#sample-size")).to_contain_text("1200 × 630")
    sizes={}
    for kind in ("png","webp","jpeg"):
        p.locator("[data-format="+kind+"]").click()
        ready()
        with p.expect_download()as download:
            save.click()
        data=download.value.path().read_bytes()
        assert data.startswith(dict(png=b"\x89PNG",webp=b"RIFF",jpeg=b"\xff\xd8")[kind])
        assert b"private-name" not in data
        sizes[kind]=len(data)
    assert p.locator("#difference").inner_text()
    p.locator("#share-recipe").click()
    expected=PUBLIC+path+"#recipe=1600-jpeg"
    expect(p.locator("#recipe-output")).not_to_be_empty()
    assert p.evaluate("window.copied")==expected
    snap("download")
    p.locator("#plan summary").click()
    p.locator("#post-rate").select_option("often")
    expect(p.locator("#proposal")).to_be_hidden()
    p.locator("#bottleneck").select_option("platform")
    p.locator("#copy-brief").click()
    assert "FreeKit" in p.evaluate("window.copied") and "private-name" not in p.evaluate("window.copied")
    expect(p.locator("#coaching")).to_have_attribute("href","https://metaver.vip/services#creator")
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.locator("#workflow-heading").evaluate("el=>el.scrollIntoView({block:'start'})")
    snap("inquiry")
    p.evaluate("()=>{navigator.clipboard.writeText=()=>Promise.reject()}")
    p.locator("#copy-brief").click()
    expect(p.locator("#brief")).to_be_focused()
    p.locator("#share-recipe").click()
    expect(p.locator("#recipe-address")).to_have_value(expected)
    p.locator("#recipe-address").press("Escape")
    expect(p.locator("#share-recipe")).to_be_focused()
    assert not req and not escaped,(req,escaped)
    events=p.evaluate("performance.getEntriesByType('mark').filter(e=>e.name.startsWith('freekit.')).map(e=>e.name)")
    assert "freekit.coaching.draft_copied" in events
    p.goto(url+expected.removeprefix(PUBLIC))
    expect(p.locator("#reset-photo")).to_be_hidden()
    ready()
    expect(p.locator("#long-side")).to_have_value("1600")
    expect(p.locator("#recipe-state")).not_to_be_empty()
    expect(p.locator("#brief")).to_have_value("")
    # A second browser context models a recipient with no previous visit.
    peer=browser.new_context(locale=lang,viewport={"width":width,"height":844},reduced_motion="reduce",accept_downloads=True)
    peer.route("**/*",gate)
    p=peer.new_page()
    p.set_default_timeout(18000)
    p.on("pageerror",lambda e:errors.append(str(e)[:110]))
    p.goto(url+expected.removeprefix(PUBLIC))
    save=p.locator("#save-sample")
    ready()
    expect(p.locator("#long-side")).to_have_value("1600")
    expect(p.locator("#reset-photo")).to_be_hidden()
    snap("recipient")
    p.locator("#photo-file").set_input_files(image)
    ready()
    with p.expect_download() as recipient:
        save.click()
    assert recipient.value.path().read_bytes().startswith(b"\xff\xd8")
    assert p.evaluate("performance.getEntriesByName('freekit.image.shared_activation').length===1")
    p.locator("#photo-file").set_input_files({"name":"bad.png","mimeType":"image/png","buffer":b"broken"})
    expect(p.locator("#photo-error")).not_to_be_empty()
    expect(save).not_to_have_attribute("href",re.compile(".+"))
    expect(p.locator("#share-recipe")).to_be_disabled()
    p.locator("#reset-photo").click()
    ready()
    p.goto(url+path+"#recipe=private-name")
    expect(p.locator("#long-side")).to_have_value("960")
    ready()
    expect(p.locator("#recipe-state")).not_to_be_empty()
    assert not errors and not escaped,(errors,escaped)
    peer.close()
    ctx.close()
    print("PASS",lang,width,initial,"export bytes",sizes,flush=True)
    return dict(width=width,lang=lang,sourceBytes=len(fixture),downloads=sizes,share=expected,privateRequests=0,
                sample=initial,recipientExport=True,draftCopy=True,events=events)


def check_png_fallback(browser, url):
    """A shared WebP preset must still yield a usable, correctly labelled file."""
    page = browser.new_page(viewport={"width":320, "height":760})
    page.add_init_script("""
        const encode = HTMLCanvasElement.prototype.toDataURL;
        HTMLCanvasElement.prototype.toDataURL = function(type, quality) {
            return encode.call(this, type === 'image/webp' ? 'image/png' : type, quality);
        };
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.copied=s}}});
    """)
    for prefix in ("", "en/"):
        path = prefix + "compress-image/"
        page.goto(url + path + "#recipe=1600-webp")
        expect(page.locator("[data-format=webp]")).to_be_hidden()
        expect(page.locator("#recipe-state")).to_contain_text("WebP")
        expect(page.locator("#long-side")).to_have_value("1600")
        expect(page.locator("[data-format=png]")).to_have_attribute("aria-pressed","true")
        expect(page.locator("#save-sample")).to_have_attribute("href", re.compile("^blob:"))
        with page.expect_download() as file:
            page.locator("#save-sample").click()
        assert file.value.path().read_bytes().startswith(b"\x89PNG")
        page.locator("#share-recipe").click()
        assert page.evaluate("window.copied") == PUBLIC + path + "#recipe=1600-png"
        page.locator("[data-format=jpeg]").click()
        expect(page.locator("#recipe-state")).to_be_empty()
        expect(page.locator("#sample-size")).to_contain_text("JPG")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.context.close()
    print("PASS WebP unavailable: shared size retained, PNG download and link, JPG recovery")
