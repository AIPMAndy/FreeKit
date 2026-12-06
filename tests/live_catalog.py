"""Verify real Pages bytes before running online browser regression."""
import hashlib
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://aipmandy.github.io/FreeKit/'

def fetch(url):
    with urlopen(Request(url, headers={'Cache-Control':'no-cache','User-Agent':'FreeKit-QA/1.0'}), timeout=15) as r:
        assert r.status == 200, (url, r.status)
        return r.read()

for attempt in range(15):
    try:
        for path, suffix in [('index.html',''),('sitemap.xml','sitemap.xml')]:
            live = fetch(BASE + suffix)
            expected = (ROOT / path).read_bytes()
            assert live == expected, f'{path}: deployed bytes differ'
            print(f'PASS HTTP 200 SHA-256 {BASE + suffix} {hashlib.sha256(live).hexdigest()}')
        robots = fetch('https://aipmandy.github.io/robots.txt').decode('utf-8')
        assert 'User-agent: *' in robots and 'Allow: /' in robots
        print('PASS origin robots.txt retrieved; general allow rule present (not an exhaustive robots policy audit)')
        break
    except (URLError, TimeoutError, AssertionError) as exc:
        print(f'Attempt {attempt+1}/15: {exc}', flush=True)
        if attempt == 14:
            raise
        time.sleep(15)
