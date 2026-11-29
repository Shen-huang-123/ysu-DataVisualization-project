from publish_task2_additional_figures import CASES
import csv
import json
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageChops
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, A2, portrait
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).resolve().parents[2]
TASK=ROOT/'交付文件'/'任务二_百年全景'
FIG=TASK/'04_核心图表'
OUT=TASK/'01_报告与说明'
OUT.mkdir(parents=True,exist_ok=True)
REPORT=OUT/'任务二_百年奥运全景_正式报告.pdf'
POSTER=OUT/'任务二_百年奥运全景_A2海报.pdf'
ATLAS=OUT/'任务二_百年奥运全景_图集附页.pdf'

pdfmetrics.registerFont(TTFont('CN',r'C:\Windows\Fonts\simhei.ttf'))
pdfmetrics.registerFont(TTFont('CNB',r'C:\Windows\Fonts\simhei.ttf'))
pdfmetrics.registerFont(TTFont('FormulaB',r'C:\Windows\Fonts\arialbd.ttf'))
PAPER_RGB = (251, 250, 246)
P={'paper':HexColor('#FBFAF6'),'ink':HexColor('#172A30'),'teal':HexColor('#247487'),'red':HexColor('#A64155'),'gold':HexColor('#C4903D'),'grey':HexColor('#68777D'),'line':HexColor('#D9DEDC')}

def bg(c,w,h): c.setFillColor(P['paper']); c.rect(0,0,w,h,fill=1,stroke=0)
CHAPTER_COLORS = {
    'A': HexColor('#247487'),
    'B': HexColor('#966825'),
    'C': HexColor('#A64155'),
    'D': HexColor('#477765'),
}

def header(c,w,h,kicker,title,page=None):
    chapter = kicker.split()[0]
    accent = CHAPTER_COLORS.get(chapter, P['teal'])
    c.setFillColor(accent)
    c.rect(40,h-40,17,2,fill=1,stroke=0)
    c.setFont('CNB',10)
    c.drawString(65,h-42,kicker)
    title_size=24
    while stringWidth(title,'CNB',title_size)>w-80 and title_size>15: title_size-=1
    c.setFillColor(P['ink']); c.setFont('CNB',title_size); c.drawString(40,h-77,title)
    c.setStrokeColor(P['line']); c.line(40,h-95,w-40,h-95)
    if page is not None:
        c.setFont('CN',8); c.setFillColor(P['grey'])
        c.drawString(40,24,'任务二  /  百年奥运全景')
        c.drawRightString(w-40,24,f'{page:02d}  /  26')


def wrap(c,text,x,y,maxw,size=10,leading=16,color=None,font='CN', *, indent=False, emphasize_lead=False):
    text = text.replace("−", "-")
    c.setFillColor(color or P['ink'])
    lead_length = text.index('。')+1 if emphasize_lead and '。' in text else len(text) if emphasize_lead else 0
    first_indent = 2*size if indent else 0
    line_start = 0
    offset = first_indent
    advance = 0

    def draw_line(end, baseline):
        split = min(end,max(line_start,lead_length))
        lead = text[line_start:split]
        if lead:
            c.setFont('CNB',size)
            c.drawString(x+offset,baseline,lead)
        c.setFont(font,size)
        c.drawString(x+offset+stringWidth(lead,'CNB',size),baseline,text[split:end])

    for index, ch in enumerate(text):
        width = stringWidth(ch,'CNB' if index < lead_length else font,size)
        if index > line_start and advance+width > maxw-offset:
            draw_line(index,y)
            y-=leading
            line_start,offset,advance = index,0,0
        advance+=width
    if text:
        draw_line(len(text),y)
        y-=leading
    return y


def image_fit(c,source,x,y,w,h, *, align_top=False):
    im=ImageReader(str(source) if isinstance(source, Path) else source); iw,ih=im.getSize(); scale=min(w/iw,h/ih); nw,nh=iw*scale,ih*scale
    bottom = y + (h - nh) * (1 if align_top else .5)
    c.drawImage(im, x+(w-nw)/2, bottom, nw, nh, mask='auto')
    return bottom

def footer_note(c,w,text):
    c.setStrokeColor(P['line']); c.line(40,47,w-40,47); wrap(c,text,40,36,w-80,7.5,10,P['grey'])

FIGURE_SCOPE = {
    '00_封面总览英雄图.png': '1896—2024，排除 1906。参赛与获奖按运动员记录行；前五份额以当届全部获奖行为分母；2024 小项据官方补充表。',
    'A_规模扩张与奖牌集中度.png': '1896—2024，排除 1906。参赛与获奖为运动员记录行；前五份额以当届全部获奖行为分母。',
    'A_历史累计奖牌记录榜.png': '1896—2024，排除 1906。按历史代表团累计获奖运动员记录行。',
    'B_十二代表团兴衰曲线.png': '1896—2024，排除 1906。份额为代表团获奖运动员行除以当届全部获奖运动员行。',
    'B_强国时代热力图.png': '1896—2024，排除 1906。色阶为代表团占当届获奖运动员记录的份额。',
    'B_主场效应准实验检验.png': '主办届 1964—2024，共 9 案例，排除 1906。匹配差异按获奖运动员行份额计算，单位为百分点。',
    'B_20届合成对照与稳健性.png': '候选主办届 1948—2024，排除 1906。按获奖运动员行份额对照，差值单位为百分点。',
    'C_女性三层平权曲线.png': '1896—2024，排除 1906。参赛与获奖按运动员行；小项按历史 Event 代理，2020 留空，2024 用官方结构表。',
    'C_2024代表团女性结构差.png': '仅巴黎 2024，1906 不在图示范围。参赛与获奖按运动员行，份额差以百分点计。',
    'D_项目新增退出重返流向.png': '1896—2024，排除 1906。按有参赛记录的归一运动大类计数，并与相邻已收录届次比较。',
    'D_小项增长与项目更替.png': '排除 1906。1896—2016 按 Event 去重估计小项，2020 留空，2024 用官方 329 项；矩阵按归一运动大类。',
}


def figure_on_report_paper(path, *, omit_asset_scope=False):
    with Image.open(path) as source:
        image = source.convert('RGB')
    if path.name == HOST_FIGURE:
        # The standalone asset includes its title, arithmetic and scope.
        image = image.crop((0,round(image.height*.072),image.width,round(image.height*.875)))
    if omit_asset_scope:
        image = image.crop((0, 0, image.width, round(image.height*.93)))
    original_paper = image.getpixel((0, 0))
    difference = ImageChops.difference(image, Image.new('RGB', image.size, original_paper))
    bounds = difference.getbbox()
    if bounds:
        left, top, right, bottom = bounds
        margin = round(image.width * .012)
        image = image.crop((max(0,left-margin), max(0,top-margin),
                            min(image.width,right+margin), min(image.height,bottom+margin)))
        difference = difference.crop((max(0,left-margin), max(0,top-margin),
                                      min(difference.width,right+margin), min(difference.height,bottom+margin)))
    if original_paper != PAPER_RGB:
        red, green, blue = difference.split()
        delta = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        # Blend only paper and its antialiased edge pixels. Keep data marks and text colors.
        paper_mask = delta.point(lambda value: max(0, 255-32*value))
        image.paste(PAPER_RGB, (0, 0, image.width, image.height), paper_mask)
    return image


def report_figure(c, name, x, y, width, height, *, align_top=False, source=FIG, caption_size=8.6, omit_asset_scope=False):
    image = figure_on_report_paper(source/name, omit_asset_scope=omit_asset_scope)
    bottom = image_fit(c, image, x, y, width, height, align_top=align_top)
    return wrap(c, '图注｜' + FIGURE_SCOPE[name], x, bottom-12, width, caption_size, max(12, caption_size+3), P['grey'])


