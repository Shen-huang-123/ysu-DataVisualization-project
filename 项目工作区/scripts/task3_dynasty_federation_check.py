from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT/'交付文件/任务三_专题深挖'
DATA = TASK/'S3_冠军的保质期/11_历史来源敏感性'
sources = [
    ("Cycling｜Cycling Men's Road Race, Individual", "男子公路自行车个人公路赛", 2012, "KAZ", "UCI",
     "https://www.uci.org/article/a-guide-to-cycling-at-rio-2016-178106/7ncYQCIDFKRimUbXzBA6Fy"),
    ("Cycling｜Cycling Men's Road Race, Individual", "男子公路自行车个人公路赛", 2016, "BEL", "UCI",
     "https://www.uci.org/article/all-roads-lead-to-gold-for-rio-s-cycling-olympic-champions-178234/mgwtKpWGa1InFLIvkdNiZ"),
]
for year in (2008, 2012, 2016):
    sources.append(("Basketball｜Basketball Men's Basketball", "男子篮球", year, "USA", "FIBA",
                    "https://www.fiba.basketball/en/news/olympics-2016-news-usa-beat-serbia-to-take-third-gold-medal-in-a-row"))
for year, noc, link in (
    (2008, 'CHN', 'https://fie.org/news/1404-paris-2024-fencing-ones-to-watch-men-s-individual-sabre'),
    (2012, 'HUN', 'https://fie.org/news/1336-aron-szilagyi-hun-approved-as-election-candidate-to-ioc-athletes-commission'),
    (2016, 'HUN', 'https://fie.org/news/1336-aron-szilagyi-hun-approved-as-election-candidate-to-ioc-athletes-commission'),
):
    sources.append(("Fencing｜Fencing Men's Sabre, Individual", '男子佩剑个人赛', year, noc, 'FIE', link))
verified = pd.DataFrame(sources, columns=['event_key','小项','Year','金牌代表团','来源机构','来源链接'])
mapping = pd.read_csv(DATA/'555项与S3精确映射.csv')
keys = set(verified.event_key)
flagged = mapping[mapping.event_key.isin(keys)]
proof = flagged.merge(verified, on=['event_key','Year'], validate='one_to_one')
assert len(proof) == len(flagged) == len(verified)
assert proof.原金牌.eq(proof.金牌代表团).all() and proof.替代金牌.eq(proof.金牌代表团).all()
deltas = pd.read_csv(DATA/'逐小项前后段变化.csv')
base = deltas[deltas.方案.eq('剔除涉及未决项的完整小项队列')]
fixed = deltas[deltas.方案.eq('原代理固定队列')]
added = fixed[fixed.event_key.isin(keys)]
assert len(added)==3 and not keys.intersection(base.event_key)
def score(label, rows):
    delta = (rows.后段卫冕率-rows.早段卫冕率).to_numpy()
    samples = np.random.default_rng(42).choice(delta, size=(10000,len(delta)),replace=True)
    lo, hi = np.quantile(samples.mean(axis=1), [.025,.975])*100
    return label,len(rows),len(rows)*14,delta.mean()*100,lo,hi
cols=['方案','小项数','转移数','后减前百分点','区间下限','区间上限']
summary = pd.DataFrame([score('原保守排除',base),
                        score('联会核实后恢复',pd.concat([base,added]).sort_values('event_key'))],columns=cols)
prior=pd.read_csv(DATA/'固定队列三方案复算.csv').iloc[2]
assert np.allclose(summary.iloc[0,3:].astype(float),prior[cols[3:]].astype(float))
verified.to_csv(DATA/'联会核验逐届证据.csv',index=False,encoding='utf-8-sig')
summary.to_csv(DATA/'联会核验恢复队列.csv',index=False,encoding='utf-8-sig')
print(summary.to_string(index=False))

start, end = '<!-- S7_FEDERATION_START -->', '<!-- S7_FEDERATION_END -->'
outcome = summary.iloc[1]
section = f"""
{start}
### 三条系列获联会赛果支持后，区间是否跨零？

优先复核待核届次较少且小项身份明确的三条系列。UCI 确认男子公路自行车个人公路赛 2012 年为哈萨克斯坦、2016 年为比利时。FIBA 确认男子篮球 2008、2012、2016 年均为美国。FIE 确认男子佩剑个人赛 2008 年为中国、2012 和 2016 年为匈牙利。八笔金牌归属与原代理和二次来源一致。三条系列的待核届次均有覆盖，因此在新增敏感性情景中恢复其完整 1960—2016 序列。

沿用早段 1964—1976、后段 1996—2016 以及按小项成组重抽样 10,000 次的规则。原 50 项、700 次转移为 -7.33 个百分点，95% 区间 [-16.17, +1.50]。恢复到 {outcome['小项数']} 项、{outcome['转移数']} 次转移后为 {outcome['后减前百分点']:+.2f} 个百分点，95% 区间 [{outcome['区间下限']:+.2f}, {outcome['区间上限']:+.2f}]，仍跨零。其余 60 条被排除的系列继续沿用原筛选。联会核验覆盖这八笔记录，其他届次仍按历史代理处理。

[下载联会逐届证据](S3_冠军的保质期/11_历史来源敏感性/联会核验逐届证据.csv) · [下载恢复前后结果](S3_冠军的保质期/11_历史来源敏感性/联会核验恢复队列.csv)

{end}
"""
report = TASK/'三篇旗舰专题_研究闭环.md'
text = report.read_text(encoding='utf-8')
if start in text:
    left, rest = text.split(start,1)
    _, right = rest.split(end,1)
    text = left.rstrip()+'\n\n'+section.strip()+'\n'+right
else:
    # Keep the follow-up in the dynasty chapter that contains the equal-size check.
    marker = '[下载固定113项等量抽样结果]'
    position = text.find(marker)
    if position < 0:
        position = text.find('随机抽 50 项，和实际保留的 50 项相比怎样？')
    assert position >= 0
    cut = text.find('\n## ',position)
    if cut < 0:
        cut = len(text)
    text = text[:cut].rstrip()+'\n\n'+section.strip()+'\n'+text[cut:]
report.write_text(text,encoding='utf-8')
