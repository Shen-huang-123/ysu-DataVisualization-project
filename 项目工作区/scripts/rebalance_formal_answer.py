"""Add task two ranking evidence and rebalance the formal answer after cover formatting."""
import csv
import gzip
from collections import Counter, defaultdict
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt

root = Path(__file__).resolve().parents[2]
delivery = root / '交付文件'
answer = delivery / '最终提交材料/数说奥运_晓组织_正式答卷.docx'
label = '逐届获奖记录排名切片'

def publish():
    doc = Document(answer)
    if any(p.text == label for p in doc.paragraphs):
        return
    anchor = next(p for p in doc.paragraphs if p.text.startswith('B．国家兴衰'))
    years = (1896, 1952, 1984, 2008, 2024)
    counts = defaultdict(Counter)
    source = next((delivery / '任务一_数据体检').rglob('归一数据*.gz'))
    with gzip.open(source, 'rt', encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            year = int(row['Year'])
            if year in years and row['include_main']=='True' and row['is_medal']=='True':
                counts[year][row['NOC']] += 1
    title = anchor.insert_paragraph_before(label)
    title.paragraph_format.page_break_before = True
    title.runs[0].bold = True
    anchor.insert_paragraph_before('选取早期、战后、抵制潮、北京奥运与巴黎奥运五个届次，按各代表团当届获奖运动员记录总条数降序排列。并列采用同名次，下一名跳号。括号内为记录条数，团体项目含多名成员记录，主分析排除1906年。')
    table = doc.add_table(rows=0, cols=2)
    table.style = 'Table Grid'
    for year in years:
        ordered = sorted(counts[year].items(), key=lambda item: (-item[1], item[0]))
        entries = []
        for i, (code, count) in enumerate(ordered):
            rank = 1 + sum(n > count for n in counts[year].values())
            if rank > 3:
                break
            entries.append(f'{rank} {code}（{count}）')
        cells = table.add_row().cells
        cells[0].text = str(year)
        cells[1].text = '　'.join(entries)
    anchor._p.addprevious(table._tbl)
    anchor.insert_paragraph_before('同一代表团在榜单中的位置取决于当届参赛覆盖和获奖记录结构。比较不同年代时，可把本表与图 A1 的代表团数、前五份额对读。五个届次用于观察排名变化，完整届次可在交互总览按年份复核。')
    c = next(p for p in doc.paragraphs if p.text.startswith('C．她的奥运'))
    c.paragraph_format.page_break_before = False
    h = c.insert_paragraph_before('代表团轨迹细读：东亚三队')
    h.paragraph_format.page_break_before = True
    h.runs[0].bold = True
    image = c.insert_paragraph_before()
    image.add_run().add_picture(str(delivery/'任务二_百年全景/04_核心图表/B_东亚三队份额轨迹.png'), width=Inches(6))
    c.insert_paragraph_before('图 B3｜中国、日本和韩国逐届获奖记录份额。分母为当届全部获奖运动员记录，排除1906年。')
    c.insert_paragraph_before('先沿图 B1 辨认长期路径，再用本图对照同届变化。中国2008年主办届约占9.0%，2024年约占7.4%。主办届高点可结合 B 节合成对照进一步核对，单靠曲线峰值无法区分主场、项目结构与同期参赛变化。')
    in_topics = False
    for paragraph in doc.paragraphs:
        if paragraph.text.startswith('Ⅲ'):
            in_topics = True
        elif paragraph.text.startswith('Ⅳ'):
            break
        if in_topics:
            for drawing in paragraph._p.xpath('.//wp:inline'):
                for extent in drawing.xpath('./wp:extent | .//a:xfrm/a:ext'):
                    for attr in ('cx','cy'):
                        extent.set(attr, str(round(int(extent.get(attr)) * .78)))
            paragraph.paragraph_format.space_after = Pt(3)
    doc.save(answer)

if __name__ == '__main__':
    publish()