def us_medal_series():
    years = ('2016', '2020')
    tables = TASK/'02_数据表'
    with (tables/'B_十二代表团逐届份额.csv').open(encoding='utf-8-sig', newline='') as file:
        team = {r['Year']: int(float(r['medal_records'])) for r in csv.DictReader(file) if r['NOC'] == 'USA' and r['Year'] in years}
    with (tables/'A_逐届规模与集中度.csv').open(encoding='utf-8-sig', newline='') as file:
        total = {r['Year']: int(r['medal_records']) for r in csv.DictReader(file)}
    counts = [team[year] for year in years]
    denominators = [total[year] for year in years]
    shares = [100*n/d for n,d in zip(counts, denominators)]
    return years, counts, denominators, shares


def team_share_case(c, width, y):
    years, counts, denominators, shares = us_medal_series()
    c.setStrokeColor(P['line'])
    c.line(40,y+14,width-40,y+14)
    wrap(c, '局部对照｜里约 2016 → 东京 2020', 56, y, width-112, 10, 14, P['teal'], 'CNB')
    column = (width-136)/2
    headings = ('美国获奖运动员记录（条）', '美国占当届获奖记录的份额')
    for i, (heading, values, color) in enumerate(zip(headings, (counts, shares), ('teal', 'gold'))):
        x = 56+i*(column+24)
        wrap(c, heading, x, y-17, column, 8.8, 12, P['grey'])
        left, right = x+32, x+column-32
        low, high = y-51, y-40
        first, last = (low, high) if values[1] > values[0] else (high, low)
        c.setStrokeColor(P[color])
        c.setFillColor(P[color])
        c.setLineWidth(1.15)
        c.line(left, first, right, last)
        c.circle(left, first, 2, stroke=0, fill=1)
        c.circle(right, last, 2, stroke=0, fill=1)
        c.setFont('CNB', 10)
        for px, py, value in ((left, first, values[0]), (right, last, values[1])):
            c.drawCentredString(px, py+5, f'{value:.2f}%' if i else str(value))
        c.setFont('CN', 8)
        c.setFillColor(P['grey'])
        for px, year in ((left, years[0]), (right, years[1])):
            c.drawCentredString(px, y-65, year)
    c.setLineWidth(1)
    wrap(c, '图注｜仅 2016 与 2020 两届，排除 1906；以获奖运动员记录行为单位，东京按届次记为 2020。',
         56, y-82, width-112, 8.6, 12, P['grey'])
    team_growth = 100*(counts[1]/counts[0]-1)
    total_growth = 100*(denominators[1]/denominators[0]-1)
    return (
        f'美国的获奖运动员记录从 {counts[0]} 条增至 {counts[1]} 条，多了 {counts[1]-counts[0]} 条，增幅为 {team_growth:.1f}%。'
        f'同期全场记录从 {denominators[0]:,} 条增至 {denominators[1]:,} 条，增幅为 {total_growth:.1f}%。'
        f'美国的份额以当届全场为分母，分母增长更快，所以份额从 {shares[0]:.2f}% 降至 {shares[1]:.2f}%，'
        f'下降 {shares[0]-shares[1]:.2f} 个百分点。',
        '记录数回答一队有多少获奖运动员记录，份额回答这些记录在当届占多大比重。'
        '团队项目的一枚小项奖牌可对应多条记录，因此本例说明美国在记录分布中的相对份额下降；'
        '判断官方奖牌数或长期竞争力，还需使用小项口径并查看更多届次。',
    )


def panorama_overview(c, w, top):
    tables = TASK/'02_数据表'
    with (tables/'A_逐届规模与集中度.csv').open(encoding='utf-8-sig', newline='') as file:
        editions = [row for row in csv.DictReader(file) if row['Year'] != '1906']
    with (tables/'C_女性参与获奖与小项.csv').open(encoding='utf-8-sig', newline='') as file:
        women = next(row for row in csv.DictReader(file) if row[''] == '2024')
    start, latest = editions[0], editions[-1]
    left, right = 78, w-48
    bottom, plot_top = top-249, top-43

    def point(row):
        year = int(row['Year'])
        x = left + (right-left)*(year-1896)/(2024-1896)
        y = bottom + (plot_top-bottom)*int(row['participation_records'])/16000
        return x,y

    wrap(c,'参赛规模与获奖分布',40,top,w-80,17,22,P['ink'],'CNB')
    wrap(c,'夏奥参赛记录（行）',40,top-20,w-80,9,12,P['grey'])
    c.setFont('CN',8)
    c.setLineWidth(.5)
    for amount in (0,4000,8000,12000,16000):
        y = bottom+(plot_top-bottom)*amount/16000
        c.setStrokeColor(P['line'])
        c.line(left,y,right,y)
        c.setFillColor(P['grey'])
        c.drawRightString(left-8,y-3,f'{amount:,}')
    points = [point(row) for row in editions]
    path = c.beginPath()
    path.moveTo(*points[0])
    for x,y in points[1:]:
        path.lineTo(x,y)
    c.setLineWidth(1.8)
    c.setStrokeColor(P['teal'])
    c.drawPath(path)
    c.setLineWidth(1)
    for label in (1896,1920,1948,1972,2000,2024):
        x = left+(right-left)*(label-1896)/128
        c.setFillColor(P['grey'])
        c.drawCentredString(x,bottom-15,str(label))
    for row, alignment in ((start,'left'),(latest,'right')):
        x,y = point(row)
        c.setFillColor(P['teal'])
        c.circle(x,y,2.5,stroke=0,fill=1)
        c.setFont('CNB',9)
        text = f"{int(row['participation_records']):,}"
        if alignment == 'left':
            c.drawString(x+5,y+7,text)
        else:
            c.drawRightString(x-5,y+7,text)
    metrics = (
        ('A','前五份额',f"{float(start['top5_share']):.1%} → {float(latest['top5_share']):.1%}"),
        ('B','参赛代表团',f"{start['delegations']} → {latest['delegations']}"),
        ('C','2024 女性参赛记录',f"{float(women['participation_share']):.1%}"),
        ('D','2024 官方小项',f"{int(float(women['event_units']))} 项"),
    )
    width = (w-80)/4
    for i,(chapter,label,value) in enumerate(metrics):
        x = 40+i*width
        color = CHAPTER_COLORS[chapter]
        c.setStrokeColor(color)
        c.line(x,bottom-37,x+width-15,bottom-37)
        wrap(c,value,x,bottom-60,width-12,16,21,color,'CNB')
        wrap(c,label,x,bottom-78,width-12,8.5,12,P['grey'])
    return wrap(c,'图注｜'+FIGURE_SCOPE['00_封面总览英雄图.png'],40,bottom-104,w-80,8.6,12,P['grey'])


def report_cover(c,w,h):
    bg(c,w,h)
    colors = ['#427D9D','#26383F','#AE5260','#B6883D','#548873']
    for i, color in enumerate(colors):
        c.setFillColor(HexColor(color))
        c.rect(40+i*(w-80)/5,h-36,(w-80)/5,2,fill=1,stroke=0)
    wrap(c,'任务二 · 1896—2024 夏季奥运',40,h-75,w-80,10,16,P['teal'],'CNB')
    wrap(c,'百年圣火',40,h-141,w-80,54,60,P['ink'],'CNB')
    wrap(c,'扩张、权力转移与结构性平权',40,h-181,w-80,17,22,P['teal'],'CNB')
    wrap(c,'参赛规模扩大之后，奖牌、参与机会和运动项目如何重新分布？',40,h-225,w-80,12,18,P['grey'])
    panorama_overview(c,w,h-269)
    c.setStrokeColor(P['line'])
    c.line(40,151,w-40,151)
    wrap(c,'奖牌格局     代表团兴衰     女性参与     项目演化',40,121,w-80,12,18,P['ink'],'CNB')
    wrap(c,'晓组织｜燕山大学｜张子涵 60%｜陈旭 40%',40,72,w-80,10,15,P['grey'])
    c.showPage()


