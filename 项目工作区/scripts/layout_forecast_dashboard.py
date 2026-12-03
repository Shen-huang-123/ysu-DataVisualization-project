"""Render the four-part reading route in the prediction dashboard."""
from pathlib import Path
from bs4 import BeautifulSoup

TASK = Path(__file__).resolve().parents[2] / '交付文件/任务四_开放创作'
DASHBOARD = TASK / '01_交互式Dashboard/index.html'
METHOD = TASK / '02_2028洛杉矶预测/index.html'
FROZEN = '../05_满分升级/18_中性主榜区间冻结'
STAGES = (
    ('forecast-method', '方法'),
    ('forecast-assumptions', '假设'),
    ('forecast-uncertainty', '不确定性区间'),
    ('forecast-validation', '如何验证'),
)


def fragment(markup):
    return BeautifulSoup(markup, 'html.parser')


def layout_dashboard(page):
    reading_style = page.select_one('link[href*="forecast-reading.css"]')
    reading_style['href'] = '../../共享组件/forecast-reading.css?v=history-model-comparison'

    if not page.select_one('link[href*="unified-tables.css"]'):
        page.head.append(page.new_tag('link', rel='stylesheet', href='../../共享组件/unified-tables.css', id='unified-tables'))
    if not page.select_one('script[src*="table-interactions.js"]'):
        page.body.append(page.new_tag('script', src='../../共享组件/table-interactions.js', id='table-interactions', defer=''))

    archive = page.select_one('#legacy-scenarios')
    archive.select_one('.forecast-archive-note').string = (
        '下方为历史模型情景，用于比较新增运动等假设。区间沿用原版本，适用于对应历史情景。'
    )
    context = archive.select_one('.ip-context')
    kicker = context.find('small')
    if kicker:
        kicker.decompose()
    context.h2.string = '新增项目如何改变预测？'
    context.p.string = '切换情景，比较各代表团的奖牌总量点估计和旧版区间。'
    controls = archive.select_one('.控制')
    for control_id, label in (('情景', '预测情景'), ('数量', '显示队数'), ('搜索', '查找代表团')):
        control = controls.find(id=control_id)
        if control.parent.name != 'label':
            field = page.new_tag('label')
            caption = page.new_tag('span')
            control.wrap(field)
            field.insert(0, caption)
        control.parent.span.string = label
    archive.select_one('.卡组 > .卡:nth-child(2) small').string = '较巴黎增加'

    policy = page.select_one('#project-reading-policy')
    ranking = (policy.select_one('#forecast-method details') or policy.find('details', recursive=False)).extract()
    evidence = policy.find('aside')
    if evidence:
        evidence.extract()
    interval_source = fragment(METHOD.read_text(encoding='utf-8')).select_one('#neutral-interval-reading')
    coverage = interval_source.find('details').extract()
    frozen_title = interval_source.find_all('h3')[1]
    frozen_note = frozen_title.find_next_sibling('p').extract()
    interval_table = frozen_title.find_next_sibling('table').extract()
    policy.clear()

    def stage(index, question, body):
        anchor, label = STAGES[index]
        section = fragment(f'<section class="dashboard-stage" id="{anchor}" aria-labelledby="{anchor}-title"><h2 id="{anchor}-title">{label}</h2><p class="dashboard-stage-question">{question}</p>{body}</section>').section
        policy.append(section)
        return section

    links = ''.join(f'<a href="#{anchor}">{label}</a>' for anchor, label in STAGES)
    policy.append(fragment(f'<nav class="dashboard-reading-nav" aria-label="预测阅读顺序">{links}</nav>'))
    page.select_one('header.photo-editorial-hero p').string = '从预测方法和比较条件出发，查看逐队区间，再核对历史回测与赛后评分。'

    method = stage(0, '怎样估算各代表团的奖牌总量？', '''
      <p>主榜采用同口径的历史加权中性基准，近期小项资料权重更高，并纳入近期趋势。项目级情景用随机森林与梯度提升重训结果作对照，按 55% 历史基准、45% 项目模型计算。两列使用同一个比较总池。</p>''')
    ranking['open'] = ''
    ranking.summary.string = '2028 前十代表团｜中性基准与 55/45 情景'
    if not ranking.select_one('.dashboard-table-scroll'):
        ranking.table.wrap(page.new_tag('div', attrs={'class': 'dashboard-table-scroll', 'role': 'region', 'aria-label': '前十代表团预测对照', 'tabindex': '0'}))
    method.append(ranking)

    stage(1, '在什么条件下比较？', '''
      <dl class="dashboard-assumptions">
        <div><dt>比较总池</dt><dd>固定为 1,120 个奖牌槽，实际授牌规模以赛后结果为准。</dd></div>
        <div><dt>主榜调整</dt><dd>主场、新增运动和参赛资格分别作为情景考察。主榜未加额外主场、排名或资格调整。</dd></div>
        <div><dt>历史资料</dt><dd>最近两次可用小项数据为 2016 和 2024。历史二次来源仍有 555 项待现行一手逐项认证。</dd></div>
      </dl>
      <p><a href="#legacy-scenarios">查看可切换的历史情景</a> · <a href="../02_2028洛杉矶预测/index.html">查完整方法与假设</a></p>''')

    interval = stage(2, '点估计之外，结果可能落在什么范围？', '')
    interval.append(frozen_note)
    window = page.new_tag('div', attrs={'class': 'dashboard-table-scroll', 'role': 'region', 'aria-label': '前十代表团冻结区间', 'tabindex': '0'})
    window.append(interval_table)
    interval.append(window)
    interval.append(fragment(f'<p><a href="{FROZEN}/2028中性主榜逐队区间.csv" download>下载完整逐队区间</a> · <a href="{FROZEN}/冻结清单.json" download>下载冻结清单</a></p>'))

    validation = stage(3, '历史回测怎么做，赛后怎么评分？', f'''
      <h3>点估计回测</h3>
      <p>巴黎 2024 小项二次来源留出中，中性基准和 55/45 情景的全体平均绝对误差分别为 <strong>1.872</strong> 和 <strong>1.900 槽/队</strong>。这次对照中基准误差更小，混合结果供情景比较。</p>
      <h3>区间覆盖</h3>
      <p>按之前届次误差分组后，巴黎回放全体覆盖率为 <strong>75.5%</strong>，预测至少 5 槽组为 <strong>72.1%</strong>，均低于 80% 目标。分组扩大了高预测量组的区间宽度。</p>
      <h3>2028 赛后评分</h3>
      <p>将冻结结果与同口径的实际小项结果逐队对照，核算点估计误差、排序表现和区间覆盖率。</p>
      <p><a href="{FROZEN}/赛后评分协议.html">阅读赛后评分协议</a> · <a href="{FROZEN}/冻结评分池.csv" download>下载冻结评分池</a></p>''')
    validation.find_all('h3')[2].insert_before(coverage)
    if evidence:
        for child in list(evidence.children):
            if getattr(child, 'name', None) != 'a':
                child.extract()
        validation.append(evidence)


if __name__ == '__main__':
    page = fragment(DASHBOARD.read_text(encoding='utf-8'))
    layout_dashboard(page)
    DASHBOARD.write_text(str(page), encoding='utf-8')
