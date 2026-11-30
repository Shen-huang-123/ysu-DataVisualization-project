from pathlib import Path
import pandas as pd
import numpy as np
from html import escape

root=Path(__file__).resolve().parents[2]
delivery=root/'交付文件'
out=delivery/'最终提交材料'
t3=delivery/'任务三_专题深挖'
t4=delivery/'任务四_开放创作'
dyn=t3/'S3_冠军的保质期/11_历史来源敏感性'
rules=[
 ("Cycling｜Cycling Men's Road Race, Individual","男子公路自行车个人公路赛","1996 年开放职业车手参赛","https://www.uci.org/article/cycling-at-the-olympic-games-an-ode-to-the-cultural-diversity-of-the-bicycle/e51X5qw3QcAJFIIf19JC7",True),
 ("Basketball｜Basketball Men's Basketball","男子篮球","1992 年起奥运会适用职业球员参赛的新规则","https://www.fiba.basketball/en/news/90-years-of-olympic-basketball-from-berlin-to-dream-team-to-the-top-of-the-world",True),
 ("Fencing｜Fencing Men's Sabre, Individual","男子佩剑个人赛","已找到里约规则说明；早段到后段的技术规则连续性仍待核","https://static.fie.org/uploads/10/50279-Sabre.pdf",False),
]
evidence=pd.read_csv(dyn/'联会核验逐届证据.csv')
ledger=pd.DataFrame(rules,columns=['event_key','小项','规则核验结果','规则来源','参赛资格存在已证实断点'])
ledger['联会确认的金牌届次']=ledger.event_key.map(evidence.groupby('event_key').Year.agg(lambda a:'、'.join(map(str,a))))
ledger.to_csv(dyn/'联会恢复系列规则核验.csv',index=False,encoding='utf-8-sig')
d=pd.read_csv(dyn/'逐小项前后段变化.csv')
fixed=d[d.方案.eq('原代理固定队列')]
base=d[d.方案.eq('剔除涉及未决项的完整小项队列')]
recovered=pd.concat([base,fixed[fixed.event_key.isin(ledger.event_key)]]).sort_values('event_key')
blocked=ledger.loc[ledger['参赛资格存在已证实断点'],'event_key']
def score(label,frame):
    delta=(frame.后段卫冕率-frame.早段卫冕率).to_numpy()
    samples=np.random.default_rng(42).choice(delta,size=(10000,len(delta)),replace=True)
    return label,len(delta),delta.mean()*100,*list(np.quantile(samples.mean(axis=1),[.025,.975])*100)
result=pd.DataFrame([score('固定队列',fixed),score('联会赛果恢复后',recovered),
                     score('从恢复队列暂排除两条已知资格断点系列',recovered[~recovered.event_key.isin(blocked)])],
                    columns=['情景','小项数','后减前百分点','95%下限','95%上限'])
