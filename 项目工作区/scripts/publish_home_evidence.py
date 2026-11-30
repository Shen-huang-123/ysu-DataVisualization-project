from pathlib import Path
import csv, re

root = Path(__file__).resolve().parents[2]
home = root/'index.html'
task = '交付文件/任务三_专题深挖/'
flagship = task+'三篇旗舰专题_研究闭环.html'
forecast = '交付文件/任务四_开放创作/02_2028洛杉矶预测/index.html#project-reading-policy'
source = task+'S2_口径的魔力/02_数据表/S2_西班牙足球水球联合剔除.csv'
with (root/source).open(encoding='utf-8-sig',newline='') as file:
    rows = list(csv.DictReader(file))
selected = [rows[0],rows[-1]]
assert [r['情景'] for r in selected]==['完整样本','同时剔除足球和水球']
buttons = ''.join(
    f'<button type="button" aria-pressed="{str(i==0).lower()}" data-ranks="{r["小项榜名次"]},{r["获奖行榜名次"]}">{r["情景"]}</button>'
    for i,r in enumerate(selected)
)
panel = f"""<div class="home-rank-proof">
<p>巴黎 2024 · 西班牙代表团</p>
<div class="home-rank-pair" aria-live="polite">
<div><span>官方小项榜</span><b data-rank-result>{selected[0]['小项榜名次']}</b></div><span aria-hidden="true">⟶</span>
<div><span>运动员获奖记录榜</span><b data-rank-result>{selected[0]['获奖行榜名次']}</b></div></div>
<div class="home-rank-controls" role="group" aria-label="西班牙排名情景">{buttons}</div>
<p>两榜均按金、银、铜排序。切换情景后，两榜都对全部代表团重新排名。</p>
<a href="{flagship}#football-water-polo">核对四种情景与复算数据 ↗</a>
</div>"""
trail = f"""<nav class="home-evidence-trail" aria-label="从奖牌口径到预测验证">
<a href="{flagship}#football-water-polo">奖牌怎么数</a>
<a href="{flagship}#brazil-figure">表现跟谁比</a>
<a href="{flagship}#dynasty-intervals">优势能否延续</a>
<a href="{forecast}">预测如何验证</a>
</nav>"""
text=home.read_text(encoding='utf8')
start,end='<!-- HOME_EVIDENCE_START -->','<!-- HOME_EVIDENCE_END -->'
text=re.sub(start+r'.*?'+end,'',text,flags=re.S)
# Replace the inline voyage widget without reserializing the scene or its scripts.
old=re.search(r'<div class="voyage-rank"><small>.*?</p></div>',text,re.S)
if old:
    text=text[:old.start()]+start+panel+trail+end+text[old.end():]
else:
    head=text.index('<div class="voyage-rank-layout">')
    at=text.index('</div></div></section>',head)
    text=text[:at]+start+panel+trail+end+text[at:]
text=re.sub(r'const rankData=.*?\n.*?\n','',text)
text=text.replace('href="交付文件/任务四_开放创作/index.html">进入开放创作',f'href="{forecast}">查看中性主榜与冻结区间')
fallback='<!-- HOME_EVIDENCE_FALLBACK -->'
text=re.sub(fallback+r'.*?<!-- /HOME_EVIDENCE_FALLBACK -->','',text,flags=re.S)
opening='<main class="chapters" id="stories">'
text=text.replace(opening,opening+fallback+'<section class="home-proof-fallback"><h2>同一届奥运，为什么会有两张奖牌榜？</h2>'+panel+trail+'</section><!-- /HOME_EVIDENCE_FALLBACK -->',1)
cover_link = '<a class="voyage-cta" href="#home-proof" data-open-home-proof>看西班牙双口径排名 <span aria-hidden="true">↓</span></a>'
if 'data-open-home-proof' not in text:
    at = text.index('</div></section>', text.index('data-scene="0" aria-label='))
    text = text[:at]+cover_link+text[at:]
text = text.replace('<section class="home-proof-fallback">','<section class="home-proof-fallback" id="home-proof">')
if 'assets/home-evidence.css' not in text:
    text=text.replace('</head>','<link rel="stylesheet" href="assets/home-evidence.css?v=2"></head>',1)
if 'assets/home-evidence.js' not in text:
    text=text.replace('</body>','<script defer src="assets/home-evidence.js"></script></body>',1)
text=text.replace('href="assets/home-evidence.css"','href="assets/home-evidence.css?v=2"')
home.write_text(text,encoding='utf8')
