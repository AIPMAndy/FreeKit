#!/usr/bin/env python3
"""Package a preview or a static deployment using the FreeKit project domain."""

import argparse
import os
from shutil import copyfile
from urllib.parse import urlsplit

from build import AUDIT_FILE, PAGES_HOST, PAGES_URL, ROOT, build, public_base

SOURCE_ROOT = ROOT

HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Cache-Control: public, max-age=300, stale-while-revalidate=60
"""


def package(site=PAGES_URL, preview=False, out=None, *, channel="standalone-web"):
    # The directory, export screens and share cards are approved only for the independent site.
    if channel != "standalone-web":
        raise ValueError("FreeKit supports independent websites only. No embedded or game package was generated.")
    site = public_base(site) if site and not preview else None
    if out is None:
        out = ROOT / "dist"
    build(out, site, preview)
    if out.resolve() != SOURCE_ROOT:
        guard = out / "freeguard"
        guard.mkdir(exist_ok=True)
        for asset in (SOURCE_ROOT / "freeguard").iterdir():
            if asset.suffix in {".html", ".md", ".json", ".xml", ".css", ".js", ".png", ".webmanifest"}:
                copyfile(asset, guard / asset.name)
        copyfile(SOURCE_ROOT / "LICENSE", out / "LICENSE")
    if site == PAGES_URL and not preview:
        (out / "CNAME").write_text(PAGES_HOST + "\n", encoding="ascii")
    else:
        (out / "CNAME").unlink(missing_ok=True)
    if not site or urlsplit(site).path != "/":
        (out / "robots.txt").unlink(missing_ok=True)
    if preview or not site:
        (out / "sitemap.xml").unlink(missing_ok=True)
        (out / AUDIT_FILE).unlink(missing_ok=True)
    (out / "_headers").write_text(HEADERS, encoding="utf-8")
    (out / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Build a noindex candidate for local QA")
    args = parser.parse_args()
    configured = os.environ.get("FREEKIT_SITE_URL", "").strip()
    package(configured or PAGES_URL, args.preview, channel=os.environ.get("FREEKIT_CHANNEL", "standalone-web"))
