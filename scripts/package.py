#!/usr/bin/env python3
"""Package a preview or a static deployment, defaulting to the official Pages URL."""

import argparse
import os
from urllib.parse import urlsplit

from build import AUDIT_FILE, PAGES_URL, ROOT, build, public_base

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
    if site and not preview and urlsplit(site).path == "/":
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site}sitemap.xml\n", encoding="utf-8")
    else:
        # Origin-root robots are useful only when publishing at the origin root.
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
