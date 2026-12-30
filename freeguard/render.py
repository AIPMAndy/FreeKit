"""Build the public pages from reviewed Markdown and JSON. Python-Markdown 3.5.2."""
from pathlib import Path
from html import escape as e
from datetime import datetime
from email.utils import format_datetime
import json
import re
import xml.etree.ElementTree as ET
import markdown

root = Path(__file__).resolve().parent
base = 'https://k.a6no1.cn/freeguard/'
intro, *parts = (root/'guide.md').read_text().split('\n## ')
pages = {}
for part in parts:
    head, body = part.split('\n', 1)
    key, title, desc = head.split(' | ')
    pages[key] = dict(title=title, desc=desc, body=body.strip(), url=base+key+'.html')
roles = dict(zip(list(pages)[:4], ['学生','职场新人','管理者','小企业']))
news = json.loads((root/'news.json').read_text())
date = news['checked']
stamp = f'<small data-check="{date}">核验 {date[:10]} · {date[11:16]} UTC · 人工选编</small>'
items = news['items']
(root/'guides.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2)+'\n')
repo = 'https://github.com/AIPMAndy/FreeKit/tree/main/freeguard'
def page(key, title, content):
    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#ffffff">
<title>{e(title)} · FreeGuard / FreeKit</title>
<link rel="canonical" href="{base}{'' if key=='index' else key+'.html'}">
<link rel="manifest" href="app.webmanifest"><link rel="apple-touch-icon" href="guard-192.png"><link rel="icon" href="guard-192.png">
<link rel="alternate" type="application/rss+xml" href="feed.xml" title="FreeGuard 安全情报">
<link rel="stylesheet" href="style.css"><script defer src="page.js"></script></head>
<body><header><a href="index.html"><b><i>FreeKit</i> / FreeGuard</b></a>
<nav><a href="index.html#chapters">目录</a><a href="news.html">安全情报</a><a href="tools.html">官方工具</a><a href="print.html">打印</a><a href="emergency.html">紧急处理</a></nav></header>
<main>{content}</main>
<footer><a href="https://k.a6no1.cn/">← FreeKit</a><a href="tools.html">安装与隐私</a><a href="guide.md">Markdown</a><a href="{repo}">源码与 MCP</a><a href="feed.xml">RSS</a><a href="news.json">JSON</a><a href="../LICENSE">MIT</a><span>更新 {date[:10]}</span></footer></body></html>"""
    (root/(key+'.html')).write_text(html+'\n')

def card(k, n):
    p = pages[k]
    return f'<a class="card" href="{k}.html"><small>{n:02d}</small><strong>{e(p["title"])}</strong><span>{e(p["desc"])}</span></a>'

digest = ''.join(f'<a class="headline" href="news.html#{i["id"]}"><time>{i["date"][5:]}</time>{e(i["title"])}</a>' for i in items[:3])
cards = [card(k,n) for n,k in enumerate(pages,1)]
page('index','安全自救手册',f"""
<div class="hero"><div><span class="stamp">FREEGUARD　/　自查指南　01</span><h1>安全自救手册</h1>
<p>AI 时代，个人与一人公司如何保护账号、设备和收入？<br>从主邮箱开始，逐项确认。无需安装或上传。</p>
<a class="btn" href="start.html">开始 30 分钟自查　→</a></div>
<div class="digest"><div class="row"><strong>最新安全情报</strong><a href="news.html">查看全部 ↗</a></div>{stamp}{digest}</div></div>
<h2>按你的身份开始</h2><div class="grid">{''.join(cards[:4])}</div>
<h2 id="chapters">按问题查找</h2><div class="grid">{''.join(cards[4:])}</div>
<details><summary>使用范围 / English</summary>{markdown.markdown(intro.split(chr(10)*2,2)[2])}</details>""")
def layout(k, content):
    links = ''.join('<a href="'+j+'.html"'+(' aria-current="page"' if j==k else '')+'>'+e(p['title'])+'</a>' for j,p in pages.items())
    return f'<div class="layout"><aside>{links}</aside><article><details class="mobile"><summary>切换章节</summary>{links}</details>{content}</article></div>'

def render(body):
    html = markdown.markdown(body)
    def task(m):
        title = re.sub('<[^>]+>', '', m[1]).split('。')[0]
        return '<li><input type="checkbox" aria-label="'+e(title)+'" autocomplete="off"><div>'+m[1]+'</div></li>'
    return re.sub(r'<li>\[ \] (.*?)</li>', task, html)

sheets = []
for k,p in pages.items():
    body = render(p['body'])
    count = body.count('<input')
    action = f'<div class="progress"><progress max="{count}" value="0" aria-label="本页核对进度"></progress><output aria-live="polite"></output>仅本页，不保存 · 只查获授权资产</div>' if count else ''
    heading = f'<span class="stamp">FREEGUARD / {e(p["desc"])}</span><h1>{e(p["title"])}</h1>'
    page(k,p['title'],layout(k,heading+'<p class="note">已失控或有资金损失 → 紧急处理。今天先做基础项，深入项安排在有备份和回退条件时。未知项留空。</p>'+action+body+'<button>打印本章</button>'))
    if k in roles:
        sheets.append('<div class="sheet">'+heading+body+'</div>')
page('print','四类自查表','<div class="row"><h2>四类自查表</h2><button>打印或保存 PDF</button></div><p class="note">只需一类？打开对应章节，选底部打印本章。仅本人授权范围，未知项留空。不记录秘密。</p><article>'+''.join(sheets)+'</article>')
rss = ET.Element('rss',version='2.0')
channel = ET.SubElement(rss,'channel')
def put(node, **pairs):
    for key,val in pairs.items():
        ET.SubElement(node,key).text = val
def rfc(s):
    return format_datetime(datetime.fromisoformat(s.replace('Z','+00:00')),usegmt=True)
put(channel,title='FreeGuard 安全情报',link='https://github.com/AIPMAndy/FreeKit/blob/main/freeguard/news.md',description='公开通报与防御建议',lastBuildDate=rfc(date))
content = f"""<span class="stamp">FREEGUARD / 简报</span><h1>安全情报</h1>{stamp}
<p>先看自己是否使用相关产品。高优先表示范围匹配时今天核查，常规表示安排更新。级别为编辑建议，不能证明你已受影响。每条事实来自所引原文，行动建议由手册整理。快照超过七天请复查原站。</p>
<p><a href="feed.xml">订阅 RSS</a> · <a href="news.json">JSON</a> · <a href="https://chromereleases.googleblog.com/feeds/posts/default">Chrome 官方订阅</a> · <a href="https://status.w3.org/">W3C 状态与订阅</a> · <a href="https://support.apple.com/en-us/100100">苹果更新</a> · <a href="https://www.cisa.gov/known-exploited-vulnerabilities-catalog">CISA 已知利用目录</a></p>"""
brief = ["# FreeGuard 安全情报", f"最后核验 {date}。超过七天请复查公告。优先级仅表示与产品匹配时的行动建议。"]
for i in items:
    actions = ' '.join(roles[k]+' · '+v for k,v in i['actions'].items())
    link = 'https://github.com/AIPMAndy/FreeKit/blob/main/freeguard/news.md#'+i['id']
    put(ET.SubElement(channel,'item'),title=i['title'],link=link,guid=link,category=i['severity'],pubDate=rfc(i['date']+'T00:00:00Z'),description=' '.join([i['date'],i['scope'],i['fact'],i['limit'],actions,i['source'],'核验',i['checked']]))
    brief.extend(["## "+i["id"], "### "+i["title"], i["date"]+" 发布 · "+i["severity"]+"优先 · "+i["scope"],i["fact"],i["limit"],actions,"[官方原文]("+i["source"]+") · 更新 "+i["checked"]])
    lines = ''.join(f'<li><a href="{k}.html">{roles[k]}</a>　{e(v)}</li>' for k,v in i['actions'].items())
    content += f"""<section id="{i['id']}"><span class="stamp">{i['date']} 发布 / {i['severity']}优先</span>
<h2>{e(i['title'])}</h2><p><strong>相关范围　</strong>{e(i['scope'])}</p><p>{e(i['fact'])}</p>
<p class="note">证据边界　{e(i['limit'])}</p><ul>{lines}</ul><a href="{e(i['source'])}">查看原始公告 ↗</a>
<small data-check="{i['checked']}">　更新核验 {i['checked'][:10]} {i['checked'][11:16]} UTC</small></section>"""
page('news','安全情报',layout('news',content))
ET.ElementTree(rss).write(root/'feed.xml',encoding='utf-8',xml_declaration=True)
(root/'news.md').write_text('\n\n'.join(brief)+'\n')