def add_report_navigation(document,page_numbers):
    chapters = [
        ('摘要与研究设计',2), ('A 奖牌格局',3), ('B 代表团兴衰',9),
        ('C 女性参与',16), ('D 项目演化',21), ('结论',26),
    ]
    if len(document) != 26:
        raise ValueError('任务二报告章节页码与生成结构不符')
    document.set_toc([[1,'封面',1], *[[1,title,page] for title,page in chapters]])
    from pymupdf import LINK_GOTO, Point, Rect
    for index, page in enumerate((3,9,16,21)):
        x = 40 + index*70
        document[0].insert_link({'kind': LINK_GOTO, 'from': Rect(x,702,x+70,728), 'page': page-1})

    for page_index,entries in ((1,REPORT_ROUTE),(len(document)-1,REPORT_CONCLUSIONS)):
        for _,title,_,target in entries:
            hits=document[page_index].search_for(title)
            if len(hits)!=1:
                raise ValueError(f'无法唯一定位报告证据链接：{title}')
            destination = page_numbers[target]-1
            target_position = Point(0,0)
            if target == 'A_规模扩张与奖牌集中度.png':
                heading, = document[destination].search_for(CONCENTRATION_TABLE_TITLE)
                target_position = Point(0,heading.y0-12)
            document[page_index].insert_link({
                'kind': LINK_GOTO, 'from': hits[0] + (-2,-3,60,3),
                'page': destination, 'to': target_position,
            })


CONCENTRATION_TABLE_TITLE = '前五份额的分段比较'
CONCENTRATION_TABLE_HEADERS = ('统计口径','早期届次中位数','现代届次中位数')
CONCENTRATION_TABLE_FINDING = '两种口径下，现代时段的前五份额中位数均低于早期。'
HOST_FIGURE = 'B_主场效应准实验检验.png'
BRAZIL_FORMULA = '−0.57 − (−0.70) ≈ +0.13'
CONCENTRATION_TABLE_NOTE = '排除 1906。历史奖牌组代理截至 2016，2020 起 Event 标签泛化。'


def concentration_table_rows():
    path = TASK/'07_结论压力测试/结论压力测试摘要.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    return (
        ('运动员获奖行',f'1896—1936 · {data["rows_early_median"]:.1%}',
         f'1992—2024 · {data["rows_modern_median"]:.1%}'),
        ('历史奖牌组代理',f'1896—1936 · {data["proxy_early_median"]:.1%}',
         f'1992—2016 · {data["proxy_modern_median"]:.1%}'),
    )


def draw_concentration_table(c,w,y):
    y = wrap(c,CONCENTRATION_TABLE_TITLE,40,y,w-80,13,22,P['teal'],'CNB')
    c.setFillColor(HexColor('#EAF1F0'))
    c.rect(40,y-6,w-80,21,fill=1,stroke=0)
    columns = (48,40+(w-80)*.32,40+(w-80)*.66)
    rows = (CONCENTRATION_TABLE_HEADERS,*concentration_table_rows())
    for index,row in enumerate(rows):
        for x,value in zip(columns,row):
            wrap(c,value,x,y,w*.29,10.5,16,P['teal'] if index==0 else P['ink'],
                 'CNB' if index==0 else 'CN')
        c.setStrokeColor(P['line'])
        c.line(40,y-7,w-40,y-7)
        y-=22
    y = wrap(c,CONCENTRATION_TABLE_FINDING,40,y-1,w-80,11,18,P['teal'],'CNB')
    return wrap(c,CONCENTRATION_TABLE_NOTE,40,y,w-80,9,15,P['grey'])-7


def draw_brazil_formula(c,w,y):
    c.setFillColor(HexColor('#F6EDEA'))
    c.rect(40,y-15,w-80,35,fill=1,stroke=0)
    wrap(c,'巴西 2016',52,y-2,100,12,18,P['red'],'CNB')
    x = 137
    size = 17
    c.setFont('FormulaB',size)
    c.setFillColor(P['ink'])
    c.drawString(x,y-2,BRAZIL_FORMULA)
    wrap(c,'个百分点',x+stringWidth(BRAZIL_FORMULA,'FormulaB',size)+11,y-2,90,11,17)
    return y-35


ATLAS_GROUPS = (
    ('封面总览',(1,)),
    ('A 奖牌格局',range(3,9)),
    ('B 代表团兴衰',range(9,16)),
    ('C 女性参与',range(16,21)),
    ('D 项目演化',range(21,26)),
    ('结论总览',(26,)),
)


def atlas_chapter_links():
    links = {}
    start = 2  # The first atlas page is the index.
    for label,pages in ATLAS_GROUPS:
        if label[0] in CHAPTER_COLORS:
            links[label[0]] = f'{ATLAS.name}#page={start}'
        start += len(pages)
    return links


REPORT_ROUTE = (
    ('A','获奖队更多，前五份额也回升','从 2016 到 2024 的全场分布入手，再看哪些队贡献了份额变化。','A_覆盖与有效队数百年轨迹.png'),
    ('B','美国获奖记录增加，份额反而下降','把视角缩到一支队伍，核对两届的获奖行数和全场分母。','B_十二代表团兴衰曲线.png'),
    ('C','女性参赛接近半数，运动贡献有正有负','换到女性获奖与参赛占比，看看哪些运动把总体差值推高或拉低。',next(row[2] for row in CASES if row[0]=='C')),
    ('D','运动净减两类，实际更替十四类','最后回到赛程，拆开首次出现、重返和未再出现。','D_项目新增退出重返流向.png'),
)

REPORT_CONCLUSIONS = (
    ('A','前五份额的届次中位数由 64.8% 降至 40.4%','按获奖行比较 1896—1936 与 1992—2024。奖牌组代理在可比窗口也下降（67.0% → 38.1%）。','A_规模扩张与奖牌集中度.png'),
    ('A','近届前五份额由 39.3% 回升至 41.8%','2016—2024 的获奖覆盖扩大，有效获奖队数从 21.1 降至 18.9。','A_覆盖与有效队数百年轨迹.png'),
    ('B','美国获奖记录增加，份额反而下降','比较两届时，全场分母的扩张可能快过单队获奖记录的增长。','B_十二代表团兴衰曲线.png'),
    ('B','9 个主办案例的份额变化平均比匹配组高 2.70 个百分点','巴西 2016：原始变化 −0.57，减去匹配组同期变化 −0.70，约为 +0.13 个百分点。','B_主场效应准实验检验.png'),
    ('C','参赛、获奖和赛程呈现三种比例','巴黎女性参赛行占 49.1%，获奖行占 50.3%，女子专属小项占 45.9%。','C_女性三层平权曲线.png'),
    ('D','运动净减两类，实际更替十四类','拆解 1900 至 1904 年运动更替，才能看到净变化背后的新增与重返。','D_项目新增退出重返流向.png'),
)


