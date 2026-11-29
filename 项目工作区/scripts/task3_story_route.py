from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT/'交付文件/任务三_专题深挖'
PORTAL = '统一中文入口/index.html#ten-topic-route'
REVIEW = '十专题深度核验.html'

GROUPS = (
    ('奖牌在数什么',(
        ('S2','口径的魔力','从同一届的两张奖牌榜开始，厘清一枚小项奖牌和一条获奖记录的区别。'),
        ('S5','奖牌的通货膨胀','统计单位厘清后，再看历届的奖牌记录为什么随着赛事规模扩大。'),
        ('S10','奖牌藏在哪些项目','总量扩大之后，追问新增的奖牌机会分布在哪些运动。'),
    )),
    ('谁能参加、谁能获奖',(
        ('S1','东道主效应','项目机会有差异，主办届的表现就要结合全场分母和比较队来读。'),
        ('S3','地缘政治的投影','比较代表团之前，再核对抵制、缺席和历史身份怎样改变同届参赛构成。'),
        ('S4','小代表团的大突破','把参赛规模放回比较，区分小代表团偶尔获奖和持续在优势项目得分。'),
    )),
    ('优势能否延续',(
        ('S6','王者与传奇','从团队优势落到个人，先核对同名、异名与 ID，确认纪录究竟属于谁。'),
        ('S8','领奖台上的她们','由可核对的个人记录回到总体，比较女性参赛与获奖结构的变化。'),
        ('S9','消失的赛场','再看承载这些纪录的项目本身如何更替，识别赛程变化带来的断点。'),
        ('S7','冠军的保质期','最后固定一批持续举办的小项，检查去掉项目更替后，代表团卫冕率如何变化。'),
    )),
)
STOPS = tuple(stop for _,stops in GROUPS for stop in stops)
assert {code for code,_,_ in STOPS} == {f'S{i}' for i in range(1,11)}


def route_section():
    body = []
    for title,stops in GROUPS:
        items=''.join(f'<li><a href="../{REVIEW}#{code}"><span>{code}</span> {escape(name)}</a>'
                      f'<p>{escape(transition)}</p></li>' for code,name,transition in stops)
        body.append(f'<div><h3>{escape(title)}</h3><ol>{items}</ol></div>')
    return ('<section class="research-closure ten-topic-route" id="ten-topic-route" aria-labelledby="ten-topic-route-title">'
            '<h2 id="ten-topic-route-title">沿十个专题读懂奖牌与优势</h2>'
            '<p class="rc-lead">先校准奖牌的统计单位，再看谁有机会参赛和获奖，最后追问优势能否延续。</p>'
            f'<div class="ten-topic-groups">{"".join(body)}</div></section>')


def publish_review_route(task=TASK):
    path=task/REVIEW
    text=path.read_text(encoding='utf-8')
    begin,end='<!-- TEN_TOPIC_STEP_START -->','<!-- TEN_TOPIC_STEP_END -->'
    text=re.sub(re.escape(begin)+r'.*?'+re.escape(end),'',text,flags=re.S)
    for i,(code,name,transition) in enumerate(STOPS):
        links=[f'<a href="{PORTAL}">查看完整路线</a>']
        if i:
            prior=STOPS[i-1]
            links.insert(0,f'<a href="#{prior[0]}">← 上一站：{escape(prior[1])}</a>')
        if i+1<len(STOPS):
            following=STOPS[i+1]
            links.append(f'<a href="#{following[0]}">下一站：{escape(following[1])} →</a>')
        else:
            links[-1]=f'<a href="{PORTAL}">回到任务三路线 →</a>'
        nav=(f'{begin}<nav class="ten-topic-step" aria-label="第 {i+1} 站，共十站">'
             f'<p>第 {i+1} / 10 站 · {escape(transition)}</p><div>{"".join(links)}</div></nav>{end}')
        match=re.search(r'<section\b[^>]*\bid=[\x22\x27]'+code+r'[\x22\x27][^>]*>',text)
        assert match,code
        close=text.index('</section>',match.end())
        text=text[:close]+nav+text[close:]
    if 'research-closure.css?v=4' not in text:
        text=text.replace('</head>','<link rel="stylesheet" href="../共享组件/research-closure.css?v=4"></head>',1)
    path.write_text(text,encoding='utf-8')


if __name__ == '__main__':
    publish_review_route()
