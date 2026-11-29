from evidence_guard import presentation_html
from task3_flagship_figures import flagship_figures, host_sensitivity_figure, medal_rank_figure
from pathlib import Path
from bs4 import BeautifulSoup
from html import escape
import os,re
import csv
ROOT=Path(__file__).resolve().parents[2];delivery=ROOT/'交付文件'
folder=delivery/'任务三_专题深挖';source=folder/'三篇旗舰专题_研究闭环.md';out=source.with_suffix('.html')
template=delivery/'任务二_百年全景/07_结论压力测试/结论压力测试_完整方法.html'
s=BeautifulSoup(template.read_text('utf8'),'html.parser');s.main.clear();s.title.string='三篇旗舰专题｜研究闭环'
for n in s.select('[href],[src]'):
 for attr in ['href','src']:
  value=n.get(attr,'')
  if not value or value.startswith(('#','http','data:')):continue
  file,sep,query=value.partition('?');n[attr]=Path(os.path.relpath(template.parent/file,folder)).as_posix()+(sep+query if sep else '')
def inline(t):
 t=escape(t)
 t=re.sub(r'`([^`]+)`',r'<code>\1</code>',t)
 t=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',t)
 return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',t)
figures=flagship_figures(delivery)
lines=source.read_text('utf-8-sig').splitlines();blocks=[];i=0
while i<len(lines):
 line=lines[i]
 if not line.strip() or line.startswith('<!--'):i+=1;continue
 if line.startswith('|'):
  table=[]
  while i<len(lines) and lines[i].startswith('|'):
   cells=[c.strip() for c in lines[i].strip('|').split('|')];i+=1
   if all(re.fullmatch(r':?-+:?',c) for c in cells):continue
   table.append(cells)
  blocks.append('<div class="supp-table" role="region" tabindex="0" aria-label="专题结果对照表"><table><thead><tr>'+''.join('<th scope="col">'+inline(c)+'</th>' for c in table[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in row)+'</tr>' for row in table[1:])+'</tbody></table></div>');continue
 image=re.fullmatch(r'!\[(.+)\]\((.+)\)',line)
 if image:
  alt,path=map(escape,image.groups())
  if path.endswith('/S2_双口径排名重排.png'):
   blocks.append(medal_rank_figure(delivery))
   i+=1
   continue
  if path.endswith('/主场来源敏感性.png'):
   blocks.append(host_sensitivity_figure(delivery))
   i+=1
   continue
  if path.endswith('/冠军延续来源敏感性.png'):
   chart = figures[2].replace('<figure class="rc-evidence">','<figure class="rc-evidence" id="dynasty-intervals">',1)
   data = 'S3_冠军的保质期/11_历史来源敏感性/固定队列三方案复算.csv'
   blocks.append(chart.replace('</figure>',f'<a href="{data}">下载固定队列复算 CSV</a></figure>'))
   i+=1
   continue
  blocks.append(f'<figure style="margin:1.5rem 0"><a href="{path}"><img src="{path}" alt="{alt}" style="display:block;max-width:100%;height:auto"></a><figcaption>{alt}</figcaption></figure>')
  i+=1
  continue
 if line.startswith('- '):
  items=[]
  while i<len(lines) and lines[i].startswith('- '):items.append('<li>'+inline(lines[i][2:])+'</li>');i+=1
  blocks.append('<ul>'+''.join(items)+'</ul>');continue
 m=re.match(r'^(#{1,6}) (.*)',line)
 if m:
  anchors={'足球、水球一起剔除后，西班牙还差几位？':'football-water-polo',
           '固定五队后，换统计单位会让巴西结果变号吗？':'brazil-fixed-controls',
           '随机抽 50 项，和实际保留的 50 项相比怎样？':'dynasty-same-size'}
  anchor=f' id="{anchors[m[2]]}"' if m[2] in anchors else ''
  blocks.append(f'<h{len(m[1])}{anchor}>{inline(m[2])}</h{len(m[1])}>')
 else:
  blocks.append('<p>'+inline(line)+'</p>')
 i+=1
content='<article class="method-reading"><nav class="method-actions"><a href="统一中文入口/index.html#research-closure">← 返回专题深挖</a><a href="三篇旗舰专题_研究闭环.md" download>下载 Markdown 原文 ↓</a></nav><p class="flagship-kicker">专题深挖 / 三篇旗舰专题 · 研究闭环</p>'+''.join(blocks)+'</article>'
s.main.append(BeautifulSoup(content,'html.parser'))
# Structure the complete source into navigable research chapters.
article=s.select_one('.method-reading')
chapters=[]
current=None
for node in list(article.children):
 if getattr(node,'name',None)=='h2':
  current=s.new_tag('section',attrs={'class':'flagship-chapter','id':f'chapter-{len(chapters)+1}'})
  node.insert_before(current)
  chapters.append(current)
 if current is not None and node is not current:
  current.append(node.extract())
for chapter,figure in zip(chapters,figures[:2]):
 chapter.h2.insert_after(BeautifulSoup(figure,'html.parser'))