def sync_report_reading():
    from html import escape
    chapters = atlas_chapter_links()
    targets = {
        'A_规模扩张与奖牌集中度.png': 'concentration-periods',
        'A_覆盖与有效队数百年轨迹.png': '../11_四视角独立交付/四视角核心图复核.html#view-A',
        'B_十二代表团兴衰曲线.png': 'team-share-case',
        'B_主场效应准实验检验.png': 'host-matched-evidence',
        next(row[2] for row in CASES if row[0]=='C'): 'women',
        'C_女性三层平权曲线.png': 'women',
        'D_项目新增退出重返流向.png': 'sports',
    }
    for target,href in targets.items():
        if not href.startswith('../'):
            targets[target] = '#'+href
    for suffix in ('html','md'):
        path = REPORT.parent/f'01_百年奥运全景分析.{suffix}'
        source = path.read_text(encoding='utf-8')
        for heading,entries,anchor in (
            ('讲解路线', REPORT_ROUTE, '<h2 id="method">' if suffix=='html' else '## 0. 研究设计'),
            ('结论与证据', REPORT_CONCLUSIONS, '<h2 id="reproduce">' if suffix=='html' else '## 证据边界'),
        ):
            start = f'<!-- report-navigation-{heading}:start -->'
            end = f'<!-- report-navigation-{heading}:end -->'
            if start in source:
                left,right = source.index(start),source.index(end)+len(end)+2
                source = source[:left]+source[right:]
            items = []
            for code,title,description,target in entries:
                href = targets[target]
                extra = chapters[code] if heading=='讲解路线' else None
                if suffix=='html':
                    atlas_link = f' <a href="{extra}" aria-label="{code} 视角全部图表">看本章全部图</a>' if extra else ''
                    items.append(f'<li><a href="{href}">{code} · {escape(title)}</a>。{escape(description)}{atlas_link}</li>')
                else:
                    if href.startswith('#'):
                        href = './01_百年奥运全景分析.html'+href
                    atlas_link = f' [看本章全部图]({extra})' if extra else ''
                    items.append(f'- [{code} · {title}]({href})。{description}{atlas_link}')
            block = f'<h3>{heading}</h3>\n<ol>{"".join(items)}</ol>' if suffix=='html' else (
                '### '+heading+'\n\n'+'\n'.join(items))
            source = source.replace(anchor,f'{start}\n{block}\n{end}\n\n{anchor}',1)
        start,end = '<!-- latest-task2-editions:start -->','<!-- latest-task2-editions:end -->'
        if start in source:
            left,right = source.index(start),source.index(end)+len(end)+2
            source = source[:left]+source[right:]
        resources = (
            ('正式报告 PDF',REPORT.name,'评审通读。查看完整分析、统计口径与结论。'),
            ('图集附页 PDF',ATLAS.name,'逐图复核。按 A–D 查找全部 25 个含图页。'),
            ('A2 主海报',POSTER.name,'现场展示。单页呈现四个视角的重点发现。'),
            ('四视角图表复核','../11_四视角独立交付/四视角核心图复核.html','查看交互、图表解读与复核数据。'),
        )
        anchor = '<!-- report-navigation-讲解路线:start -->'
        if suffix=='html':
            block = '<h2>提交导览</h2>\n<ul>'+''.join(
                f'<li><a href="{href}">{label}</a> · {purpose}</li>' for label,href,purpose in resources
            )+'</ul>'
        else:
            block = '## 提交导览\n\n'+'\n'.join(
                f'- [{label}]({href}) · {purpose}' for label,href,purpose in resources)
        source = source.replace(anchor,f'{start}\n{block}\n{end}\n\n{anchor}',1)
        start,end = '<!-- concentration-periods:start -->','<!-- concentration-periods:end -->'
        if start in source:
            left,right = source.index(start),source.index(end)+len(end)+2
            source = source[:left]+source[right:]
        rows = concentration_table_rows()
        if suffix=='html':
            anchor = '<h2 id="teams">'
            cells = ''.join(f'<th scope="col">{value}</th>' for value in CONCENTRATION_TABLE_HEADERS)
            records = ''.join('<tr><th scope="row">'+row[0]+'</th>'+''.join(f'<td>{v}</td>' for v in row[1:])+'</tr>' for row in rows)
            block = (f'<h3 id="concentration-periods">{CONCENTRATION_TABLE_TITLE}</h3>\n'
                     f'<table><thead><tr>{cells}</tr></thead><tbody>{records}</tbody></table>\n'
                     f'<p><strong>{CONCENTRATION_TABLE_FINDING}</strong></p>\n<p>{CONCENTRATION_TABLE_NOTE}</p>')
        else:
            anchor = '## B. 强国兴衰'
            table = '\n'.join('| '+' | '.join(row)+' |' for row in
                              (CONCENTRATION_TABLE_HEADERS,('---','---','---'),*rows))
            block = f'### {CONCENTRATION_TABLE_TITLE}\n\n{table}\n\n**{CONCENTRATION_TABLE_FINDING}**\n\n{CONCENTRATION_TABLE_NOTE}'
        assert anchor in source
        source = source.replace(anchor,f'{start}\n{block}\n{end}\n\n{anchor}',1)
        if suffix=='html' and 'id="host-matched-evidence"' not in source:
            marker = '九个案例平均DID为'
            paragraph = source.rfind('<p>',0,source.index(marker))
            source = source[:paragraph]+source[paragraph:].replace('<p>','<p id="host-matched-evidence">',1)
        start,end = '<!-- brazil-formula:start -->','<!-- brazil-formula:end -->'
        if start in source:
            left,right = source.index(start),source.index(end)+len(end)+2
            source = source[:left]+source[right:]
        if suffix=='html':
            offset = source.index('</p>',source.index('id="host-matched-evidence"'))+len('</p>')
            formula = f'<p><strong>巴西 2016　{BRAZIL_FORMULA} 个百分点</strong></p>'
        else:
            offset = source.index('\n',source.index('![主场效应准实验检验]'))
            formula = f'**巴西 2016　{BRAZIL_FORMULA} 个百分点**'
        source = source[:offset]+f'\n\n{start}\n{formula}\n{end}\n\n'+source[offset:].lstrip('\n')
        path.write_text(source,encoding='utf-8')


def evidence_link(c,w,y,code,title,description):
    accent=CHAPTER_COLORS[code]
    wrap(c,code,40,y,18,11,16,accent,'CNB')
    y=wrap(c,title+'  查看证据',64,y,w-104,11.5,17,accent,'CNB')
    return wrap(c,description,64,y,w-104,10.5,15)


FIGURE_INTERPRETATION = {
    'A_规模扩张与奖牌集中度.png': (
        '读图时先看规模，再看分布。记录总数随着参赛规模和团体项目人数扩大而增加；前五份额则把每届的全场记录设为共同分母，回答获奖记录集中在哪些队手里。',
        '两种口径都显示早期中位数较高。奖牌组代理合并同届、同队、同运动、同小项、同奖牌类型的记录，能降低团体人数的影响。近届仍有反向波动，运动员获奖行的前五份额从 2016 年的 39.3% 回升到 2024 年的 41.8%。',
    ),
    'A_历史累计奖牌记录榜.png': (
        '横条长度表示 1896—2024 年累加的获奖运动员记录。美国累计 5,597 条。长期参赛的代表团有更多累积机会，同一支获奖团体也会按成员产生多条记录，因此这里反映的是所用数据中获奖记录的历史规模。',
        '若要判断某届的相对表现，应把分母限定在该届，并查看代表团所占份额。政体变迁同样影响累积结果，苏联、东德、西德和统一德国按各自代码保留，避免将不同时期的代表团直接合并后比较。',
    ),
    'B_强国时代热力图.png': (
        '沿一行横读，能看到同一代表团在哪些届次进入或离开较高份额区间；沿一列竖读，则能比较同届代表团的相对位置。灰格表示没有参赛记录，白格表示参赛但没有获奖记录，两者对应不同历史情形。',
        '苏联、东德、西德和统一德国分列，可以把身份变迁和份额变化区分开。1980 和 1984 年附近的颜色跳变适合联系抵制背景阅读；单看色阶无法衡量抵制对某队份额的独立影响。',
    ),
    'B_主场效应准实验检验.png': (
        '读图时，应比较主办队的变化与匹配队同期的变化。这个差值控制了两组共同经历的一部分届次变化，也保留了每个案例的差异。以巴西 2016 为例，主办届份额约从 3.04% 降到 2.47%，原始变化为 −0.57 个百分点。匹配组同期下降约 0.70 个百分点，二者相减约为 +0.13 个百分点。',
        '因此平均正值可以与个别主办队的原始份额下降同时存在。匹配条件只覆盖已观测的前届份额，备战投入、东道主资格和项目变化仍可能影响结果。',
    ),
    'B_20届合成对照与稳健性.png': (
        '合成对照用多支代表团的加权组合拟合主办前走势。先看主办前是否贴合，再看主办届两条走势之间的距离。拟合质量筛选将结论限定在具备可比前期走势的案例，减少把既有差距算成主场关联的风险。',
        '剔除双城和抵制届后，估计仍保持正向，说明这些特殊届次并未单独决定方向。不同样本的平均值有差异；区间反映所选案例中的估计波动，无法覆盖所有未观测的主办权选择因素。',
    ),
    'C_女性三层平权曲线.png': (
        '三条线的分母分别是全部参赛记录、全部获奖记录和全部小项。混合小项可以增加女性参赛和获奖记录，但仍归为混合小项；团队项目也会因一项获奖产生多条记录。比较三条线之前，应先确认衡量的是参与、获奖还是赛程。',
        '巴黎的女性获奖与参赛记录占比精确相差约 1.185 个百分点。按运动家族拆解，项目内结构贡献 +1.294，运动权重贡献 −0.109 个百分点。不同运动的正负贡献彼此抵消，总体比例无法直接代表某项运动的个体获奖机会。',
    ),
    'C_2024代表团女性结构差.png': (
        '比较同一队的两个比例时，先看女性在本队参赛记录里占多少，再看她们在本队获奖记录里占多少。正差表示女性在获奖记录中的份额较高，负差表示较低，差值方向能帮助定位值得下钻的代表团。',
        '差异可能来自各队参加的运动组合、团体项目人数和奖牌记录总量。图中样本为参赛记录最多的十五队，方便比较具备较多参赛记录的队伍；要解释某队的差值，应回看分运动构成和获奖记录。',
    ),
    'D_项目新增退出重返流向.png': (
        '净变化是新增和重返减去未再出现，更替量则把三者相加。按归一运动大类，1900 到 1904 年由 20 类降至 18 类，净减 2 类，实际有 4 类首次出现、2 类重返和 8 类未再出现，共 14 类更替。',
        '这说明总数相近的两届也可能拥有很不同的运动构成。未再出现仅指后一届没有赛题记录；正式赛程如何认定运动或小项，需要另查对应届次资料。',
    ),
    'D_小项增长与项目更替.png': (
        '上部数量曲线看扩容幅度，下部出现矩阵看具体运动在哪些届次留下记录。花样滑冰曾出现在 1908、1920 年夏奥，冰球也出现在 1920 年夏奥，说明早期项目分类与今天的夏冬奥分工存在差异。',
        '历史曲线使用清洗后的 Event 唯一值作为估计。2020 年原始标签泛化，因此小项曲线留空；2024 年用官方补充表单独确认 329 项。读者可以沿矩阵核对运动更替，并把两种小项来源的口径差异纳入判断。',
    ),
}


