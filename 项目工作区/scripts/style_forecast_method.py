"""Apply the task-entry style after forecast page generation."""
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
                             href='../../共享组件/forecast-method.css?v=3'))
PAGE.write_text(str(soup), encoding='utf8')
