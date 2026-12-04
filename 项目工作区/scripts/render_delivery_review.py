"""Render the submission review from the same Markdown as the audit output."""
from pathlib import Path

from bs4 import BeautifulSoup
import markdown

SECTIONS = (
    ('data-check', '赛题 2.4 数据检查'),
    ('forecast-version', '当前预测版本'),
    ('evidence-boundary', '统计边界复核'),
)

TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>@@TITLE@@｜数说奥运</title>
  <script>
    try {
      const saved = localStorage.getItem('xz-theme');
      document.documentElement.classList.toggle('xz-dark-preload',
        saved ? saved === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches);
    } catch {}
  </script>
  <link rel="stylesheet" href="@@DELIVERY@@共享组件/integrated-nav.css?v=9">
  <style>
    :root {
      color-scheme: light;
      --paper: #f5f1e8;
      --ink: #172b34;
      --muted: #50676d;
      --rule: #a9b2ae;
      --accent: #765925;
    }
    :root.xz-dark-preload {
      color-scheme: dark;
      --paper: #0b1d24;
      --ink: #eaf2ee;
      --muted: #b1c1bf;
      --rule: #4e6266;
      --accent: #e3c98e;
    }
    * { box-sizing: border-box; }
    body { margin: 0; padding-top: 78px; background: var(--paper); color: var(--ink); font: 16px/1.75 "Microsoft YaHei", system-ui, sans-serif; }
    .frame { width: min(100% - 2 * clamp(18px, 6vw, 90px), 1100px); margin-inline: auto; }
    #xz-nav { position: fixed; z-index: 21; display: flex; align-items: center; justify-content: space-between; }
    #xz-nav .xz-links { display: flex; align-items: center; white-space: nowrap; }
    #xz-nav button { cursor: pointer; }
    .nav-surface { position: fixed; inset: 0 0 auto; height: 78px; z-index: 20; background: var(--paper); }
    #xz-progress {
      position: fixed; inset: 77px 0 auto; z-index: 22; height: 2px;
      background: linear-gradient(90deg,#5489a1 20%,#bea576 20% 40%,#c4c8c0 40% 60%,#709e8e 60% 80%,#b76f78 80%);
      transform: scaleX(0); transform-origin: left; pointer-events: none;
    }
    #xz-menu { position: fixed; inset: 78px clamp(20px,4vw,70px) auto auto; z-index: 23; isolation: isolate; }
    #xz-menu::before { content: ""; position: absolute; inset: 0; z-index: -1; background: var(--paper); border: 1px solid var(--rule); }
    #xz-menu[hidden] { display: none; }
    body:has(>#review-top) #xz-menu::before { content: none; }
    body:has(>#review-top) #xz-menu a { text-decoration: none; }
    @media (max-width: 860px) { #xz-nav .xz-links > a { display: none; } }
    footer .frame { display: flex; align-items: center; justify-content: space-between; gap: .6rem 1.5rem; flex-wrap: wrap; }
    a { color: var(--accent); text-underline-offset: .24em; }
    a:hover { color: var(--ink); }
    a:focus-visible, button:focus-visible, .review-table:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    footer a { display: inline-flex; align-items: center; min-height: 44px; }
    .back { display: inline-flex; margin-bottom: 1rem; font-size: .9rem; }
    #review-top { scroll-margin-top: 78px; }
    .intro { padding-block: clamp(2.8rem, 7vw, 6rem) clamp(1.8rem, 4vw, 3.25rem); }
    .intro p { margin: 0 0 .6rem; color: var(--muted); font-size: .9rem; }
    h1 { margin: 0; font: 700 clamp(2.3rem, 7vw, 4.6rem)/1.08 "Microsoft YaHei", system-ui, sans-serif; }
    .outline { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-block: 1px solid var(--rule); }
    .outline a { padding: .85rem .6rem .85rem 0; text-decoration-thickness: 1px; }
    section { padding-block: clamp(1.8rem, 5vw, 3.6rem); scroll-margin-top: 5.5rem; border-bottom: 1px solid var(--rule); }
    h2 { margin: 0 0 .7rem; font-size: clamp(1.5rem, 3vw, 2.1rem); line-height: 1.25; }
    section > p { max-width: 75ch; margin-block: .9rem; }
    section > p:has(a) { display: flex; flex-wrap: wrap; gap: .35rem .65rem; }
    .review-table { overflow-x: auto; margin-block: 1.1rem; }
    .review-table th[scope=row] { width: 12rem; }
    .review-table td, .review-table th { overflow-wrap: anywhere; }
    code { color: var(--muted); overflow-wrap: anywhere; }
    footer .frame { color: var(--muted); font-size: .85rem; padding-block: .75rem; }
    @media (max-width: 560px) {
      .outline { grid-template-columns: 1fr; }
      .outline a + a { border-top: 1px solid var(--ut-line); }
      .review-table th[scope=row] { width: 6rem; }
    }
    .protocol { max-width: 52rem; padding-block: clamp(2rem, 5vw, 4.5rem); }
    .protocol h1 { font-size: clamp(1.7rem, 4vw, 2.8rem); line-height: 1.25; margin: 1.5rem 0; }
    .protocol p { overflow-wrap: anywhere; }
    .protocol .protocol-links { display: flex; flex-wrap: wrap; gap: .6rem 1.4rem; }
    .protocol .back { display: block; margin-bottom: 0; }
    .protocol .back, .protocol-links { border-block: 1px solid var(--rule); padding-block: .8rem; }
    @media print {
      #xz-nav, #xz-menu, #xz-progress, .nav-surface, .outline, footer { display: none; }
      body { padding-top: 0; }
      .frame { width: 100%; }
      .intro, section { padding-block: .75rem; }
      tr { break-inside: avoid; }
    }
  </style>
</head>
<body>
  <div class="nav-surface" aria-hidden="true"></div>
  <nav aria-label="作品导航" id="xz-nav">
    <a class="xz-brand" href="@@DELIVERY@@../index.html"><span class="xz-mark">晓</span><span>奥运数据观察</span></a>
    <div class="xz-links">
      <a href="@@DELIVERY@@任务一_数据体检/index.html">01 数据体检</a>
      <a href="@@DELIVERY@@任务二_百年全景/05_交互总览/index.html">02 百年全景</a>
      <a href="@@DELIVERY@@任务三_专题深挖/统一中文入口/index.html">03 专题深挖</a>
      <a href="@@DELIVERY@@任务四_开放创作/index.html">04 洛杉矶2028</a>
      <button type="button" id="xz-theme" aria-label="切换深色模式" aria-pressed="false">☾</button>
      <button type="button" id="xz-menu-button" aria-controls="xz-menu" aria-expanded="false">目录 ☰</button>
    </div>
  </nav>
  <div id="xz-progress" aria-hidden="true"></div>
  <aside id="xz-menu" aria-label="探索全部作品" hidden></aside>
  @@DOCUMENT@@
  <script defer src="@@DELIVERY@@共享组件/integrated-nav.js?v=5"></script>
  <script defer src="@@DELIVERY@@共享组件/table-interactions.js"></script>
  <script>
    const theme = document.getElementById('xz-theme');
    const root = document.documentElement;
    const applyTheme = dark => {
      root.classList.toggle('xz-dark-preload', dark);
      theme.setAttribute('aria-pressed', String(dark));
      document.body.classList.toggle('xz-dark', dark);
      theme.textContent = dark ? '☀' : '☾';
      theme.setAttribute('aria-label', dark ? '切换浅色模式' : '切换深色模式');
    };
    applyTheme(root.classList.contains('xz-dark-preload'));
    theme.addEventListener('click', () => {
      const dark = !root.classList.contains('xz-dark-preload');
      applyTheme(dark);
      try { localStorage.setItem('xz-theme', dark ? 'dark' : 'light'); } catch {}
    });
    const menu = document.getElementById('xz-menu');
    const menuButton = document.getElementById('xz-menu-button');
    const showMenu = open => {
      menu.hidden = !open;
      menuButton.setAttribute('aria-expanded', String(open));
    };
    menuButton.addEventListener('click', () => showMenu(menu.hidden));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !menu.hidden) {
        showMenu(false);
        menuButton.focus();
      }
    });
    document.addEventListener('click', event => {
      if (!menu.hidden && !menu.contains(event.target) && !menuButton.contains(event.target)) showMenu(false);
    });
    const progress = document.getElementById('xz-progress');
    const updateProgress = () => {
      const distance = root.scrollHeight - innerHeight;
      progress.style.transform = 'scaleX(' + (distance > 0 ? scrollY / distance : 0) + ')';
    };
    addEventListener('scroll', updateProgress, {passive: true});
    addEventListener('resize', updateProgress);
    updateProgress();
  </script>
