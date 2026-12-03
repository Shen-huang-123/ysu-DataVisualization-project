"""Restore the official cover after the final editorial pass."""
from copy import deepcopy
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from answer_video_link import set_video_link

root = Path(__file__).resolve().parents[2]
answer = root / '交付文件/最终提交材料/数说奥运_晓组织_正式答卷.docx'
template = root / '资料文件/原始资料/数说奥运_答卷模板.docx'

def publish():
    doc, model = Document(answer), Document(template)
    old = doc.paragraphs
    abstract = next(p for p in old if p.text == '摘要')
    values = {
        3: next(p.text.split('：', 1)[1] for p in old if p.text.startswith('参赛队名称：')),
        5: next(p.text for p in old if p.text.startswith('张子涵，')),
        6: next(p.text for p in old if p.text.startswith('陈旭，')),
        7: next(p.text.split('：', 1)[1] for p in old if p.text.startswith(('使用工具：','使用的分析工具'))),
        8: '36 个自然日（2026 年 10 月 29 日至 12 月 3 日，含首尾）',
        9: next(p.text.split('：', 1)[1] for p in old if p.text.startswith('作品视频链接')),
    }
    first_pass = len(doc.sections) == 1
    for paragraph in old[:next(i for i, p in enumerate(old) if p._p is abstract._p)]:
        paragraph._p.getparent().remove(paragraph._p)
    for i in range(10):
        node = deepcopy(model.paragraphs[i]._p)
        abstract._p.addprevious(node)
        paragraph = Paragraph(node, doc)
        if i not in values:
            continue
        for link in node.xpath('./w:hyperlink'):
            node.remove(link)
        for run in paragraph.runs:
            if not run.bold:
                run.text = ''
        if i == 8:
            label = next(run for run in paragraph.runs if run.bold and run.text.startswith('共计耗费时间'))
            label.text = '共计耗费时间：'
        run = paragraph.add_run(values[i])
        run.bold = False
    split = abstract.insert_paragraph_before()
    section = deepcopy(model.sections[0]._sectPr)
    for element in list(section):
        if element.tag in {qn('w:headerReference'), qn('w:footerReference')}:
            section.remove(element)
    split._p.get_or_add_pPr().append(section)
    # Keep official section heading formatting in the answer body.
    model_headings = {p.text: p for p in model.paragraphs if p.text.startswith(('Ⅰ','Ⅱ','Ⅲ','Ⅳ','附：'))}
    for p in doc.paragraphs:
        if p.text in model_headings:
            src = model_headings[p.text]
            for child in list(p._p):
                p._p.remove(child)
            for child in src._p:
                p._p.append(deepcopy(child))
    if first_pass:
        for shape in doc.inline_shapes:
            shape.width = round(shape.width * .92)
            shape.height = round(shape.height * .92)
    for paragraph in doc.paragraphs:
        if paragraph.text.startswith('时间边界诊断：'):
            indent = paragraph._p.get_or_add_pPr().get_or_add_ind()
            indent.attrib.pop(qn('w:hanging'), None)
            indent.attrib.pop(qn('w:hangingChars'), None)
            indent.set(qn('w:firstLine'), '440')
            indent.set(qn('w:firstLineChars'), '200')
    set_video_link(doc)
    doc.save(answer)

if __name__ == '__main__':
    publish()