s.head.append(s.new_tag('link',rel='stylesheet',href='../共享组件/research-closure.css?v=3'))
for paragraph in article.select('p'):
 strong=paragraph.find('strong',recursive=False)
 if strong and paragraph.contents[0] is strong:
  paragraph['class']=['argument-row']
  label=s.new_tag('span',attrs={'class':'argument-label'})
  label.append(strong.extract())
  body=s.new_tag('span',attrs={'class':'argument-copy'})
  for child in list(paragraph.contents):body.append(child.extract())
  paragraph.append(label);paragraph.append(body)
 elif paragraph.get_text().startswith('证据：'):
  paragraph['class']=['chapter-evidence']
rail=s.new_tag('nav',attrs={'class':'flagship-chapters','aria-label':'三篇旗舰专题'})
topics=(
 ('S2','口径的魔力','西班牙从第 15 到第 5'),
 ('S1','东道主效应','巴西的两种比较方向相反'),
 ('S7','冠军延续','排除后 50 项的区间跨零'),
)
for i,(code,label,finding) in enumerate(topics,1):
 a=s.new_tag('a',href=f'#chapter-{i}')
 a.append(BeautifulSoup(f'<span class="flagship-topic-code">{code}</span>'
                        f'<strong>{label}</strong><span class="flagship-topic-finding">{finding}</span>',
                        'html.parser'))
 rail.append(a)
hero=s.new_tag('header',attrs={'class':'flagship-hero'})
article.insert(0,hero)
for node in list(article.children):
 if node is hero:continue
 if node is chapters[0]:break
 hero.append(node.extract())
hero.h1.string='三篇旗舰专题'
hero.select_one('.flagship-kicker').string='03 专题深挖 · 研究闭环'
lead=hero.h1.find_next_sibling('p')
lead['class']=['flagship-lead']
source_routes=lead.find_next_sibling('p')
if source_routes and source_routes.get_text().startswith('现场讲解可直接打开'):
 source_routes.decompose()
strap=s.new_tag('p',attrs={'class':'flagship-strap'})
strap.string='让结论经过反例，再接受检验。'
hero.h1.insert_after(strap)
hero.append(rail)
s.body['class']=s.body.get('class',[])+['flagship-reading']
s.head.append(s.new_tag('link',rel='stylesheet',href='../共享组件/flagship-reading.css?v=5'))
for a in s.select('#xz-nav .xz-links a'):
 a.attrs.pop('aria-current',None)
 if a.get('href','').endswith('统一中文入口/index.html'):a['aria-current']='page'
for code in s.main.select('code'):
 if code.get_text().endswith('未决证据影响报告.md'):
  a=s.new_tag('a',href=code.get_text()[:-3]+'.html');a.string='阅读未决证据影响报告';code.replace_with(a)
# Attach the source rows at the three evidence destinations.
proofs = {
 'football-water-polo': ('S2_口径的魔力/02_数据表/S2_西班牙足球水球联合剔除.csv',
                        (0, 1, 2), '西班牙的具体名次', ''),
 'brazil-fixed-controls': ('S1_东道主效应/01_来源与口径敏感性/巴西固定比较队三组核验.csv',
                          (0, 1, 4, 5, 6, 7), '巴西三组比较及参照值',
                          '差值统一用百分点。五队参照是同期份额变化；合成参照是主办届份额。'),
 'dynasty-same-size': ('S3_冠军的保质期/11_历史来源敏感性/固定队列三方案复算.csv',
                       (0, 1, 2, 5, 6, 7), '固定 113 项与保留 50 项',
                       '点估计及区间单位为百分点。95% 区间按小项成组计算。'),
}
for anchor, (path, cols, title, note) in proofs.items():
 with (folder/path).open(encoding='utf-8-sig', newline='') as file:
  headings, *records = csv.reader(file)
 def cell(value):
  return f'{float(value):.2f}' if re.fullmatch(r'-?\d+\.\d+',value) else escape(value or '—')
 header=''.join(f'<th scope="col">{escape(headings[i])}</th>' for i in cols)
 rows=''.join('<tr>'+''.join(f'<td>{cell(record[i])}</td>' for i in cols)+'</tr>' for record in records)
 block=(f'<div class="supp-table" role="region" tabindex="0" aria-label="{title}">'
        f'<table><caption>{title}</caption><thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table></div>'
        f'<p>{note} <a href="{path}" download>下载对应结果 CSV</a></p>')
 heading=s.find(id=anchor)
 heading.insert_after(BeautifulSoup(block,'html.parser'))
 heading['style']='scroll-margin-top: 7rem'
out.write_text(str(s),'utf8')
for p in presentation_html(delivery):
 if p==out:continue
 text=p.read_text('utf8')
 if '三篇旗舰专题_研究闭环.md' not in text:continue
 doc=BeautifulSoup(text,'html.parser');changed=False
 for a in doc.select('a[href]'):
  if not a.has_attr('download') and a['href'].endswith('三篇旗舰专题_研究闭环.md'):
   a['href']=a['href'][:-3]+'.html';changed=True
 if changed:p.write_text(str(doc),'utf8')
