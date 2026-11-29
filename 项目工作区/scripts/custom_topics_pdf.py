"""Lay out the S7–S10 supplement as four A4 topic sheets."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

from PIL import Image as PillowImage
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / '交付文件/任务三_专题深挖'
SOURCE = BASE / '自拟专题_深度复核报告.md'
OUT = SOURCE.with_suffix('.pdf')

pdfmetrics.registerFont(TTFont('CJK', 'C:/Windows/Fonts/msyh.ttc'))
pdfmetrics.registerFont(TTFont('CJK Bold', 'C:/Windows/Fonts/msyhbd.ttc'))
pdfmetrics.registerFontFamily('CJK', normal='CJK', bold='CJK Bold')
INK = HexColor('#18363e')
MUTED = HexColor('#435b61')
ACCENT = HexColor('#815422')
RULE = HexColor('#bfcfcd')
PAPER = HexColor('#f8f7f3')
MARGIN = 43
WIDTH = A4[0] - MARGIN * 2 - 12

STYLES = {
    'kicker': ParagraphStyle('kicker', fontName='CJK Bold', fontSize=10, leading=15, textColor=ACCENT, spaceAfter=7),
    'title': ParagraphStyle('title', fontName='CJK Bold', fontSize=22, leading=31, textColor=INK, wordWrap='CJK', spaceAfter=10),
    'body': ParagraphStyle('body', fontName='CJK', fontSize=11, leading=18.5, textColor=INK, wordWrap='CJK', firstLineIndent=22, spaceAfter=9),
    'caption': ParagraphStyle('caption', fontName='CJK', fontSize=9.5, leading=15, textColor=MUTED, wordWrap='CJK', spaceBefore=6, spaceAfter=11),
    'label': ParagraphStyle('label', fontName='CJK Bold', fontSize=12, leading=18, textColor=INK, spaceBefore=5, spaceAfter=4),
}

CAPTIONS = (
    '图 S7｜以 3,833 个观察到的连续夺冠段为分母。横轴为至少延续的届数，纵轴为达到该门槛的比例。历史小项按代理口径跟踪，观察截至 2016 年。',
    '图 S8｜1896—2024。参赛曲线以全部参赛记录为分母，获奖曲线以全部获奖记录为分母。两线均按运动员记录行计算。',
    '图 S9｜1896—2024。选列出现届数最多的 15 个归一运动家族。条长为出现的届数，金色表示曾缺席后再出现。只反映赛题收录情况。',
    '图 S10｜巴黎 2024。分母为同一运动家族全部获奖记录行，先筛出至少 25 条获奖行的 26 个家族，再画出其中最大代表团份额最高的 12 个。',
)

def paragraph(text, style):
    text = escape(text).replace('−', '-')
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    text = re.sub(r'\[([^]]+)\]\(([^)]+)\)', r'\1', text)
    return Paragraph(text, STYLES[style])

def page_frame(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, w, h, stroke=0, fill=1)
    canvas.setStrokeColor(RULE)
    canvas.line(MARGIN, h-42, w-MARGIN, h-42)
    canvas.line(MARGIN, 42, w-MARGIN, 42)
    canvas.setFont('CJK', 9)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, h-33, '任务三 / 自拟专题深度复核')
    canvas.drawString(MARGIN, 27, '晓组织 · 燕山大学  |  主分析排除 1906')
    canvas.drawRightString(w-MARGIN, 27, f'{doc.page:02d} / 04')
    canvas.restoreState()

source = SOURCE.read_text(encoding='utf-8')
intro, *sections, conclusion = re.split(r'^## ', source, flags=re.M)
assert len(sections) == len(CAPTIONS)
story = []
for index, (section, caption) in enumerate(zip(sections, CAPTIONS)):
    title, lead, figure, explanation = section.strip().split('\n\n')
    code, heading = title.split(' ', 1)
    if index:
        story.append(PageBreak())
    story.extend([paragraph(code, 'kicker'), paragraph(heading, 'title')])
    if not index:
        story.append(paragraph(intro.strip().split('\n\n', 1)[1], 'body'))
    story.append(paragraph(lead, 'body'))
    figure_path = BASE / re.fullmatch(r'!\[[^]]+\]\(([^)]+)\)', figure)[1]
    with PillowImage.open(figure_path) as im:
        height_limit = 230 if index == len(sections)-1 else 255
        scale = min(WIDTH/im.width, height_limit/im.height)
        story.append(Image(str(figure_path), width=scale*im.width, height=scale*im.height))
    story.append(paragraph(caption + ' 排除 1906。', 'caption'))
    label, detail = explanation.split('。** ', 1)
    story.extend([paragraph(label.removeprefix('**'), 'label'), paragraph(detail, 'body')])
    if index == len(sections)-1:
        for sty, part in zip(('label', 'body', 'body'), conclusion.strip().split('\n\n')):
            story.append(paragraph(part, sty))

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=58, bottomMargin=55, allowSplitting=0,
                        title='自拟专题深度复核报告', author='晓组织')
doc.build(story, onFirstPage=page_frame, onLaterPages=page_frame)
print(OUT)