def make_report():
    w,h=portrait(A4); c=canvas.Canvas(str(REPORT),pagesize=(w,h),pageCompression=1)
    c.setTitle('任务二 百年奥运全景'); c.setAuthor('晓组织｜燕山大学')
    report_cover(c,w,h)
    # 2 abstract
    bg(c,w,h); header(c,w,h,'研究导览','摘要与研究设计',2)
    y=h-124
    y=wrap(c,'摘要',40,y,w-80,16,24,P['teal'],'CNB')
    y=wrap(c,'1896至2024年，夏季奥运会由少数国家参与的精英赛事发展为覆盖206个代表团、329个小项的全球制度。参赛记录扩大39.2倍，但前五代表团的同届奖牌记录份额由83.9%降至41.8%，显示规模扩张伴随去集中化。2024年女性参赛记录占49.1%、女性奖牌记录占50.3%，而女子专属小项占45.9%，说明人数平权尚未完全转化为项目机会平权。九个现代主办案例中八个主办届份额上升，但项目贡献分解显示增益路径因国而异，不能把主办身份直接解释为因果。',40,y-8,w-80,12,22,indent=True)
    y-=22; y=wrap(c,'统一口径',40,y,w-80,16,24,P['teal'],'CNB')
    bullets=['主分析使用运动员记录口径；团体项目每名获奖成员均形成记录。','排除1906；URS、GDR、FRG、GER等历史政体分别统计。','2020年Event字段泛化，不计算小项数；2024年采用官方329小项补充表。','无参赛记录留空，不自动视为零；描述性比较不冒充因果估计。']
    for b in bullets: y=wrap(c,'· '+b,48,y-7,w-96,11.5,21)
    y = wrap(c,'讲解路线',40,y-22,w-80,15,23,P['teal'],'CNB')
    for code,title,description,target in REPORT_ROUTE:
        y = evidence_link(c,w,y-12,code,title,description)
    assert y > 47
    c.showPage()
    pages=[
      ('A 规模与集中度','规模扩张没有带来同等程度的奖牌垄断','A_规模扩张与奖牌集中度.png','1896年只有380条参赛记录、12个代表团和143条运动员奖牌记录；到2024年分别达到14,892条、206个和2,281条。与此同时，前五代表团奖牌记录份额由83.9%下降到41.8%。绝对奖牌记录随项目与团体规模膨胀，但相对统治力长期下降。','运动员记录口径；前五份额用于同届比较，不等于官方小项奖牌份额。'),
      ('A 累计记录','累计获奖记录前十五','A_历史累计奖牌记录榜.png','累计获奖量同时受参赛历史与团体项目人数影响。美国居首，苏联与德国分别按历史代码记录。','统计单位为获奖运动员记录行。'),
      ('B 强国兴衰','历史不是连续曲线，而是战争、抵制与政体变迁留下的断点','B_十二代表团兴衰曲线.png','USA在1904年达到81%的异常高位，战后多数届次约为12%至16%；URS在1952年起出现连续参赛记录并进入高位；CHN自1984年形成连续轨迹，2008年约9.0%，2024年约7.4%。将历史政体强行拼接，会把制度断点误写成平滑增长。','同届奖牌记录份额；缺席留空；纵轴35%，超限值用三角标注。'),
      ('B 时代接力','同届获奖记录份额的代表团热力图','B_强国时代热力图.png','与趋势图使用相同的代表团顺序和年份范围。灰色表示无参赛记录，白色表示参赛但零获奖，金色框标记1980和1984抵制届次。','色阶上限35%，分母为同届全部获奖记录。'),
      ('B 准实验检验','9 个主办案例的份额变化平均比匹配组高 2.70 个百分点','B_主场效应准实验检验.png','9 个主办案例的份额变化平均比匹配组高 2.70 个百分点。每个案例以五个前届份额接近的非主办队作参照。案例自助法 95% 区间为 [1.84, 3.59] 个百分点。五万次组内随机指派未产生同等极端均值，前趋势平均差为0.24个百分点。证据比简单前后比较更强，但主办权并非随机，不能无条件外推为因果。','匹配变量为前届奖牌记录份额；九个案例、小样本、未控制体育投入与资格扩张。结论定位为准实验关联证据。'),
      ('B 扩展合成对照','扩展样本与严格敏感性检验仍支持正向关联','B_20届合成对照与稳健性.png','1948至2024年整理20个候选主办届，其中17届具备三个主办前届次的连续信息，14届达到严格的前拟合质量阈值。每届使用前三届奖牌份额与参赛份额拟合非负合成权重，并排除事件窗口内成为东道主的供体。高拟合样本的平均主办届差为+2.24个百分点，案例自助法95%区间为[1.30, 3.28]；剔除1956双城及1980、1984抵制届后仍为+2.52个百分点。','合成对照提高反事实可比性；后续路径使用完整平衡窗口。主办权仍非随机，不作自然实验或随机试验解释。'),
      ('C 女性平权','人数接近平权，不等于项目机会结构完全对称','C_女性三层平权曲线.png','2024年女性参赛记录占49.1%，女性奖牌记录占50.3%，但官方329个小项中女子专属小项为151个，占45.9%。混合小项、团体人数与项目设置使参赛、获奖和小项三种比例出现差异；三层指标共同展示进展，也保留结构性问题。','参与与获奖按主表Sex字段；2024小项性别属性来自官方补充表。'),
      ('C 代表团结构','同队女性参赛和获奖占比的差','C_2024代表团女性结构差.png','选择参赛记录最多的十五队，分别计算各队女性参赛占比与获奖占比。右侧标出差值绝对值最大的三队。','差值单位为百分点，基于记录行。'),
      ('D 项目演化','奥运项目表在扩容，也在持续退出与重返','D_项目新增退出重返流向.png','项目体系并非机械累加。早期更替频繁，随着制度成熟，连续保留成为主流；但近年仍可观察到新增、退出与重返。艺术比赛等历史项目消失，城市文化与青年项目进入。项目表是传统、全球普及度、性别平衡和青年吸引力之间的动态配置。','按归一体育大类识别首次出现、上届缺席后的重返及下届缺席。'),
      ('D 小项数量','从43到329：扩容主线中的口径控制','D_小项增长与项目更替.png','可比口径下，小项数从1896年的约43个增至1920年的158个、1984年的221个、2000年的300个，2024年达到官方329个。2020年留空是主动控制：原始Event已泛化，直接计数会制造虚假断崖。宁可披露不可比，也不把错误精确包装成趋势。','1896至2016按清洗后Event唯一值；2020不计；2024采用官方329项表。')]
    case_labels = dict(zip('ABCD', ('两届集中度','美国份额变化','女性运动贡献','早期运动更替')))
    for code,title,img,scope,observation,reading,limit in CASES:
        last = max(i for i,item in enumerate(pages) if item[0].startswith(code+' '))
        pages.insert(last+1,(code+' '+case_labels[code],title,img,observation,scope))
        FIGURE_SCOPE[img] = scope
        FIGURE_INTERPRETATION[img] = (reading,limit)
    mix_figure = '../12_固定运动构成/固定运动构成与奖牌集中度.png'
    mix_scope = '2016、2020、2024；排除 1906。以获奖运动员行计，历史代表团代码分别保留。'
    FIGURE_SCOPE[mix_figure] = mix_scope
    FIGURE_INTERPRETATION[mix_figure] = (
        '在共同运动实际口径下，前五份额回升 2.30 个百分点。对调两届的运动权重和运动内份额并平均两种替换顺序，运动内份额项贡献 +2.33，运动权重项贡献 -0.03 个百分点。改用各年权重或运动等权，回升方向一致。',
        '若追踪 2016 年标准化榜同一组五队，其合计份额由 39.20% 降至 33.11%。原历史代码 RUS 从 5.63% 降为无获奖行，去掉 RUS 后，其余四队合计仍小降约 0.46 个百分点。标准化用于描述可比情境。',
    )
    pages.insert(next(i for i,item in enumerate(pages) if item[0].startswith('B ')),
                 ('A 固定运动构成','固定运动构成后，前五份额仍回升',mix_figure,
                  '全场前五份额从 39.35% 升至 41.78%。将三届共有的 31 类运动固定在同一组运动权重后，2016 到 2024 年仍由 39.20% 升至 41.64%，有效获奖代表团数从 21.03 降至 19.14。',
                  '方法与复算：任务二／12_固定运动构成，含三口径、逐队份额、逐运动贡献及敏感性表。'))
    import publish_task2_evidence_charts as evidence
    evidence.draw(write_assets=False)
    evidence_images = {case[1] for case in evidence.cases}
    extended = []
    topic_labels = iter(('获奖记录密度','获奖覆盖','东亚代表团','主场匹配对照','女子小项','代表团分母','早期运动','现代运动'))
    for code,filename,title,scope,reading,source in evidence.cases:
        FIGURE_SCOPE[filename] = scope
        extended.append((code+' '+next(topic_labels),title,filename,reading,
                         '复核数据：'+Path(source).name))
    for code in 'ABCD':
        last = max(i for i,item in enumerate(pages) if item[0].startswith(code+' '))
        pages[last+1:last+1] = [item for item in extended if item[0].startswith(code+' ')]
    page_numbers = {row[2]: page for page,row in enumerate(pages,3)}
    p=3
    for kicker,title,img,body,note in pages:
        bg(c,w,h); header(c,w,h,kicker,title,p)
        if img == 'B_十二代表团兴衰曲线.png':
            report_figure(c,img,40,295,w-80,468)
            result, interpretation = team_share_case(c,w,280)
            y = wrap(c,result,40,169,w-80,9.4,14,indent=True)
            y = wrap(c,interpretation,40,y-4,w-80,9.4,14,indent=True)
            end = wrap(c,body,40,y-4,w-80,9.2,14,indent=True)
            assert end >= 47, 'B 视角正文与页脚重叠'
        else:
            is_extra = img in evidence_images
            chart_height = 270 if img == "A_规模扩张与奖牌集中度.png" else h-394-(22 if is_extra else 0)
            chart_top = h-112-(22 if is_extra else 0)
            below_figure = report_figure(c,img,40,chart_top-chart_height,w-80,chart_height,
                                         align_top=True,omit_asset_scope=is_extra)
            accent = CHAPTER_COLORS[kicker[0]]
            y = below_figure-14
            if img == 'A_规模扩张与奖牌集中度.png':
                y = draw_concentration_table(c,w,y)
            if img == HOST_FIGURE:
                y = draw_brazil_formula(c,w,y)
            if is_extra:
                for heading, group in evidence.reading_sections(body):
                    y = wrap(c,heading,40,y,w-80,11,18,accent,'CNB')
                    for index, paragraph in enumerate(group):
                        y = wrap(c,paragraph,40,y,w-80,11.5,19.5,indent=True,
                                 emphasize_lead=heading=='图表解读' and index==0)-2
            else:
                y = wrap(c,'图表解读',40,y,w-80,13,23,accent,'CNB')
                y = wrap(c,body,40,y,w-80,11.5,19,indent=True,emphasize_lead=True)
                for heading, paragraph in zip(('如何读图','比较与边界'), FIGURE_INTERPRETATION.get(img, ())):
                    y = wrap(c,heading,40,y-6,w-80,11,20,accent,'CNB')
                    y = wrap(c,paragraph,40,y,w-80,11.5,19,indent=True)
            assert y >= 47, f'图表解读与页脚重叠：{img}'
        footer_note(c,w,note); c.showPage(); p+=1
    # final
    bg(c,w,h); header(c,w,h,'结论','结论：扩张中的去集中化',p)
    y = panorama_overview(c,w,h-121)
    y = wrap(c,'综合解读',40,y-12,w-80,12,20,P['teal'],'CNB')
    for code,title,description,target in REPORT_CONCLUSIONS:
        y = evidence_link(c,w,y-6,code,title,description)
    y=wrap(c,'交互版本：任务二_百年全景/05_交互总览/index.html（离线打开）',40,y-12,w-80,9.5,15,P['teal'],'CNB')
    assert y > 47
    footer_note(c,w,'数据与代码：任务一归一数据、2024官方329小项补充表、任务二复现脚本。全部结论均受所声明统计口径约束。')
    c.save()
    import pymupdf
    with pymupdf.open(REPORT) as document:
        add_report_navigation(document,page_numbers)
        document.saveIncr()


