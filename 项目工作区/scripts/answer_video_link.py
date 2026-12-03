"""Apply the published demonstration URL to the formal answer."""
from copy import deepcopy

from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import RGBColor
from docx.text.run import Run

VIDEO_URL = 'https://www.bilibili.com/video/BV1skk1z8E41/'
PENDING = '□ B站演示视频链接待填写'
COMPLETE = '☑ B站演示视频链接已填写'


def set_video_link(doc):
    paragraph = next(p for p in doc.paragraphs if p.text.startswith('作品视频链接'))
    if not paragraph._p.xpath('./w:hyperlink'):
        value = next(r for r in reversed(paragraph.runs) if r.text)
        link = OxmlElement('w:hyperlink')
        link.set(qn('r:id'), paragraph.part.relate_to(VIDEO_URL, RT.HYPERLINK, is_external=True))
        value._r.addnext(link)
        run = deepcopy(value._r)
        # The initial generator keeps the label and URL in a single run.
        prefix, separator, _ = value.text.partition('：')
        value.text = prefix + separator if value.text.startswith('作品视频链接') else ''
        link.append(run)
        linked = Run(run, paragraph)
        linked.text = VIDEO_URL
        linked.font.underline = True
        linked.font.color.rgb = RGBColor.from_string('245C63')
    for p in doc.paragraphs:
        for run in p.runs:
            if PENDING in run.text:
                run.text = run.text.replace(PENDING, COMPLETE)
