from html import escape

import pandas as pd
from task2_localization import NOC_ZH


def signed(value):
    return f'{float(value):+.2f}'.replace('-', '−')


def comparison_figure(title, rows, low, high, caption):
    axis = (0-low)/(high-low)*100
    def pos(value):
        return (value-low)/(high-low)*100

    body = []
    for label, detail, value, bounds in rows:
        start, end = bounds if bounds else (min(0,value),max(0,value))
        interval = f' <span>［{signed(start)}，{signed(end)}］</span>' if bounds else ''
        mark = (f'<span class="rc-range" style="--start:{pos(start):.3f}%;--end:{pos(end):.3f}%"></span>'
                f'<span class="rc-point" style="--point:{pos(value):.3f}%"></span>')
        crosses_zero = bounds is not None and start < 0 < end
        row_style = ' class="rc-crosses-zero"' if crosses_zero else ''
        status = ' <small>95% 区间跨零</small>' if crosses_zero else ''
        body.append(f'<li{row_style}><div class="rc-compare-label"><span>{escape(label)}{status}<small>{escape(detail)}</small></span>'
                    f'<strong>{signed(value)}{interval}</strong></div><div class="rc-track" aria-hidden="true">{mark}</div></li>')
    return (f'<figure class="rc-evidence"><figcaption>{escape(title)}</figcaption>'
            f'<div class="rc-scale"><span>{signed(low)}</span><span style="left:{axis:.3f}%">0</span>'
            f'<span>{signed(high)}</span></div><ul style="--zero:{axis:.3f}%">{"".join(body)}</ul>'
            f'<p class="rc-note">{escape(caption)}</p></figure>')


def flagship_figures(delivery):
    task = delivery/'任务三_专题深挖'
    spain_dir = task/'S2_口径的魔力/02_数据表'
    medals = pd.read_csv(spain_dir/'S2_西班牙金牌构成.csv')
    ranks = pd.read_csv(spain_dir/'S2_西班牙足球水球联合剔除.csv')
    rank_rows = ''.join(
        f'<li>{escape(case)}：小项榜第 {event}，获奖行榜第 {athlete}，相差 {abs(gap)} 位</li>'
        for case,event,athlete,gap,*_ in ranks.itertuples(index=False,name=None)
    )
    events = int(medals['小项金牌'].sum())
    records = int(medals['金牌记录'].sum())
    max_gold = max(events,records)
    rows = ''.join(
        f'<li><div class="rc-compare-label"><span>{label}</span><strong>{value} {unit}</strong></div>'
        f'<div class="rc-track" aria-hidden="true"><span class="rc-range" '
        f'style="--start:0%;--end:{value/max_gold*100:.2f}%"></span></div></li>'
        for label,value,unit in (('小项金牌',events,'枚'),('运动员金牌记录',records,'条')))
    spain = (f'<figure class="rc-evidence"><figcaption>西班牙 · 金牌计数与榜单名次</figcaption>'
             f'<ul>{rows}</ul><p>两榜均按金、银、铜排序。每种情景都对全部代表团重新排名。</p>'
             f'<ul>{rank_rows}</ul>'
             '<p class="rc-note">巴黎 2024。小项按奖牌结果计，运动员记录按获奖成员计；记录增量与重排名次分别计算。</p></figure>')

    matched = pd.read_csv(delivery/'任务二_百年全景/02_数据表/B_匹配DID逐案例.csv').query("Year == 2016 and NOC == 'BRA'").iloc[0]
    host = pd.read_csv(task/'S1_东道主效应/01_来源与口径敏感性/三方案逐主办案例.csv').query("host_year == 2016 and host_NOC == 'BRA'")
    host_rows = [('主办届较前届','获奖运动员行 · 与自身前届比',matched.change_pp,None),
                 ('五队匹配差分','获奖运动员行 · 扣除五队同期变化',matched.did_pp,None)]
    fixed = pd.read_csv(task/'S1_东道主效应/01_来源与口径敏感性/巴西固定比较队三组核验.csv')
    host_rows.append(('固定同五队的匹配差分','历史小项奖牌原代理 · 扣除同五队同期变化',fixed.iloc[1]['差值百分点'],None))
    host_rows.extend((label,'历史小项奖牌代理 · 与合成队比',value,None)
                     for label,value in zip(host['方案'],host.gap_pp))
    brazil = comparison_figure('巴西 2016 · 获奖份额差值（百分点）',host_rows,-1.4,.4,
                              '比较里约 2016 与伦敦 2012，合成对照各行显示 2016 主办届差值。两行五队匹配只换计量单位。再把历史小项原代理的五队差分换成合成对照，比较组、权重及估计量随之变化。排除 1906。')

    cohort = pd.read_csv(task/'S3_冠军的保质期/11_历史来源敏感性/固定队列三方案复算.csv').set_index('方案')
    samples = [('原代理固定队列','原代理'),('二次来源替换_同113项','二次来源替换'),
               ('剔除涉及未决项的完整小项队列','排除涉及未决记录的系列')]
    dynasty_rows = []
    for key,label in samples:
        row = cohort.loc[key]
        dynasty_rows.append((label,f'{int(row["小项数"])} 个小项 · {int(row["转移数"]):,} 次控制权转移',
                             row['后减前百分点'],(row['区间下限'],row['区间上限'])))
    dynasty = comparison_figure('代表团卫冕率 · 后期减前期（百分点）',dynasty_rows,-18,3,
                               '比较 1964—1976 与 1996—2016，排除 1906。圆点为点估计，横线为按小项成组计算的 95% 区间。排除后的 50 项区间跨零；各项按历史同名小项代理跟踪。')
    return spain,brazil,dynasty


