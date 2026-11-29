"""Embed research results into existing task narratives; no network needed at runtime."""
from pathlib import Path
import json
import sys
import pandas as pd
from task3_flagship_figures import flagship_figures
from task3_story_route import route_section

ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'交付文件'

def table(df):
    return df.rename(columns={'Year':'年份'}).to_html(index=False,border=0,classes='rc-table',float_format=lambda x:f'{x:.4f}')

def section(title,lead,body):
    return f'<section id="research-closure" class="research-closure" aria-labelledby="rc-title"><h2 id="rc-title">{title}</h2><p class="rc-lead">{lead}</p>{body}</section>'

impact=pd.read_csv(D/'任务一_数据体检/05_数据问题影响账本/问题影响实测.csv')
dup=pd.read_csv(D/'任务一_数据体检/05_数据问题影响账本/重复敏感性逐届名次.csv')
t1=section('清洗的决定，改变了多少结论？','先看处理前后，再判断这些问题是否影响解释。数量为记录行，占比变化为百分点。',f'''<label class="rc-control">比较决定 <select data-rc-impact><option>排除1906</option><option>疑似重复超额行剔除敏感性</option></select></label><div class="rc-scroll" tabindex="0" aria-label="处理前后实测表">{table(impact)}</div><p class="rc-note">疑似重复并非已确认错行，剔除只作敏感性。主分析剔除1459行，其中36条获奖行；女性获奖行占比仅增加0.0184个百分点。</p><details><summary>哪些届次的金牌行榜发生了变化？</summary>{table(dup[dup['金牌行榜名次变化代表团数'].gt(0)])}<p>1972年两个代表团、2024年一个代表团移动1位；这里是金牌行榜，不能解释为官方奖牌榜改变。</p></details><details><summary>不改变行数，也会改变能回答的问题</summary><p>项目归一改变组内归属；泛化小项标签不能用来推导正式小项数；身份警报不等于错误人物数量。1956双城合为一届，城市字段保留；历史代表团代码不强行合并。</p></details><a href="05_数据问题影响账本/问题影响实测.csv" download>下载实测表 ↗</a> · <a href="05_数据问题影响账本/数据问题影响账本.html">完整方法与边界 ↗</a>''')

cases = (
    ('S2 口径的魔力','西班牙为何从第 15 到第 5？',
     '巴黎 2024，西班牙的 5 枚小项金牌对应 40 条运动员金牌记录。',
     '同用金、银、铜排序，逐运动对照小项和获奖行。足球和水球贡献新增 35 条中的 33 条。',
     '完整样本的名次差为 10 位；单独剔除足球后缩至 3 位。各次剔除都重新排名，不能相加。',
     ('看西班牙逐运动拆解','../S2_口径的魔力/西班牙双口径案例.html'),
     ('试剔除足球并重排','../S2_口径的魔力/09_奖牌口径实验室/index.html?exclude=Football#sport-removal')),
    ('S1 东道主效应','巴西自己下降，为什么相对比较是正值？',
     '2016 年巴西获奖行份额下降 0.57 个百分点，与五队匹配组比较为 +0.13。',
     '先看巴西与比较组的同期变化，再切到以小项代理计量的合成对照。',
     '小项代理三种合成对照的巴西结果均为负。统计单位和比较方法同时变化，无法单独归因，也不能据此断定主办的因果收益。',
     ('看巴西的三种敏感性情景','../S1_东道主效应/01_来源与口径敏感性/index.html'),
     ('下载逐主办案例结果','../S1_东道主效应/01_来源与口径敏感性/三方案逐主办案例.csv')),
    ('S7 冠军延续','固定比赛小项后，卫冕率还会下降吗？',
     '固定 113 个历史同名小项，后期卫冕率比前期低 7.37 个百分点。',
     '同一批小项替换二次来源后，降幅保持。再排除涉及未决记录的系列，只剩 50 项。',
     '50 项仍估计下降 7.33 个百分点，但 95% 区间跨零。结果衡量代表团卫冕，历史代理仍有来源限制。',
     ('看固定队列与排除检验','../S3_冠军的保质期/11_历史来源敏感性/index.html'),
     ('下载固定队列三方案','../S3_冠军的保质期/11_历史来源敏感性/固定队列三方案复算.csv')),
)
body = '<div class="rc-tabs" role="group" aria-label="选择研究专题">'+''.join(
    f'<button type="button" data-rc-case="{i}" aria-pressed="{str(i==0).lower()}">{case[0]}</button>'
    for i,case in enumerate(cases))+'</div>'
figures = flagship_figures(D)
followups = ("football-water-polo","brazil-fixed-controls","dynasty-same-size")
for i,(_,question,finding,method,boundary,primary,secondary) in enumerate(cases):
    body += (f'<article data-rc-panel="{i}" {"hidden" if i else ""}><h3>{question}</h3>'
             f'<p class="rc-finding">{finding}</p>{figures[i]}<dl><dt>怎样检验</dt><dd>{method}</dd>'
             f'<dt>反例与边界</dt><dd>{boundary}</dd></dl>'
             f'<p><a href="{primary[1]}">{primary[0]}</a> · <a href="{secondary[1]}">{secondary[0]}</a> · '
             f'<a href="../三篇旗舰专题_研究闭环.html#{followups[i]}">看进一步对照</a></p></article>')