assert result['小项数'].tolist()==[113,53,51]
result.to_csv(dyn/'已核规则断点敏感性.csv',index=False,encoding='utf-8-sig')
print(result.to_string(index=False))
coverage=pd.read_csv(t4/'05_满分升级/16_预测区间时序核验/逐届覆盖与宽度.csv')
coverage=coverage.query("模型=='历史加权基线' and 区间方法=='按预测量分组'")
coverage=coverage[~coverage.校准届次.eq('2012+2016+2020')]
spain=pd.read_csv(t3/'S2_口径的魔力/02_数据表/S2_西班牙足球水球联合剔除.csv').iloc[[0,-1]]
brazil=pd.read_csv(t3/'S1_东道主效应/01_来源与口径敏感性/巴西固定比较队三组核验.csv')
def table(headers,rows):
    return '<table><thead><tr>'+''.join(f'<th scope="col">{escape(str(x))}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{escape(str(x))}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
chapters = [('spain','西班牙排名'),('brazil','巴西对照'),('dynasty','冠军延续'),('coverage','预测覆盖')]
def panel(title,content,caption):
    anchor,label = chapters[len(panels)]
    if content.startswith('<table>'):
        content = f'<div class="table-scroll" role="region" tabindex="0" aria-label="{label}数据表">{content}</div>'
    return f'<section id="{anchor}"><p class="chapter-label">{label}</p><h2>{title}</h2>{content}<p class="caption">{caption}</p></section>'
panels=[]
panels.append(panel('换一种计数，西班牙名次就会重排',
 table(['巴黎 2024 情景','官方小项榜','运动员获奖记录榜'],
       spain[['情景','小项榜名次','获奖行榜名次']].itertuples(index=False,name=None)),
 '两榜均按金、银、铜排序。团体小项的多名获奖者分别计行。每次剔除后重排全部代表团。仅巴黎 2024。'))
panels.append(panel('巴西结果随比较设计变号',
 table(['计量单位','比较设计','参照值','差值（百分点）'],
       [(r['统计单位'],r['比较设计'],f"{r['参照值']:+.2f} {r['参照值定义']}",f"{r['差值百分点']:+.2f}") for _,r in brazil.iterrows()]),
 '2012—2016 五队匹配差分与 2016 主办届减合成对照回答不同问题。结果描述该参照设计下的差值。'))
bars=[]
for _,r in result.iterrows():
    lo,hi,value=(r[k] for k in ('95%下限','95%上限','后减前百分点'))
    x=lambda v:(v+20)/24*100
    bars.append(f'<li><strong>{r["小项数"]} 项 · {r["情景"]}</strong><span>{value:+.2f} [{lo:+.2f}, {hi:+.2f}]</span><div class="track" aria-hidden="true"><i style="left:{x(lo)}%;width:{x(hi)-x(lo)}%"></i><b style="left:{x(value)}%"></b></div></li>')
panels.append(panel('保守队列的卫冕率区间仍跨零','<ol class="interval">'+''.join(bars)+'</ol><p>虚线为零，圆点为点估计，横线为 95% 区间。</p>',
 '代表团对同名小项金牌控制权的延续率。后段 1996—2016 减早段 1964—1976，单位为百分点。排除 1906，按小项成组重抽样 10,000 次。'))
rows=[(r['评估届次'],r['校准届次'],r['评估分组'],f"{r['覆盖队数']}/{r['评分队数']} · {r['覆盖率']:.1%}",f"{r['平均宽度']:.2f}") for _,r in coverage.iterrows()]
panels.append(panel('80% 是覆盖目标，实测随届次和组别变化',
 table(['评估届次','校准届次','评分组','实测覆盖','平均宽度（槽）'], rows),
 '历史加权基线，按赛前预测是否至少 5 槽分组。以上均为历史留出评估。2028 冻结版使用 2012、2016、2024 残差，实际覆盖待赛后评分。'))
sources=''.join(f'<li><a href="{row[3]}">{row[1]}规则来源</a> · {row[2]}</li>' for row in rules)
style="""body{background:#0b1d24;color:#e9f2ef;font:clamp(16px,1.7vw,24px)/1.55 system-ui;margin:0}
main{max-width:1400px;margin:auto;padding:4vw}section{min-height:70vh;padding:4vh 0;border-top:1px solid #77918f}
h1,h2{line-height:1.17}h2{font-size:clamp(26px,3.3vw,52px)}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{text-align:left;padding:.65em .45em;border-bottom:1px solid #79918e;overflow-wrap:anywhere}
td:last-child,strong,a{color:#f0cf8c}a{text-underline-offset:.2em}.caption{color:#c5d8d3;font-size:.88em}
.interval{list-style:none;padding:0}.interval li{margin:1em 0}.interval span{margin-left:1em}.track{height:1.05em;position:relative;margin-top:.22em;background:#ffffff14}
.track:after{content:'';position:absolute;left:83.333%;top:0;bottom:0;border-left:2px dashed currentColor}.track i,.track b{position:absolute;top:50%;background:#8bd3d2;transform:translateY(-50%)}.track i{height:4px}.track b{height:.56em;width:.56em;border-radius:100%;margin-left:-.28em}
@media(max-width:600px){th,td{font-size:.78em;padding:.4em .2em}.interval span{display:block;margin:0}}@media print{body{background:white;color:#142a31}main{padding:0}section{break-before:page;min-height:0}section:first-of-type{break-before:auto}a,td:last-child,strong,.caption{color:#194c54}.track i,.track b{background:#194c54;print-color-adjust:exact}}"""
navigation = ''.join(f'<a href="#{anchor}">{label}</a>' for anchor,label in chapters)
hero = ('<header class="defense-hero"><a class="back" href="00_先看这里.html">← 返回提交导览</a>'
        '<p class="chapter-label">百年圣火 · 答辩材料</p><h1>答辩读图<br><em>与数据复核</em></h1>'
        '<nav aria-label="读图章节">'+navigation+'</nav></header>')
style += """
:root{--gold:#f0cf8c;--line:#9db9b345;--muted:#bfd3cf}
body{background:radial-gradient(ellipse at 95% 0%,#264344 0%,transparent 36rem),#0b1d24;color:#eff5f2}
main{padding:clamp(20px,5vw,84px)}
.defense-hero{padding:0 0 clamp(48px,8vw,112px);position:relative}
.defense-hero h1{font-size:clamp(3rem,8vw,8rem);letter-spacing:-.06em;margin:.18em 0 .35em}
.defense-hero em{font-style:normal;color:var(--gold)}
.back{font-size:.8em;color:var(--muted)}
.chapter-label{font-size:.74em;font-weight:700;letter-spacing:.12em;color:var(--gold);margin:0 0 .7em}
.defense-hero .chapter-label{margin-top:clamp(24px,6vw,90px)}
.defense-hero nav{display:flex;gap:.6rem 1.5rem;flex-wrap:wrap}
.defense-hero nav a{padding:.5em 0;border-bottom:1px solid var(--line);text-decoration:none}
a:hover,a:focus-visible{color:#fff3cb}
section{border-top:1px solid var(--line);min-height:0;padding:clamp(34px,6vw,86px) 0;scroll-margin-top:1.25rem}
section h2{margin:0 0 .75em}
.table-scroll{overflow-x:auto;max-width:100%;outline-offset:4px}
table{table-layout:auto;font-variant-numeric:tabular-nums}
th,td{border-color:var(--line)}
th{color:var(--muted);font-size:.8em;font-weight:600}
td:last-child{font-weight:700}td:last-child, .interval span{font-variant-numeric:tabular-nums}
.caption{max-width:76ch;margin-top:1.1em;color:var(--muted)}
.interval li{padding:.35em 0}.track{border-radius:4px}
@media(max-width:620px){th,td{font-size:.9em;padding:.55em .42em} .table-scroll table{min-width:31rem}}
@media print{body{background:white;color:#142a31}.defense-hero{padding-bottom:.5rem}.defense-hero h1{font-size:32pt}.defense-hero nav,.back{display:none}.defense-hero em,.chapter-label,th,.caption{color:#194c54}section{padding:1rem 0}.table-scroll{overflow:visible}.table-scroll table{min-width:0}}
"""
html=f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>答辩读图与数据复核</title><style>{style}</style><main>{hero}'+''.join(panels)+f'<h2>历史小项规则核验来源</h2><ul>{sources}</ul><p>资格断点检验只针对本轮查到的两条规则。其他历史系列的可比性仍待逐届核对。</p><p><a href="../任务三_专题深挖/S3_冠军的保质期/11_历史来源敏感性/联会恢复系列规则核验.csv">下载规则核验表</a> · <a href="../任务三_专题深挖/S3_冠军的保质期/11_历史来源敏感性/已核规则断点敏感性.csv">下载区间复算表</a> · <a href="../任务四_开放创作/02_2028洛杉矶预测/index.html#neutral-interval-reading">查看预测与历史覆盖</a></p><h2>A2 海报检查</h2><p>任务二海报为 420 × 594 毫米。电子样张中已核对 A–D 区的标题、坐标与图注布局；提取到的最小矢量文字字号为 11.5 点。纸张实印及后排观看仍待现场确认。</p><p><a href="../任务二_百年全景/01_报告与说明/任务二_百年奥运全景_A2海报.pdf">打开任务二 A2 海报</a></p></main></html>'
(out/'答辩读图与数据复核.html').write_text(html,encoding='utf8')

portal=out/'00_先看这里.html'
text=portal.read_text(encoding='utf8')
if 'href="答辩读图与数据复核.html"' not in text:
    marker='<!-- DELIVERY_REVIEW_START -->'
    assert marker in text
    text=text.replace(marker,'<p><a href="答辩读图与数据复核.html">打开答辩读图与数据复核</a></p>'+marker,1)
    portal.write_text(text,encoding='utf8')
