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
  <title>三项交付复核｜数说奥运</title>
  <script>
    try {
      const saved = localStorage.getItem('xz-theme');
      document.documentElement.classList.toggle('xz-dark-preload',
        saved ? saved === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches);
    } catch {}
  </script>
  <link rel="stylesheet" href="../共享组件/unified-tables.css">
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
    body { margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.75 "Microsoft YaHei", system-ui, sans-serif; }
    .frame { width: min(100% - 2 * clamp(18px, 6vw, 90px), 1100px); margin-inline: auto; }
    .topbar { border-bottom: 1px solid var(--rule); }
    .topbar .frame, footer .frame { display: flex; align-items: center; justify-content: space-between; gap: .6rem 1.5rem; flex-wrap: wrap; }
    a { color: var(--accent); text-underline-offset: .24em; }
    a:hover { color: var(--ink); }
    a:focus-visible, button:focus-visible, .review-table:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    .topbar a, .topbar button, footer a { display: inline-flex; align-items: center; min-height: 44px; }
    .topbar button { border: 0; padding: 0 .3rem; color: var(--muted); background: transparent; font: inherit; cursor: pointer; }
    .intro { padding-block: clamp(2.8rem, 7vw, 6rem) clamp(1.8rem, 4vw, 3.25rem); }
    .intro p { margin: 0 0 .6rem; color: var(--muted); font-size: .9rem; }
    h1 { margin: 0; font: 700 clamp(2.3rem, 7vw, 4.6rem)/1.08 "Microsoft YaHei", system-ui, sans-serif; }
    .outline { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-block: 1px solid var(--rule); }
    .outline a { padding: .85rem .6rem .85rem 0; text-decoration-thickness: 1px; }
    section { padding-block: clamp(1.8rem, 5vw, 3.6rem); scroll-margin-top: 1rem; border-bottom: 1px solid var(--rule); }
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
    @media print {
      .topbar, .outline, footer { display: none; }
      .frame { width: 100%; }
      .intro, section { padding-block: .75rem; }
      tr { break-inside: avoid; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="frame">
      <a href="00_先看这里.html">← 返回提交材料</a>
      <button type="button" id="theme" aria-pressed="false">深色模式</button>
    </div>
  </header>
  <main class="frame">
    <header class="intro"><p>数说奥运 · 最终提交材料</p><h1>三项交付复核</h1></header>
    <nav class="outline" aria-label="复核目录">@@OUTLINE@@</nav>
    @@CONTENT@@
  </main>
  <footer><div class="frame"><span>燕山大学 · 晓组织</span><a href="三项交付复核.md">打开 Markdown 原文 ↗</a></div></footer>
  <script defer src="../共享组件/table-interactions.js"></script>
  <script>
    const theme = document.getElementById('theme');
    const root = document.documentElement;
    const applyTheme = dark => {
      root.classList.toggle('xz-dark-preload', dark);
      theme.setAttribute('aria-pressed', String(dark));
      theme.textContent = dark ? '切换浅色' : '切换深色';
    };
    applyTheme(root.classList.contains('xz-dark-preload'));
    theme.addEventListener('click', () => {
      const dark = !root.classList.contains('xz-dark-preload');
      applyTheme(dark);
      try { localStorage.setItem('xz-theme', dark ? 'dark' : 'light'); } catch {}
    });
  </script>
</body>
</html>
"""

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

    return TEMPLATE.replace('@@OUTLINE@@', ''.join(outline)).replace('@@CONTENT@@', str(page).strip())


if __name__ == '__main__':
    review = Path(__file__).resolve().parents[2] / '交付文件/最终提交材料/三项交付复核'
    review.with_suffix('.html').write_text(render_review(review.with_suffix('.md').read_text(encoding='utf-8')),
                                           encoding='utf-8')
