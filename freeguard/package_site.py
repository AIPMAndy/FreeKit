"""Create the portable public site without build or adapter code."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parent
assets = ['app.webmanifest','guard-192.png','guard-512.png','feed.xml','style.css','page.js',
          'guide.md','news.md','news.json','guides.json','capability.json']
import json
for key in ['index','news','print', *json.loads((root/'guides.json').read_text())]:
    assets.append(key+'.html')
with ZipFile(root/'FreeGuard.zip','w') as out:
    for name in ['LICENSE'] + ['freeguard/'+a for a in assets]:
        out.writestr(ZipInfo(name), (root.parent/name).read_bytes(), compress_type=ZIP_DEFLATED)
