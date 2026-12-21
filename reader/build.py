"""Render Li Bojie's Apache-2.0 EPUB as standalone HTML for GitHub Pages."""
import re
import shutil
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

src = Path(__file__).parent
out = Path('docs/agents')
out.mkdir(parents=True, exist_ok=True)
for name in ('book.epub', 'LICENSE.txt', 'read.css', 'read.js'):
    shutil.copy(src / name, out)
chapters = {}
with ZipFile(src / 'book.epub') as book:
    for name in sorted(book.namelist()):
        if name.startswith('EPUB/media/') and not name.endswith('/'):
            (out / Path(name).name).write_bytes(book.read(name))
        if not re.fullmatch(r'EPUB/text/ch\d+.xhtml', name):
            continue
        raw = book.read(name).decode()
        title = escape(''.join(ET.fromstring(raw).find('.//{*}h1').itertext()))
        body = re.search(r'<body[^>]*>(.*)</body>', raw, re.S)[1]
        body = body.replace('../media/', '').replace('.xhtml#', '.html#')
        body = re.sub(r'<img src="([^"]+)" ([^>]+)/>', r'<a href="\1"><img src="\1" \2/></a>', body)
        body = re.sub(r'(<aside [^>]+id="fn(\d+)"[^>]*>)',r'\1<b>[\2]</b> ',body)
        chapters[Path(name).stem + '.html'] = (title, body)
assert len(chapters) == 12
title = '深入理解 AI Agent'
toc = ''.join(f'<li><a href="{key}">{label}</a></li>' for key,(label,_) in chapters.items())
pages = ['index.html', *chapters]
for i, page in enumerate(pages):
    label, body = chapters.get(page, (title, f"""
    <div class="intro"><img src="file115.jpg" alt="原书封面"><div>
    <h1>{title}</h1>设计原理与工程实践<p>李博杰 著</p>
    <a id="start" href="ch001.html">开始阅读 →</a></div></div>
    <h2>全书目录</h2><ul>{toc}</ul>
    <p><a download="AI-Agents-in-Depth-zh-CN.epub" href="book.epub">下载 EPUB · 4.7 MB</a></p>"""))
    prev = pages[i-1]
    nxt = pages[(i+1)%len(pages)]
    nav = f'<nav><a href="{prev}">← {"上一章" if i>1 else "目录"}</a><a href="{nxt}">{"下一章" if nxt!="index.html" else "目录"} →</a></nav>' if i else ''
    html = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{label} · 李博杰 · FicOo</title><link rel="stylesheet" href="read.css">
<script defer src="read.js"></script>
<header><a href="/">FicOo</a><a href="./">全书目录</a><span>{title}</span>
<button id="less" aria-label="缩小字号">A−</button><button id="more" aria-label="放大字号">A+</button></header>
<main>{body}</main>{nav}
<footer>李博杰 著 · 由中文 EPUB 转为网页，调整了排版和导航。<br>
<a href="https://github.com/bojieli/ai-agent-book">原书项目</a> · <a href="LICENSE.txt">Apache 2.0</a></footer></html>"""
    (out / page).write_text(html)

home = out.parent / 'index.html'
html = home.read_text()
marker = '<nav class="SideNav border">'
entry = '<a class="SideNav-item" href="/agents/">在线阅读 · 深入理解 AI Agent：设计原理与工程实践  /  李博杰</a>'
if entry not in html:
    assert marker in html
    home.write_text(html.replace(marker, marker + entry, 1))
