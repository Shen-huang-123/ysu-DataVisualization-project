from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT/'交付文件/任务三_专题深挖'
PORTAL = '统一中文入口/index.html#ten-topic-route'
REVIEW = '十专题深度核验.html'

GROUPS = (
    ('奖牌在数什么','统计单位会改变看到的奖牌格局。弄清楚数的是什么，下一段再问谁实际进入了比较。',(
        ('S2','口径的魔力','从同一届的两张奖牌榜开始，厘清一枚小项奖牌和一条获奖记录的区别。'),
        ('S5','奖牌的通货膨胀','统计单位厘清后，再看历届的奖牌记录为什么随着赛事规模扩大。'),
        ('S10','奖牌藏在哪些项目','总量扩大之后，追问新增的奖牌机会分布在哪些运动。'),
    )),
    ('谁能参加、谁能获奖','参赛构成和比较对象会改变对代表团表现的解释。若要把比较延长到多届，还要核对身份和项目。',(
        ('S1','东道主效应','项目机会有差异，主办届的表现就要结合全场分母和比较队来读。'),
        ('S3','地缘政治的投影','比较代表团之前，再核对抵制、缺席和历史身份怎样改变同届参赛构成。'),
        ('S4','小代表团的大突破','把参赛规模放回比较，区分小代表团偶尔获奖和持续在优势项目得分。'),
    )),
    ('优势能否延续','判断优势是否延续，要先确认代表团身份和比赛小项在各届之间可比。最后回到开场，合在一起检查计数、参照和项目。',(
        ('S6','王者与传奇','从团队优势落到个人，先核对同名、异名与 ID，确认纪录究竟属于谁。'),
        ('S8','领奖台上的她们','由可核对的个人记录回到总体，比较女性参赛与获奖结构的变化。'),
        ('S9','消失的赛场','再看承载这些纪录的项目本身如何更替，识别赛程变化带来的断点。'),
        ('S7','冠军的保质期','最后固定一批持续举办的小项，检查去掉项目更替后，代表团卫冕率如何变化。'),
    )),
)
STOPS = tuple(stop for _,_,stops in GROUPS for stop in stops)
assert {code for code,_,_ in STOPS} == {f'S{i}' for i in range(1,11)}


FLAGSHIPS = {
    'S2':('西班牙双口径重排','football-water-polo'),
    'S1':('巴西固定比较队','brazil-fixed-controls'),
    'S7':('固定小项与卫冕率','dynasty-same-size'),
}
STAGE_ENDS = {stops[-1][0]:summary for _,summary,stops in GROUPS}
CLOSING = (
    '<aside class="ten-topic-takeaway" aria-label="全程回看">'
    '<h3>回到开场：怎样判断一支队伍更强？</h3>'
    '<p><strong>先问怎么数。</strong> 巴黎 2024，西班牙按小项奖牌排第 15，按获奖运动员记录排第 5。'
    '这个变化对应两种统计单位和同一金银铜排序规则。</p>'
    '<p><strong>再问跟谁比。</strong> 巴西主办届获奖行份额较前届下降 0.57 个百分点，'
    '扣除五支匹配队同期变化后为 +0.13 个百分点，两个读数回答的比较问题不同。</p>'
    '<p><strong>最后问比较的是哪批项目。</strong> 固定 113 项后，代表团后期卫冕率低 7.37 个百分点。'
    '排除涉及未决记录的系列后，剩余 50 项的 95% 区间跨零。跨届结论应随所用样本一起报告。</p>'
    '<p>现场讲到“更强”或“更持久”时，把统计单位、参照组和可比小项范围与结论一并报出来。</p></aside>'
)


def flagship_tag(code):
    return '<span class="ten-topic-flagship">主讲节点</span>' if code in FLAGSHIPS else ''


def route_section():
    body = []
    for title,summary,stops in GROUPS:
        items=''.join(f'<li><a href="../{REVIEW}#{code}"><span>{code}</span> {escape(name)}</a>{flagship_tag(code)}'
                      f'<p>{escape(transition)}</p></li>' for code,name,transition in stops)
        body.append(f'<div><h3>{escape(title)}</h3><ol>{items}</ol><p class="ten-topic-summary"><strong>本段小结</strong> {escape(summary)}</p></div>')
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
        summary = STAGE_ENDS.get(code)
        overview = f'<p class="ten-topic-summary"><strong>本段小结</strong> {escape(summary)}</p>' if summary else ''
        if code in FLAGSHIPS:
            caption,anchor=FLAGSHIPS[code]
            links.insert(0,f'<a href="三篇旗舰专题_研究闭环.html#{anchor}">主讲证据：{caption}</a>')
        closing = CLOSING if i==len(STOPS)-1 else ''
        nav=(f'{begin}{overview}{closing}<nav class="ten-topic-step" aria-label="第 {i+1} 站，共十站">'
             f'<p>第 {i+1} / 10 站 {flagship_tag(code)} · {escape(transition)}</p><div>{"".join(links)}</div></nav>{end}')
        match=re.search(r'<section\b[^>]*\bid=[\x22\x27]'+code+r'[\x22\x27][^>]*>',text)
        assert match,code
        close=text.index('</section>',match.end())
        text=text[:close]+nav+text[close:]
    text,count=re.subn(r'research-closure\.css\?v=\d+','research-closure.css?v=5',text)
    if not count:
        text=text.replace('</head>','<link rel="stylesheet" href="../共享组件/research-closure.css?v=5"></head>',1)
    path.write_text(text,encoding='utf-8')


if __name__ == '__main__':
    publish_review_route()
