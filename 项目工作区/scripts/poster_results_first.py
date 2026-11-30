"""Build the project-wide, results-first A2 poster."""
from pathlib import Path
import csv
import subprocess

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A2
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
DELIVERY = ROOT/'交付文件'
OUT = DELIVERY/'最终提交材料/海报'
PDF = OUT/'百年圣火_A2海报_正式版.pdf'
T3 = DELIVERY/'任务三_专题深挖'
T4 = DELIVERY/'任务四_开放创作/05_满分升级'
W, H = A2
M = 66
CW = (W - 2*M - 42)/2
R = M + CW + 42
PAPER, INK, MUTED, TEAL, GOLD, RULE, WHITE = map(HexColor,(
    '#F7F4EB','#102D36','#465A60','#12646B','#8C5C25','#ACB9B3','#FFFCF3'))
for name, file in [('CN','msyh.ttc'),('CNB','msyhbd.ttc')]:
    pdfmetrics.registerFont(TTFont(name, f'C:/Windows/Fonts/{file}'))

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))

spain = read(T3/'S2_口径的魔力/02_数据表/S2_西班牙足球水球联合剔除.csv')
brazil = read(T3/'S1_东道主效应/01_来源与口径敏感性/巴西固定比较队三组核验.csv')
cohort = read(T3/'S3_冠军的保质期/11_历史来源敏感性/已核规则断点敏感性.csv')
coverage = [r for r in read(T4/'16_预测区间时序核验/逐届覆盖与宽度.csv')
            if r['模型']=='历史加权基线' and r['区间方法']=='按预测量分组'
            and r['评估届次']=='2024' and r['校准届次']=='2012+2016']
pool = read(T4/'18_中性主榜区间冻结/冻结评分池.csv')

c = canvas.Canvas(str(PDF), pagesize=A2, pageCompression=1)
c.setTitle('百年圣火｜从奖牌记录到可验证的预测')
c.setAuthor('晓组织 · 燕山大学')

def txt(value,x,y,size=17,color=INK,bold=False):
    c.setFont('CNB' if bold else 'CN',size)
    c.setFillColor(color)
    c.drawString(x,H-y,str(value))

def right(value,x,y,size=17,color=INK,bold=False):
    c.setFont('CNB' if bold else 'CN',size)
    c.setFillColor(color)
    c.drawRightString(x,H-y,str(value))

def para(value,x,y,width,size=17,color=MUTED):
    current=''
    for char in value:
        if current and pdfmetrics.stringWidth(current+char,'CN',size)>width:
            txt(current,x,y,size,color)
            y+=size*1.5
            current=char
        else:
            current+=char
    txt(current,x,y,size,color)

def rect(x,y,w,h,color):
    c.setFillColor(color)
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)

def line(x,y,x2,y2,color=RULE,width=1):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x,H-y,x2,H-y2)

def dot(x,y,r,color):
    c.setFillColor(color)
    c.circle(x,H-y,r,fill=1,stroke=0)

def heading(x,y,label,title):
    line(x,y,x+CW,y,TEAL,2.5)
    txt(label,x,y+30,15,TEAL,True)
    txt(title,x,y+73,29,INK,True)

def pp(value):
    return f'{float(value):+.2f}'

rect(0,0,W,H,PAPER)
rect(0,0,W,395,INK)
rect(M,59,74,5,HexColor('#E8BC79'))
txt('百年圣火  /  数说奥运',M,99,20,HexColor('#E8BC79'),True)
right('1896—2024 夏奥研究  ·  2028 条件预测',W-M,99,17,HexColor('#D1DFDA'))
txt('从奖牌记录',M,195,69,WHITE,True)
txt('到可验证的预测',M,280,69,HexColor('#F0CF92'),True)
txt('巴黎 2024  ·  西班牙',765,190,19,HexColor('#D1DFDA'),True)
first,last=spain[0],spain[-1]
txt(f'{first["小项榜名次"]} → {first["获奖行榜名次"]}',760,272,73,WHITE,True)
txt('官方小项榜 → 运动员获奖记录榜',765,314,16,HexColor('#D1DFDA'))
txt('校准数据  →  读懂百年变化  →  检验解释  →  冻结预测',M,351,21,HexColor('#D1DFDA'))

txt('任务一 · 数据体检',M,423,16,TEAL,True)
txt('252,565 条原始参赛记录  /  核对 Q1–Q6，归一运动名称，区分获奖行与官方奖牌。',M+178,423,17,INK)
txt('任务二 · 百年全景',M,458,16,TEAL,True)
overview = [
    ('83.9% → 41.8%', '前五队获奖行份额 · 1896→2024'),
    ('13.05% → 12.17%', '美国获奖行份额 · 2016→2020'),
    ('49.1% / 50.3% / 45.9%', '巴黎女性参赛行 / 获奖行 / 女子小项'),
    ('−2 / 14 类', '运动净变化 / 更替 · 1900→1904'),
]
for i,(value,label) in enumerate(overview):
    x=M+i*(W-2*M)/4
    txt(value.replace('−','-'),x,496,20 if i==2 else 23,INK,True)
    txt(label,x,519,13,MUTED)

heading(M,553,'任务三 · 十专题 / 口径与机制','剔除两个运动后，名次差缩小')
heading(R,553,'任务三 · 参照与反例','巴西主场差值随参照改变')
txt('官方小项榜',M,654,16,MUTED,True)
right('运动员获奖记录榜',M+CW,654,16,MUTED,True)
x1,x2=M+52,M+CW-52
rank_y=lambda rank: 672+7.4*(int(rank)-3)
for x in (x1,x2):
    line(x,672,x,824,RULE)