body += ('<p><a href="../三篇旗舰专题_研究闭环.html">阅读三篇完整研究</a> · '
         '<a href="../十专题深度核验.html">查看十专题深度核验</a> · <a href="#ten-topic-route">按顺序走完十专题</a></p>')
t3 = section('三道问题，三种证据检验','从具体案例进入，沿着原始读数、比较设计和反例逐步核对。',body)+route_section()
t2=section('主场优势，取决于你与谁比较','前后变化和相对比较并不总是给出同一个答案。','''<div class="rc-contrast"><div><h3>巴西2016：比自己</h3><p class="rc-finding">−0.57 个百分点</p><p>主办届获奖行份额较前届下降。</p></div><div><h3>巴西2016：比匹配组</h3><p class="rc-finding">+0.13 个百分点</p><p>相对于前届份额相近的比较组，差值为正。</p></div></div><details><summary>更多比较设计，能把结论推进多远？</summary><p>扩展合成对照含17个可用案例，其中14个高拟合案例平均差值+2.24个百分点，案例自助法95%区间约[1.30,3.28]。不同筛选总体的估计不能混用。主办权选择、赛前投入与资格扩张仍限制因果解释。</p></details><p class="rc-note">统计单位为获奖运动员行份额；不能转称官方奖牌净增量。自身下降与相对优势可以同时成立。</p><a href="../02_数据表/B_匹配DID逐案例.csv" download>下载逐案例比较 ↗</a> · <a href="../../任务三_专题深挖/三篇旗舰专题_研究闭环.html">查看反证条件 ↗</a>''')
scores=pd.read_csv(D/'任务四_开放创作/05_满分升级/13_统一条件消融总表/统一条件消融评分.csv')
short={'透明基线_赛前奖牌池':'透明基线','混合核心_赛前奖牌池':'加入项目模型','混合核心_加主场':'再加入主场','混合核心_资格受限':'资格压力情景'}
rows=''
for _,r in scores.iterrows():
    rows+=f'<tr data-rc-year="{r.Year}"><th scope="row">{short[r.阶段]}</th><td><span class="rc-bar" style="--rc-width:{r.MAE/3.2*100:.2f}%"></span>{r.MAE:.4f}</td><td>{r.相对基线MAE变化:+.4f}</td><td>{r.相对上阶段MAE变化:+.4f}</td></tr>'
t4=section('模型更复杂，预测就更准吗？','把同一届的代表团、实际值和赛前估计奖牌池固定，再逐步加入模型组成。',f'''<label class="rc-control">回放届次 <select data-rc-year-select><option>2012</option><option>2016</option><option selected>2024</option></select></label><p data-rc-verdict aria-live="polite"></p><div class="rc-scroll" tabindex="0" aria-label="模型消融误差表"><table class="rc-table"><thead><tr><th>阶段</th><th>平均绝对误差（枚/队）</th><th>较基线变化</th><th>较上阶段变化</th></tr></thead><tbody>{rows}</tbody></table></div><p>误差越低越好；负的变化表示改善。2012、2016实际为历史小项代理，2024为官方小项奖牌。不同届次不混成同一个总分。</p><details><summary>为什么资格情景和新增排名不能算作稳定预测收益？</summary><p>资格受限是排除预设身份代码的压力模拟，不是当时已知的部署策略。新增排名缺三届统一快照，不能填0冒充验证；独立2016橄榄球类比回放仅使MAE从2.1698降至2.1691。主场率三届均触及18%上限；权重尚未证明最优，基线区间也不是最终集成的已校准区间。</p></details><a href="05_满分升级/13_统一条件消融总表/统一条件消融评分.csv" download>下载12组同条件评分 ↗</a> · <a href="05_满分升级/13_统一条件消融总表/逐队配对误差.csv" download>下载逐队误差 ↗</a>''')

pages={'任务一_数据体检/index.html':t1,'任务二_百年全景/05_交互总览/index.html':t2,'任务三_专题深挖/统一中文入口/index.html':t3,'任务四_开放创作/index.html':t4}
import re,os
if "--task3-only" in sys.argv:
    pages = {name: markup for name,markup in pages.items() if name.startswith("任务三")}
for name,markup in pages.items():
    path=D/name;s=path.read_text(encoding='utf-8')
    block='<!-- RESEARCH_CLOSURE_START -->'+markup+'<!-- RESEARCH_CLOSURE_END -->'
    pattern=r'<!-- RESEARCH_CLOSURE_START -->.*?<!-- RESEARCH_CLOSURE_END -->'
    if re.search(pattern,s,re.S):
        s=re.sub(pattern,lambda _:block,s,count=1,flags=re.S)
    else:
        marker='<div class="narrative-flow">'
        assert marker in s
        s=s.replace(marker,marker+block,1)
    prefix=os.path.relpath(D/'共享组件',path.parent).replace('\\','/')
    s=re.sub(r'research-closure\.css\?v=\d+', 'research-closure.css?v=5', s) if name.startswith('任务三') else s
    if 'research-closure.css' not in s:
        s=s.replace('</head>',f'<link rel="stylesheet" href="{prefix}/research-closure.css?v=5"></head>',1)
        s=s.replace('</body>',f'<script defer src="{prefix}/research-closure.js?v=1"></script></body>',1)
    path.write_text(s,encoding='utf-8')
print(f'Integrated research into {len(pages)} task pages.')

# Refresh the complete web reading edition after material updates.
import runpy
if "--task3-only" not in sys.argv:
    runpy.run_path(str(Path(__file__).with_name("publish_flagship_reading.py")))