def poster_us_comparison(c, x, y, width):
    years, counts, totals, shares = us_medal_series()
    left, right = x+59, x+width-59
    for index,(label,values,color) in enumerate((
        ('获奖运动员记录（条）',counts,P['teal']),
        ('占当届全部获奖记录的份额',shares,P['red']),
    )):
        top = y-index*143
        wrap(c,label,x,top,width,17,22,P['grey'],'CNB')
        high, low = top-52, top-94
        first,last = (low,high) if values[1]>values[0] else (high,low)
        c.setStrokeColor(color)
        c.setFillColor(color)
        c.setLineWidth(2.5)
        c.line(left,first,right,last)
        c.setFont('CNB',24)
        for px,py,value in ((left,first,values[0]),(right,last,values[1])):
            c.circle(px,py,4,stroke=0,fill=1)
            c.drawCentredString(px,py+13,f'{value:.2f}%' if index else str(value))
    c.setFont('CN',15)
    c.setFillColor(P['grey'])
    c.drawCentredString(left,y-263,f'里约 {years[0]}')
    c.drawCentredString(right,y-263,f'东京 {years[1]}')
    c.setFont('CNB',17)
    c.setFillColor(P['red'])
    c.drawCentredString(left,y-289,f'全场 {totals[0]:,} 条')
    c.drawCentredString(right,y-289,f'全场 {totals[1]:,} 条')
    below = wrap(c,'全场获奖记录增长更快，美国所占份额因此下降。',x,y-331,width,16,23)
    return wrap(c,'口径｜2016 与 2020。团体项目按获奖运动员逐人计行。排除 1906。',x,below-12,width,13,18,P['grey'])


