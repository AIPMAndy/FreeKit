#!/usr/bin/env python3
"""Build a deployment-only directory. Use the official Pages canonical unless an alternative is explicitly configured."""
import html, os, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(root/'scripts/build.py')],check=True)
site=root/'dist';site.mkdir(exist_ok=True)
for p in site.iterdir():
 if p.is_file():p.unlink()
 else:raise SystemExit(f'Unexpected directory: {p}')
s=(root/'index.html').read_text();base=os.environ.get('FREEKIT_SITE_URL','').strip()
if base:
 u=urlsplit(base)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment:raise SystemExit('FREEKIT_SITE_URL must be the configured public HTTPS base URL')
 base=base.rstrip('/')+'/'
 escaped=html.escape(base,quote=True)
 # Replace the existing official canonical and structured-data URL together.
 s=s.replace('rel="canonical" href="https://aipmandy.github.io/FreeKit/"',f'rel="canonical" href="{escaped}"').replace('property="og:url" content="https://aipmandy.github.io/FreeKit/"',f'property="og:url" content="{escaped}"')
 import json
 s=s.replace('"url":"https://aipmandy.github.io/FreeKit/"','"url":'+json.dumps(base).replace('<', '\\u003c'))

 (site/'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{escaped}</loc></url></urlset>\n')
 # robots.txt is authoritative only when placed at origin root, not GitHub project subpaths.
 if u.path in ('','/'):(site/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
else:
 shutil.copyfile(root/'sitemap.xml',site/'sitemap.xml')
(site/'index.html').write_text(s)
(site/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Cache-Control: public, max-age=300, stale-while-revalidate=60\n')
(site/'.nojekyll').touch()
print('Packaged',', '.join(sorted(p.name for p in site.iterdir())))
