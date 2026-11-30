from pathlib import Path
from hashlib import sha256
import json, math, os, re
import numpy as np
import pandas as pd
import markdown

root = Path(__file__).resolve().parents[2]
delivery = root/'交付文件'
task1 = delivery/'任务一_数据体检'
task4 = delivery/'任务四_开放创作'
frozen = task4/'05_满分升级/18_中性主榜区间冻结'
dynasty = delivery/'任务三_专题深挖/S3_冠军的保质期/11_历史来源敏感性'
d = pd.read_csv(task1/'02_交付数据/归一数据_保留原始字段.csv.gz', low_memory=False)
m = d[d.is_medal]
medals = m.Medal.value_counts()
assert [int(medals[x]) for x in ('Gold','Silver','Bronze')] == [13002,12746,13070]
g = m.groupby(['Year','Event','Medal']).size()
single = m.groupby(['Year','Event']).Medal.nunique().eq(1).sum()
assert g.gt(1).sum()==5080 and single==34
assert not d.loc[d.Year.eq(1906),'include_main'].any()
assert d.loc[d.Year.eq(1956),'City'].nunique()==2
assert [d[d.Year.eq(y)].NOC.nunique() for y in (1980,1984)]==[80,140]
assert not d.query("Year==1980 and NOC=='USA'").shape[0]
assert not d.query("Year==1984 and NOC in ['URS','GDR']").shape[0]
comma = int(d.Sport.str.contains(',',regex=False).sum())
generic = int(d.event_status.eq('generic_or_context_required').sum())
identity = int(d.groupby('player_id').Name.nunique().gt(1).sum())
assert comma==89 and generic==8515 and identity==12883
official=pd.read_csv(task1/'02_交付数据/2024官方329小项奖牌表.csv')
gold=m.query("Year==2024 and Medal=='Gold'").NOC.value_counts()
assert gold['USA']==131 and gold['NED']==67
official_gold = official.gold_country_code.value_counts()
assert len(official)==329 and official_gold['USA']==40 and official_gold['NED']==15
assert int(m.Year.eq(1906).sum())==458
assert m.query("Year==2024 and NOC=='EOR'").shape[0]==1
manifest=json.loads((frozen/'冻结清单.json').read_text(encoding='utf8'))
for key,value in manifest['sha256'].items():
    assert sha256((root/key).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==value,key
board=pd.read_csv(frozen/'2028中性主榜逐队区间.csv')
pool=pd.read_csv(frozen/'冻结评分池.csv')
assert len(board)==212 and board[['NOC','组别']].equals(pool) and math.isclose(board['点估计'].sum(),1120)
t=pd.read_csv(dynasty/'逐小项前后段变化.csv')
part=t[t.方案.eq('剔除涉及未决项的完整小项队列')]
reinstated=pd.read_csv(dynasty/'联会核验逐届证据.csv')
added=t[t.方案.eq('原代理固定队列') & t.event_key.isin(reinstated.event_key)]
s=pd.concat([part,added]).sort_values('event_key')
delta=(s.后段卫冕率-s.早段卫冕率).to_numpy()
assert len(delta)==53
def estimate(values):
    sample=np.random.default_rng(42).choice(values,size=(10000,len(values)),replace=True)
    return np.r_[values.mean(),np.quantile(sample.mean(axis=1),[.025,.975])]*100
point,lo,hi=estimate(delta)
loo=np.array([estimate(np.delete(delta,i)) for i in range(len(delta))])
cal=pd.read_csv(frozen/'校准残差.csv')
target=cal[cal.Year.eq(2024)]
coverage=[]
for years in ([2012],[2016],[2012,2016]):
    prior=cal[cal.Year.isin(years)]
    covers=[]
    for group,team in target.groupby('组别'):
        errors=prior.loc[prior.组别.eq(group),'绝对残差'].sort_values()
        half=errors.iloc[math.ceil(.8*(len(errors)+1))-1]
        covers.append(team.assign(hit=team['绝对残差'].le(half)))
    actual=pd.concat(covers)
    high=actual[actual['组别'].eq('至少5槽')]
    coverage.append(f"| {'、'.join(map(str,years))} | {int(actual.hit.sum())}/{len(actual)}（{actual.hit.mean():.1%}） | {int(high.hit.sum())}/{len(high)}（{high.hit.mean():.1%}） |")
out=delivery/'最终提交材料'
text=f"""# 提交前复核 · 赛题 2.4、预测版本与证据边界

## 任务一 · 六项逐条核对

| 要求 | 处理与复核结果 |
| --- | --- |
| Q1 奖牌双口径 | 运动员获奖记录共 {len(m):,} 行。巴黎美国 131 条金牌行、荷兰 67 条，与官方小项口径的 40 金、15 金分开；官方逐项表单列，共 {len(official):,} 行。 |
| Q2 体育大类漂移 | 保留 Sport 原字段，按归一映射与解析状态统计，核出 {comma} 条逗号拼接记录。 |
| Q3 小项泛化 | 归一表标记 {generic:,} 条语境依赖记录，按运动大类与性别分析；6072 是旧的严格词表计数。巴黎小项使用独立逐项表。 |
| Q4 姓名与 ID | {identity:,} 个编号对应多个姓名；姓名和编号警报只用于定位复核候选，个体历史排行不按原始姓名直接发布。 |
| Q5 特殊历史记录 | 1906 的 458 条获奖行保留在原始行，排除在主分析外；1956 保留墨尔本与斯德哥尔摩并合计一届。按原 NOC 区分历史政体、AIN 与 EOR。2024 EOR 仅一条原始获奖记录，保留其来源姓名并按代表团统计。1980 与 1984 的参赛代码数分别为 80 与 140，核对了相应缺席。 |
| Q6 团体与并列 | 按年、小项、奖牌色核出 {g.gt(1).sum():,} 个多行组，按年、小项核出 {single} 个只出现一种奖牌色的小项。保留原行，历史小项去重只作代理；金银铜行数分别为 13,002、12,746、13,070。 |

[任务一说明书](../任务一_数据体检/01_报告与说明/01_数据质量与口径说明书.html) · [问题影响账本](../任务一_数据体检/05_数据问题影响账本/数据问题影响账本.html)

## 当前预测版本

2026-11-30-v1 使用同一份 212 队中性主榜，1120 槽为条件总池。已核验冻结清单中的哈希，以及逐队上下限与评分池的队伍、分组一致。旧榜、项目级集成和旧区间在历史情景里阅读。

[现行主榜与冻结区间](../任务四_开放创作/02_2028洛杉矶预测/index.html#neutral-interval-reading) · [赛后评分协议](../任务四_开放创作/05_满分升级/18_中性主榜区间冻结/赛后评分协议.html)

## 统计边界复核

S7 的 53 项保守队列估计为 {point:+.2f} 个百分点，95% 区间 [{lo:+.2f}, {hi:+.2f}]。逐一移除其中任意一个小项再复算，点估计范围 [{loo[:,0].min():+.2f}, {loo[:,0].max():+.2f}]，{int((loo[:,2]>=0).sum())}/53 个区间上限达到零。复算沿用原时段及 10,000 次按小项成组重抽样。

巴黎回测只改变历史校准届次，巴黎点预测、评分池和分组阈值固定。下表是敏感性检查，冻结的 2028 区间继续沿用其既定规则。

| 巴黎回测校准届次 | 全体 | 预测至少 5 槽 |
| --- | --- | --- |
{chr(10).join(coverage)}

复算命令：`py 项目工作区/scripts/verify_delivery_boundaries.py`。
"""
(out/'三项交付复核.md').write_text(text,encoding='utf8')
html=markdown.markdown(text,extensions=['tables'])
(out/'三项交付复核.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>三项交付复核</title><style>html{color-scheme:light dark}body{margin:2rem auto;padding:0 1rem;max-width:68rem;font:16px/1.8 system-ui}th,td{text-align:left;padding:.55rem;border-bottom:1px solid #8998}table{border-collapse:collapse}</style><main>'+html+'</main></html>',encoding='utf8')

# Small explicit entry links survive regeneration by rerunning this check.
review = out/'三项交付复核.html'
forecast = task4/'02_2028洛杉矶预测/index.html'
links = [
    (root/'index.html', review, '提交前复核 · 赛题 2.4、预测版本与证据边界'),
    (out/'00_先看这里.html', review, '查看三项交付复核'),
    (task1/'index.html', review, '核对赛题 2.4 的六项验收'),
    (task4/'index.html', forecast, '现行 2028 中性主榜与冻结区间'),
    (task4/'01_交互式Dashboard/index.html', forecast, '现行 2028 中性主榜与冻结区间'),
]
start,end = '<!-- DELIVERY_REVIEW_START -->','<!-- DELIVERY_REVIEW_END -->'
for page,target,label in links:
    source = page.read_text(encoding='utf-8')
    source = re.sub(start+r'.*?'+end, '', source, flags=re.S)
    url = Path(os.path.relpath(target,page.parent)).as_posix()
    if target == forecast:
        url += '#neutral-interval-reading'
    link = f'{start}<p><a href="{url}">{label}</a></p>{end}'
    if target == forecast:
        at = source.index('</h2>', source.index('id="project-reading-policy"'))+len('</h2>')
    else:
        at = source.rfind('</main>')
        if at < 0:
            at = source.rfind('</body>')
    assert at >= 0
    page.write_text(source[:at]+link+source[at:],encoding='utf-8')
