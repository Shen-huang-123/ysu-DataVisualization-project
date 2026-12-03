"""Tighten report pagination after rebalancing the answer."""
from pathlib import Path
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
    # Bound the height of tall inline graphics to leave room for surrounding text.
    for shape in doc.inline_shapes:
        limit = Inches(4.85)
        if shape.height > limit:
            shape.width = round(shape.width * limit / shape.height)
            shape.height = limit
    doc.save(PATH)

if __name__ == '__main__':
    publish()
