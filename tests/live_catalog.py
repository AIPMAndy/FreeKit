"""Verify anonymously served bytes against the checked-out FreeKit release."""

from hashlib import sha256
from pathlib import Path
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build import PAGES_URL, PROJECT_URL
ASSETS = (
    ("", "index.html", ("text/html",)),
    ("en/", "en/index.html", ("text/html",)),
    ("404.html", "404.html", ("text/html",)),
    ("assets/toolbox.webp", "assets/toolbox.webp", ("image/webp",)),
    ("assets/toolbox-768.webp", "assets/toolbox-768.webp", ("image/webp",)),
    ("assets/share-cn.jpg", "assets/share-cn.jpg", ("image/jpeg",)),
    ("assets/share-en.jpg", "assets/share-en.jpg", ("image/jpeg",)),
    ("assets/share-compress-image-cn.jpg", "assets/share-compress-image-cn.jpg", ("image/jpeg",)),
    ("assets/share-compress-image-en.jpg", "assets/share-compress-image-en.jpg", ("image/jpeg",)),
    ("sitemap.xml", "sitemap.xml", ("application/xml", "text/xml")),
    ("robots.txt", "robots.txt", ("text/plain",)),
    ("llms.txt", "llms.txt", ("text/plain",)),
    ("llms-full.txt", "llms-full.txt", ("text/plain",)),
    ("AGENTS.md", "AGENTS.md", ("text/markdown", "text/plain", "text/x-markdown")),
    (".well-known/ai-catalog.json", ".well-known/ai-catalog.json", ("application/json",)),
    ("agent/tools.json", "agent/tools.json", ("application/json",)),
    ("website-audit.json", "website-audit.json", ("application/json",)),
) + tuple((prefix + slug + "/", prefix + slug + "/index.html", ("text/html",))
          for prefix in ("", "en/") for slug in ("compress-image", "redact-screenshot", "validate-jsonl"))


def fetch(url):
    request = Request(url, headers={"User-Agent": "FreeKit-QA/1.0", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=15) as response:
        if response.status != 200 or response.url != url:
            raise ValueError(f"{url}: unexpected response {response.status} at {response.url}")
        return response.headers.get_content_type(), response.read()


def verify_files(base):
    for suffix, path, media_types in ASSETS:
        url = base + suffix
        media_type, served = fetch(url)
        if media_type not in media_types:
            raise ValueError(f"{url}: unexpected media type {media_type}")
        expected = (ROOT / path).read_bytes()
        digest = sha256(served).hexdigest()
        if served != expected:
            raise ValueError(f"{url}: expected SHA-256 {sha256(expected).hexdigest()}, got {digest}")
        print(f"PASS {url} HTTP 200 {media_type} SHA-256 {digest}")


def verify_project_redirects():
    # The account root and sibling project URLs must keep their existing hosts.
    for suffix, path, types in ASSETS:
        if "text/html" not in types and path not in ("sitemap.xml", "llms.txt"):
            continue
        request = Request(PROJECT_URL + suffix, headers={"User-Agent": "FreeKit-QA/1.0"})
        with urlopen(request, timeout=20) as response:
            if response.url != PAGES_URL + suffix or response.status != 200:
                raise ValueError(f"{request.full_url} landed at {response.url} ({response.status})")
            if response.read() != (ROOT / path).read_bytes():
                raise ValueError(f"Redirected page differs from {path}")
            print(f"PASS {request.full_url} -> {response.url}")


if __name__ == "__main__":
    verify_files(PAGES_URL)
    verify_project_redirects()
