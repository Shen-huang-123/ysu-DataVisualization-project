from pathlib import Path
import re
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DELIVERY = ROOT/'交付文件'
TASK = DELIVERY/'任务三_专题深挖'
HOST = TASK/'S1_东道主效应'
SPORTS = TASK/'S2_口径的魔力/02_数据表'
DYNASTY = TASK/'S3_冠军的保质期/11_历史来源敏感性'


def host_comparison():
    groups = pd.read_csv(HOST/'host_comparison_groups.csv')
    eligible = groups.query("host_year == 2016 and host_NOC == 'BRA'")
    teams = ['BRA',*eligible.NOC.tolist()]
    assert len(teams)==len(set(teams))==6
    event_shares = []
    for year in (2012,2016):
        events = pd.read_csv(SPORTS/f'S2_{year}历史小项代理表.csv')
        slots = events.melt(id_vars=['Sport','Event'],value_vars=['Gold','Silver','Bronze'],value_name='NOC')
        slots['NOC'] = slots['NOC'].str.findall(r'[A-Z]{3}')
        slots = slots.explode('NOC').dropna(subset=['NOC']).drop_duplicates()
        counts = slots['NOC'].value_counts()
        event_shares.append(counts.reindex(teams,fill_value=0).mul(100/len(slots)))
    changes = event_shares[1]-event_shares[0]
    did = changes.iloc[0]-changes.iloc[1:].mean()

    source = DELIVERY/'任务二_百年全景/02_数据表/B_匹配DID逐案例.csv'
    rows = pd.read_csv(source).query("Year == 2016 and NOC == 'BRA'").iloc[0]
    assert np.isclose(eligible.change_pp.mean(),rows.comparison_mean_pp)
    variant = pd.read_csv(HOST/'01_来源与口径敏感性/三方案逐主办案例.csv')
    synthetic = variant.query("host_year == 2016 and host_NOC == 'BRA' and 方案 == '小项原代理'").iloc[0]
    assert np.isclose(synthetic.actual,event_shares[1].loc['BRA'])
    result = pd.DataFrame([
        ('获奖运动员行','2012—2016 五队匹配差分',rows.pre_share,rows.host_share,rows.change_pp,rows.comparison_mean_pp,rows.did_pp),
        ('历史小项原代理','2012—2016 五队匹配差分',event_shares[0].loc['BRA'],event_shares[1].loc['BRA'],changes.iloc[0],changes.iloc[1:].mean(),did),
        ('历史小项原代理','2016 主办届减合成对照',np.nan,synthetic.actual,np.nan,synthetic.synthetic,synthetic.gap_pp)
    ],columns=['统计单位','比较设计','巴西前届份额百分比','巴西主办届份额百分比','巴西份额变化百分点','参照值','差值百分点'])
    result.insert(6,'参照值定义',['五队平均同期变化（百分点）','五队平均同期变化（百分点）',
                                '合成代表团主办届份额（%）'])
    result.to_csv(HOST/'01_来源与口径敏感性/巴西固定比较队三组核验.csv',index=False,encoding='utf-8-sig')
    return result