</body>
</html>
"""

def render_document(title, content, delivery_path):
    return (TEMPLATE.replace('@@TITLE@@', title)
            .replace('@@DELIVERY@@', delivery_path)
            .replace('@@DOCUMENT@@', content.strip()))


def render_scoring_protocol(text):
    article = markdown.markdown(text)
    document = f'''<main class="frame protocol">
    <nav class="back"><a href="../../02_2028洛杉矶预测/index.html#neutral-interval-reading">← 返回中性主榜与区间</a></nav>
    <article>{article}</article>
    <footer class="protocol-links">
      <a href="2028中性主榜逐队区间.csv" download>下载逐队区间</a>
      <a href="冻结评分池.csv" download>下载冻结评分池</a>
      <a href="冻结清单.json" download>下载校验清单</a>
      <a href="赛后评分协议.md" download>下载 Markdown 原文</a>
    </footer>
  </main>'''
    return render_document('2028 中性主榜区间冻结与赛后评分协议', document, '../../../')


def render_review(text):
    page = BeautifulSoup(markdown.markdown(text, extensions=['tables']), 'html.parser')
    page.h1.decompose()
    outline = []
    for heading, (anchor, label) in zip(page.find_all('h2'), SECTIONS, strict=True):
        outline.append(f'<a href="#{anchor}">{label}</a>')
        section = page.new_tag('section', id=anchor, attrs={'aria-labelledby': f'{anchor}-title'})
        heading['id'] = f'{anchor}-title'
        siblings = list(heading.next_siblings)
        heading.wrap(section)
        for node in siblings:
            if getattr(node, 'name', None) == 'h2':
                break
            section.append(node.extract())

    for table, label in zip(page.find_all('table'), ('赛题六项核对', '巴黎回测区间覆盖率'), strict=True):
        table.wrap(page.new_tag('div', tabindex='0', role='region',
                                attrs={'aria-label': label, 'class': 'review-table'}))
        for head in table.select('thead th'):
            head['scope'] = 'col'
        for row_head in table.select('tbody tr > td:first-child'):
            row_head.name = 'th'
            row_head['scope'] = 'row'

    document = f'''  <main class="frame" id="review-top">
    <header class="intro"><a class="back" href="00_先看这里.html">← 返回提交材料</a><h1>三项交付复核</h1></header>
    <nav class="outline" aria-label="复核目录">{''.join(outline)}</nav>
    {str(page).strip()}
  </main>
  <footer><div class="frame"><span>燕山大学 · 晓组织</span><a href="#review-top">返回页首 ↑</a></div></footer>'''
    return render_document('三项交付复核', document, '../')


if __name__ == '__main__':
    delivery = Path(__file__).resolve().parents[2] / '交付文件'
    review = delivery / '最终提交材料/三项交付复核'
    review.with_suffix('.html').write_text(render_review(review.with_suffix('.md').read_text(encoding='utf-8')),
                                           encoding='utf-8')
    protocol = delivery / '任务四_开放创作/05_满分升级/18_中性主榜区间冻结/赛后评分协议.md'
    protocol.with_suffix('.html').write_text(render_scoring_protocol(protocol.read_text(encoding='utf-8')),
                                              encoding='utf-8')