for row,color in ((first,TEAL),(last,GOLD)):
    left_rank,right_rank=(row[k] for k in ('小项榜名次','获奖行榜名次'))
    a,b=rank_y(left_rank),rank_y(right_rank)
    line(x1,a,x2,b,color,4)
    dot(x1,a,6,color)
    dot(x2,b,6,color)
    right(left_rank,x1-14,a+6,20,color,True)
    txt(right_rank,x2+14,b+6,20,color,True)
txt('━ 完整样本',M,852,15,TEAL,True)
txt('━ 同时剔除足球和水球',M+155,852,15,GOLD,True)
para('两榜均按金、银、铜排序。团体小项按获奖成员逐人计行；每个情景均对全部代表团重排。',M,887,CW,17)
brazil_axis=lambda value: R+220+(value+.16)/.51*(CW-220)
brazil_zero=brazil_axis(0)
c.setDash(3,4)
line(brazil_zero,660,brazil_zero,823,MUTED,1.5)
c.setDash()
for i,(label,row) in enumerate(zip(('获奖行 · 同五队匹配','小项代理 · 同五队匹配','小项代理 · 合成对照'),brazil)):
    y=685+i*57
    value=float(row['差值百分点'])
    end=brazil_axis(value)
    col=TEAL if value>=0 else GOLD
    txt(label,R,y+5,16,INK)
    line(brazil_zero,y,end,y,col,6)
    dot(end,y,5,col)
    txt(pp(value),end+9,y+5 if value>=0 else y-11,16,col,True)
txt('0',brazil_zero-4,846,15,MUTED)
para('差值单位为百分点。前两组固定原五支比较队；第三组改用历史小项代理的合成队。结果描述特定比较下的差值。',R,862,CW,17)

heading(M,974,'任务三 · 跨届可比性','缩小队列后，区间仍跨零')
heading(R,974,'任务四 · 开放创作','赛前冻结逐队预测区间')
left, width = M, CW
loc=lambda v: left+(v+20)/24*width
zero=loc(0)
c.setDash(4,4)
line(zero,1090,zero,1320,MUTED)
c.setDash()
for i,row in enumerate(cohort[:2]):
    y=1106+i*98
    txt(f'{row["小项数"]} 项',M,y,18,INK,True)
    right(f'{pp(row["后减前百分点"])}  [{pp(row["95%下限"])}, {pp(row["95%上限"])}]',M+CW,y,18,INK,True)
    lo,hi,point=[loc(float(row[k])) for k in ('95%下限','95%上限','后减前百分点')]
    col=TEAL if i==0 else GOLD
    line(lo,y+35,hi,y+35,col,4)
    line(lo,y+28,lo,y+42,col,2)
    line(hi,y+28,hi,y+42,col,2)
    dot(point,y+35,7,col)
for tick in (-20,-15,-10,-5,0):
    txt(tick,loc(tick)-5,1338,14,MUTED)
para('代表团同名小项卫冕率：1996—2016 减 1964—1976，单位为百分点。圆点为估计值，横线为 95% 区间，虚线为零。历史赛果与规则可比性分开核验。',M,1380,CW,17)
txt(f'{len(pool)}',R,1143,69,TEAL,True)
txt('代表团 · 冻结评分池',R+147,1137,20,INK,True)
track_width=CW
goal=R+track_width*.8
for i,row in enumerate(coverage):
    y=1196+i*65
    rate=float(row['覆盖率'])
    txt('巴黎全体' if row['评估分组']=='全体' else '预测至少 5 槽组',R,y,18,INK)
    right(f'{rate:.1%}',R+CW,y,24,TEAL,True)
    rect(R,y+10,track_width,10,HexColor('#DDE5DC'))
    rect(R,y+10,track_width*rate,10,TEAL)
c.setDash(3,3)
line(goal,1203,goal,1290,GOLD,2)
c.setDash()
txt('0%',R,1317,14,MUTED)
txt('80% 目标',goal-32,1317,15,GOLD,True)
right('100%',R+CW,1317,14,MUTED)
para('巴黎回测使用 2012、2016 残差校准。2028 中性基准总池为 1120 槽，80% 为名义目标。预测看板展示逐队区间，数据新闻解释假设。赛后按官方小项结果评分。',R,1351,CW,17)
rect(M,1453,W-2*M,54,HexColor('#E5ECE3'))
txt('我们怎样检验发现',M+15,1486,16,TEAL,True)
txt('换计数、换参照、核对历史规则，再把预测和评分规则一起冻结。',M+198,1486,18,INK,True)

line(M,1518,W-M,1518,TEAL,2)
txt('数据与口径',M,1551,17,TEAL,True)
para('夏奥主分析排除 1906。参赛与获奖均按运动员记录行计；官方小项奖牌和历史小项代理单列。来源为赛题归一数据、巴黎 2024 逐项表及国际单项联合会赛果。',M,1583,W-2*M,16)
txt('晓组织 · 燕山大学',M,1650,16,INK,True)
right('张子涵 60% / 陈旭 40%',W-M,1650,16,INK)
c.showPage()
c.save()
preview=OUT/'百年圣火_A2海报_正式版_预览'
subprocess.run(['pdftoppm','-r','72','-f','1','-l','1','-singlefile','-png',str(PDF),str(preview)],check=True)