def dynasty_comparison():
    source = pd.read_csv(DYNASTY/'逐小项前后段变化.csv')
    base = source.loc[source['方案'].eq('原代理固定队列')].set_index('event_key')['差值百分点']
    selected = source.loc[source['方案'].eq('原代理_与排除方案同子队列')].set_index('event_key')['差值百分点']
    assert (len(base),len(selected))==(113,50)
    assert np.allclose(base.loc[selected.index],selected)
    rng = np.random.default_rng(20261129)
    pool = base.to_numpy()
    n = len(selected)
    result = np.empty((5000,3))
    for i in range(len(result)):
        sample = rng.choice(pool,n,replace=False)
        low,high = np.quantile(rng.choice(sample,(1000,n),replace=True).mean(axis=1),[.025,.975])
        result[i] = sample.mean(),low,high
    draws = pd.DataFrame(result,columns=['点估计百分点','95%区间下限','95%区间上限'])
    draws.insert(0,'抽样序号',range(1,len(draws)+1))
    draws.to_csv(DYNASTY/'固定113项等量50项抽样.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
    return selected.mean(),draws



def markdown_table(headers,rows):
    return '\n'.join('| '+' | '.join(str(value) for value in row)+' |'
                     for row in (headers,tuple('---' for _ in headers),*rows))


def publish(host,actual,draws):
    def pp(value):
        return f'{value:+.2f}'.replace('-','−')
    sport = pd.read_csv(SPORTS/'S2_西班牙足球水球联合剔除.csv')
    s2 = markdown_table(tuple(sport.columns),list(sport.itertuples(index=False,name=None)))
    s1 = markdown_table(('统计单位','比较设计','巴西主办届份额','差值（百分点）'),[
        (row['统计单位'],row['比较设计'],f'{row["巴西主办届份额百分比"]:.2f}%',pp(row['差值百分点']))
        for _,row in host.iterrows()
    ])
    q_low,median,q_high=draws['点估计百分点'].quantile([.025,.5,.975])
    crosses=(draws['95%区间下限'].le(0)&draws['95%区间上限'].ge(0)).mean()
    median_width=(draws['95%区间上限']-draws['95%区间下限']).median()
    blocks = (
        ('football-water-polo','## 二、主场效应',f'''### 足球、水球一起剔除后，西班牙还差几位？

{s2}

四种情景均从两份数据同时剔除对应运动，再把所有仍有获奖记录的代表团按金、银、铜重排。联合剔除后，西班牙在小项榜第 22、运动员获奖行榜第 19，名次差为 3 位，与仅剔除足球时相同，两张榜的实际名次都有变化。这个结果来自联合重排，单项效应相加会得到不同读数。巴黎 2024，排除个人中立运动员，两榜计量单位分别为官方小项奖牌与获奖运动员行。

[下载四种情景复算表](S2_口径的魔力/02_数据表/S2_西班牙足球水球联合剔除.csv)'''),
        ('brazil-fixed-controls','## 三、冠军延续',f'''### 固定五队后，换统计单位会让巴西结果变号吗？

{s1}

固定里约 2016 与伦敦 2012、巴西及韩国、加拿大、西班牙、意大利、荷兰。先只换统计单位，五队匹配差分仍为正（{pp(host.iloc[0]['差值百分点'])} → {pp(host.iloc[1]['差值百分点'])}）。再固定历史小项原代理，把前后差分换成主办届减合成对照，读数变为 {pp(host.iloc[2]['差值百分点'])}。这一步改了比较对象、权重和估计量，现有对照只说明这套比较设计下读数变号，无法区分其中哪个环节单独导致变号，也用于限定因果解读。

[下载固定五队与合成对照核验表](S1_东道主效应/01_来源与口径敏感性/巴西固定比较队三组核验.csv)'''),
        ('dynasty-same-size','## 三篇如何串成一条研究线',f'''### 随机抽 50 项，和实际保留的 50 项相比怎样？

| 对照 | 结果 |
| --- | --- |
| 实际保留的 50 项 | {pp(actual)} 个百分点，原复算 95% 区间为［−16.17，+1.50］ |
| 随机抽取 50 项的点估计中位数 | {pp(median)} 个百分点 |
| 随机点估计的中间 95% 范围 | ［{pp(q_low)}，{pp(q_high)}］个百分点 |
| 随机样本内 95% 区间的中位宽度 | {median_width:.2f} 个百分点 |
| 随机样本内区间跨零的比例 | {crosses:.1%} |

从原代理固定 113 项中不放回抽 50 项，重复 5,000 次。每次再以小项为单位有放回重抽 1,000 次，计算样本内 95% 区间。比较早段 1964—1976 与后段 1996—2016 的代表团卫冕率。实际保留样本的降幅接近随机抽样中位数，且同样大小的随机样本经常跨零。这是固定 113 项内部的描述性参照，无法确认排除规则没有选择偏差。随机点估计的分布和单次样本的自助区间回答不同问题。

[下载 5,000 次抽样与区间](S3_冠军的保质期/11_历史来源敏感性/固定113项等量50项抽样.csv)'''),
    )
    report=TASK/'三篇旗舰专题_研究闭环.md'
    text=report.read_text(encoding='utf-8')
    for identifier,anchor,body in blocks:
        start,end=f'<!-- {identifier}:start -->',f'<!-- {identifier}:end -->'
        text=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\n\n','',text,flags=re.S)
        assert text.count(anchor)==1,anchor
        text=text.replace(anchor,f'{start}\n{body}\n{end}\n\n{anchor}',1)
    report.write_text(text,encoding='utf-8')


if __name__ == '__main__':
    subprocess.run([sys.executable,str(Path(__file__).with_name('s2_2024_official_leave_one_sport_out.py')),
                    '--joint-only'],check=True)
    host = host_comparison()
    actual,draws = dynasty_comparison()
    publish(host,actual,draws)