def poster_rows(name):
    with (TASK/'02_数据表'/name).open(encoding='utf-8-sig',newline='') as source:
        return list(csv.DictReader(source))


def poster_trend_axes(c,x,y,width,height,max_value,ticks):
    left = x+52
    plot_width = width-68
    c.setFont('CN',14)
    c.setStrokeColor(P['line'])
    c.setFillColor(P['grey'])
    c.setLineWidth(.8)
    for tick in ticks:
        py = y+height*tick/max_value
        c.line(left,py,left+plot_width,py)
        c.drawRightString(left-9,py-4,f'{tick}%')
    for year in (1896,1948,1984,2024):
        px = left+plot_width*(year-1896)/128
        c.drawCentredString(px,y-24,str(year))
    return left,plot_width


def poster_trend_line(c,left,y,width,height,max_value,pairs,color,dash=(),marker="circle",marker_offset=0):
    c.saveState()
    if dash:
        c.setDash(dash)
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(2.6)
    points = [(left+width*(year-1896)/128,y+height*value/max_value) for year,value in pairs]
    path = c.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    if len(points)>1:
        c.drawPath(path)
    px,py = points[-1]
    if marker_offset:
        c.setDash()
        c.setLineWidth(1)
        c.line(px,py,px,py+marker_offset)
    poster_marker(c,px,py+marker_offset,color,marker)
    c.restoreState()


def poster_marker(c,x,y,color,shape):
    c.setFillColor(color)
    if shape == 'square':
        c.rect(x-4,y-4,8,8,fill=1,stroke=0)
    elif shape == 'diamond':
        path=c.beginPath()
        path.moveTo(x,y+5)
        for px,py in ((x+5,y),(x,y-5),(x-5,y)):
            path.lineTo(px,py)
        path.close()
        c.drawPath(path,fill=1,stroke=0)
    else:
        c.circle(x,y,4,fill=1,stroke=0)


def poster_medal_share(c,x,y,width,rows):
    shares = {int(row['Year']):100*float(row['top5_share']) for row in rows}
    wrap(c,'同届获奖记录中，前五代表团的份额',x,y,width,16,21,P['grey'])
    bottom = y-181
    left,plot_width = poster_trend_axes(c,x,bottom,width,143,100,(0,25,50,75,100))
    poster_trend_line(c,left,bottom,plot_width,143,100,list(shares.items()),P['teal'])

    c.setFillColor(HexColor('#F6EEEC'))
    c.rect(x,y-385,width,151,fill=1,stroke=0)
    wrap(c,'近三届放大 · 前五份额',x+15,y-259,width-30,15,20,P['red'],'CNB')
    c.setFont('CN',11.5)
    c.setFillColor(P['grey'])
    c.setStrokeColor(HexColor('#DECECC'))
    c.setLineWidth(.65)
    for tick in (34,44):
        py = y-355+(tick-34)*7.3
        c.line(x+46,py,x+width-20,py)
        c.drawRightString(x+41,py-3,f'{tick}%')
    recent = (2016,2020,2024)
    points = [(x+60+i*(width-120)/2,y-355+(shares[year]-34)*7.3)
              for i,year in enumerate(recent)]
    c.setStrokeColor(P['red'])
    c.setLineWidth(2.2)
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        c.line(x1,y1,x2,y2)
    for (px,py),year in zip(points,recent):
        poster_marker(c,px,py,P['red'],'circle')
        c.setFont('CNB',18)
        c.drawCentredString(px,py+10,f'{shares[year]:.1f}%')
        c.setFont('CN',14)
        c.setFillColor(P['grey'])
        c.drawCentredString(px,y-376,str(year))
    return wrap(c,'口径｜获奖运动员记录行，同届全部获奖行为分母。排除 1906。',x,y-412,width,13,18,P['grey'])


def poster_women(c,x,y,width,rows,paris):
    fields = ('participation_share','medal_share','women_only_event_share')
    colors = (P['teal'],P['red'],CHAPTER_COLORS['B'])
    styles = (((),'circle'),((9,4),'square'),((2,4),'diamond'))
    totals = (int(paris['participation_records']),int(paris['medal_records']),int(float(rows[-1]['event_units'])))
    for index,(label,field,color,total,style) in enumerate(zip(
            ('女性参赛记录','女性获奖记录','女子专属小项'),fields,colors,totals,styles)):
        share = float(rows[-1][field])
        px = x+index*width/3
        wrap(c,f'{share:.1%}',px,y,width/3,29,34,color,'CNB')
        wrap(c,label,px,y-28,width/3,15,19)
        unit = ('条参赛记录','条获奖记录','个小项')[index]
        wrap(c,f'{round(share*total):,}／{total:,} {unit}',px,y-52,width/3,13,19,P['grey'])
        dash,marker=style
        c.saveState()
        c.setStrokeColor(color)
        c.setLineWidth(2.6)
        if dash:
            c.setDash(dash)
        c.line(px,y-73,px+42,y-73)
        poster_marker(c,px+21,y-73,color,marker)
        c.restoreState()
    bottom = y-325
    left,plot_width = poster_trend_axes(c,x,bottom,width,222,60,(0,20,40,60))
    for field,color,(dash,marker),offset in zip(fields,colors,styles,(0,8,0)):
        values = [(int(row[""]),100*float(row[field])) for row in rows if row[field]]
        if field == 'women_only_event_share':
            poster_trend_line(c,left,bottom,plot_width,222,60,values[:-1],color,dash,marker)
            values = values[-1:]
        poster_trend_line(c,left,bottom,plot_width,222,60,values,color,dash,marker,marker_offset=offset)
    paris_x = left+plot_width
    paris_y = bottom+222*float(rows[-1]['women_only_event_share'])/.60
    c.setStrokeColor(colors[-1])
    c.setLineWidth(1)
    c.line(paris_x-4,paris_y-4,paris_x-17,paris_y-53)
    c.setFont('CNB',14)
    c.setFillColor(P['ink'])
    c.drawRightString(paris_x-21,paris_y-55,'2024 官方小项表')
    return wrap(c,'口径｜参赛和获奖按运动员记录行。小项历史用 Event 代理，2020 留空，巴黎用官方结构表。排除 1906。',x,bottom-57,width,13,18,P['grey'])


