#!/usr/bin/env python3
import json, html, re
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'projects.json').read_text())
E=lambda x:html.escape(str(x),quote=True)
cats={'ai':('✦','AI 与智能体','AI & agents'),'design':('◈','设计与媒体','Design & media'),'dev':('⌘','开发与效率','Dev & productivity'),'business':('↗','创业与获客','Business & growth'),'career':('◎','求职与成长','Career & growth'),'research':('⊙','科研与知识','Research & knowledge'),'other':('□','其他项目','Other projects')}
kinds={'tool':('工具','Tool'),'guide':('教程','Guide'),'directory':('资源库','Directory'),'skill':('Skill','Skill'),'unreviewed':('待审核','Unreviewed')}
def trans(tag,zh,en,attrs=''):
 return f'<{tag} {attrs} data-zh="{E(zh)}" data-en="{E(en)}">{E(zh)}</{tag}>'
def card(x):
 n=x['name']; u=x['url']; icon,cz,ce=cats[x['category']]; kz,ke=kinds[x['kind']]; live=x.get('online_url'); license=x.get('license')
 assert re.fullmatch(r'[\w.-]+',n,flags=re.ASCII) and u==f'https://github.com/AIPMAndy/{n}'
 assert not live or (urlsplit(live).netloc=='aipmandy.github.io' and urlsplit(live).scheme=='https' and x['online_status']=='page_retrieved')
 zh=x['zh']; en=x['en']; terms=' '.join([n,zh,en,cz,ce,kz,ke,license or ''])
 target='target="_blank" rel="noopener noreferrer"'
 go=f'<a class="live" href="{E(live)}" {target}>{trans("span","打开页面","Open page")} ↗</a>' if live else ''
 status=('已核对页面','Page checked') if live else (('README 已核对','README reviewed') if license else ('待核验','Pending review'))
 label=f'{kz} · {license or status[0]}';labelen=f'{ke} · {license or status[1]}'
 return f'<article class="tool" data-name="{E(n)}" data-cat="{E(x["category"])}" data-kind="{E(x["kind"])}" data-online="{str(bool(live)).lower()}" data-search="{E(terms)}"><div class="tool-top"><span class="tile-icon {E(x["category"])}" aria-hidden="true">{icon}</span><button class="star" data-fav="{E(n)}" aria-label="收藏 {E(n)}" aria-pressed="false">☆</button></div><h2><a href="{E(live or u)}" {target}>{E(n)}</a></h2>{trans("p",zh,en)}{trans("div",label,labelen,"class=\"meta\"")}<div class="tool-bottom">{go}<a class="repo" href="{E(u)}" {target}>{trans("span","源码","GitHub")} ↗</a></div></article>'
assert len({x['name'].lower() for x in rows})==len(rows)
assert all(x['name'] not in ('AIPMAndy','AIPMAndy.github.io') for x in rows)
s=(ROOT/'src/template.html').read_text().replace('@@CARDS@@','\n'.join(map(card,rows))).replace('@@TOTAL@@',str(len(rows))).replace('@@READABLE@@',str(sum(bool(x.get('online_url')) for x in rows)))
assert '@@' not in s
(ROOT/'index.html').write_text(s)
print(f'Built {len(rows)} cards, {sum(bool(x.get("online_url")) for x in rows)} checked links; {len(s.encode())} bytes')