def medal_rank_figure(delivery):
    asset = 'S2_口径的魔力/02_数据表/S2_2024双口径完整排名.csv'
    data = pd.read_csv(delivery/'任务三_专题深挖'/asset)
    ranks = data.sort_values('official_rank').head(15)
    last_rank = int(max(ranks.official_rank.max(),ranks.row_rank.max()))
    left, right, lines = [], [], []
    for row in ranks.itertuples():
        name = escape(NOC_ZH[row.NOC])
        official, athlete = int(row.official_rank), int(row.row_rank)
        highlight = ' class="rank-spanish"' if row.NOC=='ESP' else ''
        left.append(f'<span{highlight} style="grid-row:{official}">{official} {name}</span>')
        right.append(f'<span{highlight} style="grid-row:{athlete}">{name} {athlete}</span>')
        lines.append((row.NOC=='ESP',
                      f'<line{highlight} x1="0" y1="{official-.5}" x2="100" y2="{athlete-.5}"/>'))
    paths = ''.join(line for _,line in sorted(lines,key=lambda item:item[0]))
    return (f'<figure id="s2-medal-ranks" class="rank-slope">'
            '<figcaption>巴黎 2024 · 换统计单位，奖牌榜如何重排？</figcaption>'
            '<div class="rank-head" aria-hidden="true"><span>官方小项口径</span><span>运动员记录行口径</span></div>'
            f'<div class="rank-plot" style="--rank-count:{last_rank}">'
            f'<div class="rank-labels" aria-label="官方小项口径名次">{"".join(left)}</div>'
            f'<svg viewBox="0 0 100 {last_rank}" preserveAspectRatio="none" aria-hidden="true">{paths}</svg>'
            f'<div class="rank-labels rank-right" aria-label="运动员记录行口径名次">{"".join(right)}</div></div>'
            '<p>取官方榜前 15 个代表团，右侧标出同一批代表团的实际名次。两榜均按金、银、铜排序，排除个人中立运动员。仅巴黎 2024，1906 不在范围内。</p>'
            f'<a href="{asset}">下载双口径完整排名 CSV</a></figure>')


def host_sensitivity_figure(delivery):
    source = ('S1_东道主效应/01_来源与口径敏感性/'
              '三方案共同案例摘要.csv')
    summary = pd.read_csv(delivery/'任务三_专题深挖'/source)
    rows = [
        (row['方案'],f'{int(row["共同主办案例数"])} 个共同案例',
         row['平均差值'],(row['区间下限'],row['区间上限']))
        for _,row in summary.iterrows()
    ]
    chart = comparison_figure(
        '15 个共同主办案例的平均差值（百分点）',rows,-1,6,
        '圆点为主办届减合成对照的平均值，横线为按主办案例重抽样的 95% 区间。三种情景的平均差值均为正，个别案例可为负。1948—2016 年，按历史小项奖牌代理计量，排除 1906。'
    )
    return chart.replace('<figure class="rc-evidence">',
                         '<figure class="rc-evidence" id="host-sensitivity-figure">',1).replace(
        '</figure>',f'<a href="{source}">下载三方案共同案例摘要 CSV</a></figure>',1)
