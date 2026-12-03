"""Tighten report pagination after rebalancing the answer."""
from pathlib import Path
from io import BytesIO
from PIL import Image
from docx.oxml.ns import qn
from docx import Document
from docx.shared import Inches

PATH = Path(__file__).resolve().parents[2] / '交付文件/最终提交材料/数说奥运_晓组织_正式答卷.docx'

def publish():
    doc = Document(PATH)
    for p in doc.paragraphs:
        if p.text == '代表团轨迹细读：东亚三队':
            p.paragraph_format.page_break_before = False
            p.paragraph_format.keep_with_next = True
        if p.text.startswith('同一代表团在榜单中的位置'):
            p.runs[0].text = (
                '五届切片可与图 A1 对读。2008与2024年，美国均列第一，获奖记录由317条增至321条。'
                '中国由184条降至168条，排名由第二变为第三，2024年法国以187条居第二。'
                '比较相邻的榜单切片时，应同时查看各队条数与其他代表团的变化。'
                '1984年的高位还须结合抵制潮造成的参赛覆盖变化理解。完整届次可在交互总览逐年复核。'
            )
            for run in p.runs[1:]:
                run.text = ''
    paragraphs = doc.paragraphs
    caption_index = next(i for i, p in enumerate(paragraphs) if p.text.startswith('图 B3｜'))
    refs = paragraphs[caption_index - 1]._p.xpath('.//a:blip')
    if len(refs) != 1:
        raise ValueError('图 B3 应对应一幅独立插图')
    part = doc.part.related_parts[refs[0].get(qn('r:embed'))]
    with Image.open(BytesIO(part.blob)) as original:
        image = original.convert('RGB')
    paper = image.getpixel((0, 0))
    if min(paper) < 230 or max(paper) - min(paper) > 24:
        raise ValueError(f'图 B3 底色超出预期: {paper}')
    if paper != (255, 255, 255):
        lut = [min(255, round(i * 255 / channel)) for channel in paper for i in range(256)]
        output = BytesIO()
        image.point(lut).save(output, format='PNG')
        part._blob = output.getvalue()
    indent = paragraphs[caption_index + 1]._p.get_or_add_pPr().get_or_add_ind()
    indent.set(qn('w:firstLine'), '440')
    indent.set(qn('w:firstLineChars'), '200')
    for paragraph in paragraphs:
        if paragraph.text.startswith('图 IV-1｜旧版本'):
            paragraph.runs[0].text = '预测复核入口见任务四《原项目模型时序核验》，内附同口径中性基准与逐折评分。'
            for run in paragraph.runs[1:]:
                run.text = ''
            paragraph.alignment = None
        if paragraph.text.startswith(('选取早期、战后、抵制潮', '五届切片可与图 A1', '预测复核入口见')):
            indent = paragraph._p.get_or_add_pPr().get_or_add_ind()
            indent.set(qn('w:firstLine'), '440')
            indent.set(qn('w:firstLineChars'), '200')
    # Bound the height of tall inline graphics to leave room for surrounding text.
    for shape in doc.inline_shapes:
        limit = Inches(4.85)
        if shape.height > limit:
            shape.width = round(shape.width * limit / shape.height)
            shape.height = limit
    doc.save(PATH)

if __name__ == '__main__':
    publish()
