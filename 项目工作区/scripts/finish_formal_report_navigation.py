"""Add navigation and correct the source-page folio after report assembly."""
from pathlib import Path
import pymupdf
from io import BytesIO
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parents[2]
report = root / '交付文件/最终提交材料/报告/百年圣火_正式报告.pdf'
font = Path('C:/Windows/Fonts/simhei.ttf')
ink = (0.09, 0.23, 0.28)

def match_cover_to_paper(doc, page):
    image_info, = page.get_image_info(xrefs=True)
    xref = image_info['xref']
    paper = page.get_pixmap().pixel(35, 500)
    with Image.open(BytesIO(doc.extract_image(xref)['image'])) as original:
        chart = original.convert('RGB')
    old_paper = chart.getpixel((0, 0))
    if old_paper != paper:
        lut = [max(0, min(255, value + target - source))
               for source, target in zip(old_paper, paper) for value in range(256)]
        stream = BytesIO()
        chart.point(lut).save(stream, format='PNG')
        page.replace_image(xref, stream=stream.getvalue())

    blocks = [b for b in page.get_text('blocks') if 150 < b[1] < 277]
    if not blocks or blocks[0][0] > 60:
        return
    summary = ''.join(b[4].replace('\n', '') for b in blocks if b[1] < 215)
    route = ''.join(b[4].replace('\n', '') for b in blocks if b[1] >= 215)
    page.add_redact_annot(pymupdf.Rect(44, 154, 551, 280), fill=False)
    page.apply_redactions(images=0, graphics=0)
    pdfmetrics.registerFont(TTFont('CoverSummary', str(font)))
    style = ParagraphStyle('cover', fontName='CoverSummary', fontSize=10.5,
                           leading=16.5, firstLineIndent=21, wordWrap='CJK',
                           textColor=ink)
    stream = BytesIO()
    overlay = canvas.Canvas(stream, pagesize=(page.rect.width,page.rect.height))
    y = page.rect.height - 159
    for text in (summary, route):
        paragraph = Paragraph(escape(text), style)
        _, height = paragraph.wrap(491, 120)
        y -= height
        paragraph.drawOn(overlay,49,y)
        y -= 13
    assert y > page.rect.height - 285
    overlay.save()
    with pymupdf.open(stream=stream.getvalue(), filetype='pdf') as stamp:
        page.show_pdf_page(page.rect,stamp,0)


def publish():
    candidate = report.with_suffix('.tmp.pdf')
    with pymupdf.open(report) as doc:
        assert len(doc) == 20
        cover = doc[0]
        match_cover_to_paper(doc, cover)
        groups = (
            ('任务一  数据体检', '统计单位与质量检查', 3),
            ('任务二  百年全景', '规模、代表团、女性与项目', 4),
            ('任务三  专题深挖', '口径检验与历史反例', 8),
            ('任务四  开放创作', '洛杉矶预测与回测', 11),
        )
        if '按任务阅读' not in cover.get_text():
            cover.insert_font(fontname='ReviewCN', fontfile=str(font))
            cover.insert_text((49, 308), '按任务阅读', fontname='ReviewCN', fontsize=12, color=ink)
            for i, (title, description, number) in enumerate(groups):
                left = 49 + i * 124
                bounds = pymupdf.Rect(left, 322, left + 116, 378)
                cover.draw_rect(bounds, color=(.74,.81,.82), fill=(.92,.95,.95), width=.6)
                cover.insert_text((left + 7, 339), title, fontname='ReviewCN', fontsize=10, color=ink)
                cover.insert_text((left + 7, 354), description, fontname='ReviewCN', fontsize=8, color=ink)
                cover.insert_text((left + 7, 368), f'P. {number:02d}', fontsize=8, color=ink)
                cover.insert_link({'kind':pymupdf.LINK_GOTO,'from':bounds,'page':number-1,'to':pymupdf.Point(0,0)})
        bookmarks = doc.get_toc()
        if all(level == 1 for level,_,_ in bookmarks):
            names = {3:'任务一 · 数据体检',4:'任务二 · 百年全景',8:'任务三 · 口径与机制',
                     11:'任务四 · 开放创作',13:'任务三 · 专题补充',18:'结论与复核资料'}
            toc = []
            for _, title, page in bookmarks:
                if page in names:
                    toc.append([1,names[page],page])
                if page == 6:
                    title = '女性参赛、获奖与项目供给'
                toc.append([1 if page < 3 else 2,title,page])
            doc.set_toc(toc)
        source = doc[18]
        for rect in source.search_for('20'):
            if rect.y0 > 790 and rect.x0 > 510:
                source.add_redact_annot(rect, fill=False)
                source.apply_redactions(images=0, graphics=0)
                source.insert_text((rect.x0,rect.y1-2), '19', fontsize=8, color=ink)
                break
        doc.save(candidate, garbage=3, deflate=True)
    with pymupdf.open(candidate) as doc:
        assert len(doc)==20 and len(doc[0].get_links())>=4
        assert any(l[1]=='任务二 · 百年全景' and l[2]==4 for l in doc.get_toc())
        assert any(r.y0>790 and r.x0>510 for r in doc[18].search_for('19'))
        doc[0].get_pixmap().save(root/'项目工作区/outputs/formal-report-navigation-qa.png')
    candidate.replace(report)

if __name__ == '__main__':
    publish()
