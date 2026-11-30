"""Apply the task-entry style after forecast page generation."""
import csv
import re
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT/'交付文件/任务四_开放创作/02_2028洛杉矶预测/index.html'
soup = BeautifulSoup(PAGE.read_text(encoding='utf8'), 'html.parser')
body = soup.body
body['class'] = list(dict.fromkeys([*body.get('class', []), 'forecast-method-page']))
hero = soup.select_one('.m-hero')
hero.select_one('.m-eyebrow').string = '04 洛杉矶 2028 / 方法与复现'
hero.h1.clear()
hero.h1.append(BeautifulSoup('预测不是答案，<br><em>是可检验的假设</em>', 'html.parser'))
hero.select_one('.m-lead').string = '先读最新中性基准，再用历史回测核对模型假设。原项目级集成与旧榜可在历史情景中展开比较。'
for old in soup.select('#forecast-method-style, .method-jumps'):
    old.decompose()
hero.append(BeautifulSoup(
    '<nav class="method-jumps" aria-label="预测页导览"><a href="#project-reading-policy">看中性基准 ↓</a>'
    '<a href="#forecast-same-unit">看同口径回测 ↓</a><a href="#legacy-scenarios">看历史情景 ↓</a></nav>',
    'html.parser',
))
soup.head.append(soup.new_tag('link', id='forecast-method-style', rel='stylesheet',
                             href='../../共享组件/forecast-method.css?v=8'))
# Keep the primary table and its historical uncertainty evidence together.
for old in soup.select('#neutral-interval-reading'):
    old.decompose()
relative = '../05_满分升级/16_预测区间时序核验'
coverage = PAGE.parent / relative / '逐届覆盖与宽度.csv'
with coverage.open(encoding='utf-8-sig', newline='') as file:
    rows = [row for row in csv.DictReader(file) if row['模型'] == '历史加权基线']
assert len(rows) == 16
body_rows = ''.join(
    f"<tr><td>{r['评估届次']}</td><td>{r['区间方法']}</td><td>{r['校准届次']}</td>"
    f"<td>{r['评估分组']}</td><td>{r['覆盖队数']}/{r['评分队数']}（{float(r['覆盖率']):.1%}）</td>"
    f"<td>{float(r['平均宽度']):.2f}</td></tr>"
    for r in rows
)
reading = f"""
<section id="neutral-interval-reading" aria-labelledby="neutral-interval-title">
<h3 id="neutral-interval-title">从主榜到回测，再看区间覆盖</h3>
<p>上方 2028 主榜采用历史加权中性基准，条件总池为 1120 个奖牌槽。先用同口径留出回测核对点预测误差，再看同一类基准的历史区间是否罩住实际结果。</p>
<p><a href="#project-model-audit">查看同口径逐折点预测误差</a> · <a href="{relative}/index.html">查看区间验证与逐队结果</a></p>
<p>目标覆盖率为 80%。以 2012、2016 年误差校准后，巴黎 2024 全体覆盖率由统一半宽的 <strong>75.9%</strong> 变为分组的 <strong>75.5%</strong>。预测至少 5 槽组从 <strong>32.6%</strong> 升到 <strong>72.1%</strong>，平均宽度从 3.72 槽增至 13.64 槽。</p>
<details><summary>展开逐届覆盖率与平均宽度</summary>
<div style="overflow-x:auto" tabindex="0" role="region" aria-label="逐届区间覆盖表">
<table><caption>历史加权中性基准 · 逐届留出区间 · 平均宽度单位为槽</caption>
<thead><tr><th scope="col">评估届次</th><th scope="col">区间方法</th><th scope="col">校准届次</th><th scope="col">评分组</th><th scope="col">覆盖</th><th scope="col">平均宽度</th></tr></thead>
<tbody>{body_rows}</tbody></table></div></details>
<p>2028 主榜当前报告条件点值。历史覆盖是样本外诊断，2028 区间还需单独冻结校准规则和逐队上下限。赛后用同一奖牌槽定义和预先固定的代表团评分池，分别报告全体与预测至少 5 槽组的覆盖率、平均宽度及点预测 MAE。</p>
<p><a href="{relative}/逐届覆盖与宽度.csv" download>下载覆盖率数据</a> · <a href="{relative}/逐队区间与覆盖.csv" download>下载逐队区间</a></p>
</section>
"""
soup.select_one('#project-reading-policy').append(BeautifulSoup(reading, 'html.parser'))
validation = soup.find(id='验证')
for item, (key, caption) in zip(validation.select('.m-figures > *'), (
    ('scatter', '历史基线回测 · 实际获奖至少 2 枚的代表团 · 虚线表示预测等于实际'),
    ('interval', '历史基线情景 · 蓝点为 2028 点估计，横线为 80% 参考区间'),
)):
    figure = soup.new_tag('figure', attrs={'class': 'method-validation-figure'})
    for theme in ('light', 'dark'):
        figure.append(soup.new_tag('img', src=f'核心图表/validation-{key}-{theme}.png',
                                   alt=caption, attrs={'class': f'validation-{theme}'}))
    label = soup.new_tag('figcaption')
    label.string = caption
    figure.append(label)
    item.replace_with(figure)
# Inherit the task entrance particle rules and motion curve at build time.
entry = BeautifulSoup((PAGE.parent.parent/'index.html').read_text(encoding='utf8'), 'html.parser')
entry_css = entry.select_one('#olympic-editorial-style').get_text()
entry_js = entry.select_one('#olympic-editorial-script').get_text()
for old in soup.select('#forecast-entry-motion-style, #forecast-entry-motion'):
    old.decompose()
motion = soup.new_tag('style', id='forecast-entry-motion-style')
motion.string = '\n'.join(re.findall(
    r'(?m)^(?:\.ed-particles?[^{}]*\{[^{}]*\}|@keyframes ed-fall[^\n]*)', entry_css
)) + """
@media(max-width:800px){.ed-particle:nth-child(n+13){display:none}.ed-particles{opacity:.46}}
@media(prefers-reduced-motion:reduce){.ed-particles{display:none!important}}
@media(prefers-reduced-motion:no-preference){
  .forecast-method-page .m-hero > :is(.m-eyebrow,h1,.m-lead,.method-jumps){
    animation:forecast-entry-in .7s cubic-bezier(.22,1,.36,1) both;
  }
}
@keyframes forecast-entry-in{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
"""
soup.head.append(motion)
script = soup.new_tag('script', id='forecast-entry-motion')
particles = entry_js[entry_js.index('const colors='):entry_js.index('for(const hero of document.querySelectorAll')]
script.string = "(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;"+particles+"})();"
soup.body.append(script)
PAGE.write_text(str(soup), encoding='utf8')
