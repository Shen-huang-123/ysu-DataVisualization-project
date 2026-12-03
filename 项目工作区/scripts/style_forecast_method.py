"""Apply the task-entry style after forecast page generation."""
import csv
import re
import markdown
from pathlib import Path
from bs4 import BeautifulSoup
from task2_localization import NOC_ZH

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
frozen = '../05_满分升级/18_中性主榜区间冻结'
with (PAGE.parent/frozen/'2028中性主榜逐队区间.csv').open(encoding='utf-8-sig', newline='') as file:
    predictions = list(csv.DictReader(file))
frozen_rows = ''.join(
    f"<tr><td>{r['主阅读基准名次']}</td><td>{NOC_ZH[r['NOC']]}</td><td>{float(r['点估计']):.2f}</td>"
    f"<td>{float(r['下限']):.2f}–{float(r['上限']):.2f}</td></tr>"
    for r in predictions[:10]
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
<h3>2028 中性主榜 · 冻结逐队区间</h3>
<p>2026-11-30-v1 冻结了 {len(predictions)} 个代表团及其上下限。使用 2012、2016、2024 年同源留出误差，按赛前预测是否达到 5 槽分组。区间以 1120 槽的中性点估计为中心，名义覆盖目标为 80%，实际覆盖待赛后检验。</p>
<table><caption>前十代表团 · 点估计与区间单位均为奖牌槽</caption>
<thead><tr><th>名次</th><th>代表团</th><th>点估计</th><th>80% 目标区间</th></tr></thead><tbody>{frozen_rows}</tbody></table>
<p><a href="{frozen}/2028中性主榜逐队区间.csv" download>下载完整逐队区间</a> · <a href="{frozen}/冻结评分池.csv" download>下载评分池</a> · <a href="{frozen}/冻结清单.json" download>下载参数与校验清单</a> · <a href="{frozen}/赛后评分协议.html">阅读赛后评分协议</a></p>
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

protocol = PAGE.parent/frozen/'赛后评分协议.md'
article = markdown.markdown(protocol.read_text(encoding='utf8'))
protocol.with_suffix('.html').write_text(f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>2028 中性主榜区间冻结与赛后评分协议</title>
<style>
:root{{color-scheme:light dark;--paper:#f5f1e8;--ink:#18353b;--link:#245c63;--line:#bac6c1}}
@media(prefers-color-scheme:dark){{:root{{--paper:#0b1d24;--ink:#e5efec;--link:#e3c48c;--line:#485c65}}}}
body{{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.85 "Microsoft YaHei",system-ui,sans-serif}}
main{{max-width:52rem;margin:auto;padding:clamp(24px,6vw,72px) 24px}}
h1{{font-size:clamp(1.7rem,4vw,2.8rem);line-height:1.25;margin:1.5rem 0}}
p{{overflow-wrap:anywhere}} a{{color:var(--link);text-underline-offset:.22em}}
nav,footer{{padding-block:.8rem;border-block:1px solid var(--line)}}
footer{{display:flex;gap:.6rem 1.4rem;flex-wrap:wrap;margin-top:2rem}}
</style></head><body><main>
<nav><a href="../../02_2028洛杉矶预测/index.html#neutral-interval-reading">← 返回中性主榜与区间</a></nav>
<article>{article}</article>
<footer><a href="2028中性主榜逐队区间.csv" download>下载逐队区间</a>
<a href="冻结评分池.csv" download>下载冻结评分池</a>
<a href="冻结清单.json" download>下载校验清单</a>
<a href="赛后评分协议.md" download>下载 Markdown 原文</a></footer>
</main></body></html>
""", encoding='utf8')
