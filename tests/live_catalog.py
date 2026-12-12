"""Verify anonymously served bytes against the checked-out FreeKit release."""

from hashlib import sha256
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PAGES_URL = "https://aipmandy.github.io/FreeKit/"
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


def verify_origin_robots(base):
    url = urljoin(base, "/robots.txt")
    try:
        media_type, body = fetch(url)
    except HTTPError as error:
        if error.code not in (404, 410):
            raise
        print(f"{url}: HTTP {error.code}, origin has no robots file")
        return
    if media_type != "text/plain" or not body.strip() or body.lstrip().startswith(b"<"):
        raise ValueError(f"{url}: expected a plain-text robots file, got {media_type}")
    print(f"PASS {url} HTTP 200 text/plain")


if __name__ == "__main__":
    verify_files(PAGES_URL)
    verify_origin_robots(PAGES_URL)