def poster_sport_turnover(c,x,y,width):
    rows = {int(row['Year']):row for row in poster_rows('D_项目新增退出重返.csv')}
    before,after = rows[1900],rows[1904]
    opening = sum(int(before[key]) for key in ('新增','重返','连续保留'))
    entered,returned,exited = int(after['新增']),int(after['重返']),int(before['本届后退出'])
    closing = sum(int(after[key]) for key in ('新增','重返','连续保留'))
    assert closing == opening+entered+returned-exited
    wrap(c,'1900—1904 年 · 两届归一运动大类对照',x,y,width,17,23,P['grey'])
    bars = ((0,opening,str(opening),'1900',CHAPTER_COLORS['D']),
            (opening,opening+entered,f'+{entered}','首次出现',P['gold']),
            (opening+entered,opening+entered+returned,f'+{returned}','重返',P['teal']),
            (opening+entered+returned,closing,f'−{exited}','未再出现',P['red']),
            (0,closing,str(closing),'1904',CHAPTER_COLORS['D']))
    bottom,scale,step = y-292,8.6,width/len(bars)
    c.setStrokeColor(P['line'])
    c.line(x,bottom,x+width,bottom)
    for index,(a,b,value,label,color) in enumerate(bars):
        center = x+step*(index+.5)
        bar_width = step*.57
        c.setFillColor(color)
        c.rect(center-bar_width/2,bottom+min(a,b)*scale,bar_width,abs(b-a)*scale,fill=1,stroke=0)
        if index<len(bars)-1:
            c.setStrokeColor(P['grey'])
            c.setLineWidth(1)
            c.line(center+bar_width/2,bottom+b*scale,center+step-bar_width/2,bottom+b*scale)
        c.setFont('FormulaB',23)
        c.drawCentredString(center,bottom+max(a,b)*scale+11,value)
        c.setFont('CN',16)
        c.setFillColor(P['ink'])
        c.drawCentredString(center,bottom-30,label)
    below = wrap(c,f'{exited} 类在 1904 年没有参赛记录。',x,bottom-77,width,16,23)
    return wrap(c,'口径｜1900 与 1904；按赛题数据中有参赛记录的归一运动大类，排除 1906。',x,below-10,width,13,18,P['grey'])


def make_poster():
    w,h = portrait(A2)
    c = canvas.Canvas(str(POSTER), pagesize=(w,h), pageCompression=1)
    c.setTitle('百年圣火｜百年奥运全景 A2 海报')
    c.setAuthor('晓组织｜燕山大学')
    bg(c,w,h)
    left, gutter = 55, 36
    column = (w-2*left-gutter)/2
    for i,color in enumerate(CHAPTER_COLORS.values()):
        c.setFillColor(color)
        c.rect(left+i*(w-2*left)/4,h-45,(w-2*left)/4,3,fill=1,stroke=0)
    wrap(c,'任务二 · 百年奥运全景',left,h-87,column,19,25,P['teal'],'CNB')
    c.setFont('CN',16)
    c.setFillColor(P['grey'])
    c.drawRightString(w-left,h-87,'1896—2024  /  夏季奥运会')
    wrap(c,'百年圣火',left,h-177,w-2*left,81,88,P['ink'],'CNB')
    wrap(c,'规模扩张之后，荣誉与机会如何分布？',left,h-228,w-2*left,29,38,P['teal'])
    editions = poster_rows('A_逐届规模与集中度.csv')
    first_share,last_share = (f'{float(row["top5_share"]):.1%}' for row in (editions[0],editions[-1]))
    headline = f'前五份额 {first_share} → {last_share}'
    cards = (
        ('A','奖牌格局',headline,lambda x,y: poster_medal_share(c,x,y,column,editions)),
        ('B','代表团兴衰','美国获奖记录增加，同届份额下降',lambda x,y: poster_us_comparison(c,x,y,column)),
        ('C','女性参与','巴黎 2024 的三种比例',lambda x,y: poster_women(
            c,x,y,column,poster_rows('C_女性参与获奖与小项.csv'),editions[-1])),
        ('D','项目演化','净减 2 类，更替 14 类',lambda x,y: poster_sport_turnover(c,x,y,column)),
    )
    for i,(code,title,number,draw) in enumerate(cards):
        x = left+(i%2)*(column+gutter)
        y = h-292-(i//2)*605
        color = CHAPTER_COLORS[code]
        c.setStrokeColor(color)
        c.setLineWidth(1.7)
        c.line(x,y,x+column,y)
        wrap(c,f'{code}  {title}',x,y-32,column,17,23,color,'CNB')
        wrap(c,number,x,y-81,column,31,38,P['ink'],'CNB')
        if code == 'A':
            c.setFont('CN',17)
            c.setFillColor(P['grey'])
            for prefix,value,row in (('前五份额 ',first_share,editions[0]),
                                     (f'前五份额 {first_share} → ',last_share,editions[-1])):
                centered = stringWidth(prefix,'CNB',31)+stringWidth(value,'CNB',31)/2
                c.drawCentredString(x+centered,y-107,row['Year'])
        assert draw(x,y-139) >= y-570, code
    c.setStrokeColor(P['line'])
    c.line(left,118,w-left,118)
    wrap(c,'数据来源｜任务一归一数据、任务二逐届复核表及巴黎 2024 官方小项补充表',left,87,w-2*left,13,18,P['grey'])
    wrap(c,'晓组织 · 燕山大学｜张子涵 60% · 陈旭 40%',left,56,w-2*left,15,21,P['ink'],'CNB')
    c.save()


def make_figure_atlas():
    import pymupdf

    chrome = BytesIO()
    w,h = portrait(A4)
    frame = canvas.Canvas(chrome,pagesize=(w,h),pageCompression=1)
    with pymupdf.open(REPORT) as report:
        clips, links = [], []
        outline = [[1,'图集目录',1]]
        bg(frame,w,h)
        header(frame,w,h,'任务二 · 报告附页','百年奥运全景 · 图集目录')
        wrap(frame,'点击任一图名跳转。每页底部标出原报告页码，点击「返回目录」可继续浏览。',40,h-126,w-80,11,18,P['grey'])
        for column, sections in enumerate((ATLAS_GROUPS[:3],ATLAS_GROUPS[3:])):
            x = 40+column*(w-72)/2
            y = h-172
            for label,pages in sections:
                accent = CHAPTER_COLORS.get(label[0],P['teal'])
                start = 2+len(clips)
                outline.append([1,label,start])
                y = wrap(frame,label,x,y,240,14,25,accent,'CNB')
                for offset,number in enumerate(pages):
                    original = report[number-1]
                    if number in (1,9):
                        last_caption = original.search_for('图注｜')[-1]
                        bottom = next(block[3] for block in original.get_text('blocks')
                                      if block[1] <= last_caption.y0 < block[3])+8
                    else:
                        stop = '综合解读' if number==26 else '图表解读'
                        marker, = original.search_for(stop)
                        bottom = marker.y0-3
                    title = ('参赛规模与获奖分布' if number in (1,26) else
                             original.get_text(clip=pymupdf.Rect(35,48,w-30,90)).strip())
                    assert title, number
                    before = y
                    y = wrap(frame,f'{number:02d}  {title}',x,y,240,10,14,P['ink'])-8
                    links.append((pymupdf.Rect(x-2,h-before-11,x+240,h-y-11),start+offset-1))
                    clips.append((number,pymupdf.Rect(0,24,w,bottom)))
                y-=16
        frame.showPage()
        for number,clip in clips:
            height = clip.height+76
            frame.setPageSize((w,height))
            bg(frame,w,height)
            frame.setStrokeColor(P['line'])
            frame.line(40,47,w-40,47)
            wrap(frame,f'图集附页  /  正式报告第 {number:02d} 页',40,29,w-80,10,14,P['grey'])
            wrap(frame,'返回目录',w-92,29,60,10,14,P['teal'],'CNB')
            frame.showPage()
        frame.save()
        with pymupdf.open(stream=chrome.getvalue(),filetype='pdf') as atlas:
            atlas.set_metadata({'title':'百年奥运全景 · 图集附页','author':'晓组织｜燕山大学'})
            atlas.set_toc(outline)
            for rect,target in links:
                atlas[0].insert_link({'kind':pymupdf.LINK_GOTO,'from':rect,'page':target})
            for index,(number,clip) in enumerate(clips,1):
                page = atlas[index]
                page.show_pdf_page(pymupdf.Rect(0,20,w,20+clip.height),report,number-1,clip=clip)
                page.insert_link({'kind':pymupdf.LINK_GOTO,'from':pymupdf.Rect(
                    w-96,page.rect.height-42,w-43,page.rect.height-19),'page':0})
            atlas.save(ATLAS,garbage=4,deflate=True)

if __name__ == "__main__":
    make_report()
    sync_report_reading()
    make_figure_atlas()
    make_poster()
    print(REPORT)
    print(POSTER)
    print(ATLAS)
