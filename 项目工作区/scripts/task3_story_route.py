from html import escape
import json
import os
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
            '<p class="rc-lead">先校准奖牌的统计单位，再看谁有机会参赛和获奖，最后追问优势能否延续。 <a href="../十专题深度核验.html#evidence-index">查阅证据索引</a></p>'
            f'<div class="ten-topic-groups">{"".join(body)}</div></section>')


READING = {
    'S1':('1964—2024 的 9 个选定主办案例','获奖运动员行份额，以同届全场获奖行为分母','先比前届，再比匹配队同期变化。两者都用百分点，分别回答自身变化和相对变化。','S1_东道主效应/host_summary.csv'),
    'S2':('巴黎 2024，两榜均按金、银、铜排序','官方小项奖牌与获奖运动员记录分开计量','先看同队连线，再核对团队人数和全榜重排。2008、2012、2016 年的相关性来自历史代理。','S2_口径的魔力/02_数据表/S2_2024双口径完整排名.csv'),
    'S3':('1976、1980、1984、1988 年','赛题中实际出现的代表团代码','交替看参赛总数和前届出现、本届缺席的名单。缺席原因需逐队核证。','S3_地缘政治的投影/分析数据.json'),
    'S4':('夏奥历史中的 7 个选定代表团案例','获奖运动员行与每千条参赛记录的获奖行','先核对每千参赛行的分母，再看获奖记录是否集中在同一项运动。七队是选定案例。','S4_小代表团的大突破/分析数据.json'),
    'S5':('1896 与 2024 年夏奥','每百条参赛记录中有多少获奖行','把总量和占比分开读。早期项目构成与数据覆盖差异会影响首届比率。','S5_奖牌的通货膨胀/分析数据.json'),
    'S6':('1896—2024 年夏奥赛题记录','原始姓名字符串和选手编号分组','先看跨越 60 年的姓名组，再核对一号多名。图中的警报只用于定位待核候选。','S6_王者与传奇/分析数据.json'),
    'S7':('全样本比较截至 2016 年；固定队列对照 1964—1976 与 1996—2016','相邻实际举办届次的同名小项金牌归属','先看小项是否持续举办，再核对代表团是否连续获金。历史小项采用代理，2020 起原始小项标签泛化。','S3_冠军的保质期/11_历史来源敏感性/固定队列三方案复算.csv'),
    'S8':('1900 与 2024 年夏奥','女性获奖行除以全部获奖行，女性参赛行除以全部参赛行','判断 2024 年的百分点差前，先认清两条线各自的分母。','S8_她们登上领奖台/分析数据.json'),
    'S9':('1896—2024 年夏奥','归一运动大类及其在赛题中有记录的届次','主图选列 14 类。15 类是最后出现时间不晚于 2016 年的全量计数，补充报告的 17 类按 2024 年无记录计。最后出现日期用于描述赛题记录。','S9_消失的赛场/分析数据.json'),
    'S10':('全史与 2016、2024 年切片','前三运动的获奖行占所选范围全部获奖行的份额','换届次时分母随之变化；团队项目的每位获奖成员分别计行。','S10_奖牌藏在哪些项目/分析数据.json'),
}

COMPARISONS = {
    'S5':('1896 与 2024 年获奖行占参赛行（%）',[(1,'1896'),(2,'2024')]),
    'S8':('1900 与 2024 年女性获奖行占比（%）',[(0,'1900'),(1,'2024')]),
    'S10':('2016 与 2024 年前三运动的获奖行份额（%）',[(1,'2016'),(2,'2024')]),
}


def reading_block(code, metrics):
    period,unit,guide,source = READING[code]
    figure = ''
    if code in COMPARISONS:
        title,rows=COMPARISONS[code]
        bars=[]
        for index,label in rows:
            printed=metrics[index]['value']
            fraction=float(printed.removesuffix('%'))
            assert 0<=fraction<=100
            bars.append(f'<li><span>{label}</span><strong>{printed}</strong>'
                        f'<span class="review-bar-track" aria-hidden="true"><i style="width:{fraction}%"></i></span></li>')
        figure=(f'<figure class="review-comparison"><figcaption>{title}</figcaption>'
                '<div class="review-bar-axis" aria-hidden="true"><span>0%</span><span>100%</span></div>'
                f'<ul>{"".join(bars)}</ul></figure>')
    return (f'<div class="review-chart-guide"><p><strong>范围</strong> {period}。排除 1906。'
            f'<br><strong>单位</strong> {unit}。</p>{figure}<p><strong>读图</strong> {guide}</p>'
            f'<a href="{source}">下载专题复核数据</a></div>')


def publish_chart_guides(task):
    source=task/'十专题深度核验.json'
    topics=json.loads(source.read_text(encoding='utf-8'))
    for extension in ('html','md'):
        path=task/f'十专题深度核验.{extension}'
        text=path.read_text(encoding='utf-8')
        text=re.sub(r'<!-- CHART_GUIDE_START -->.*?<!-- CHART_GUIDE_END -->\n?', '',text,flags=re.S)
        for topic in topics:
            code=topic['code']
            period,unit,guide,data=READING[code]
            if extension=='html':
                section=re.search(r'<section\b[^>]*\bid=[\x22\x27]'+code+r'[\x22\x27][^>]*>',text)
                assert section,code
                at=text.index('</div>',section.end())+len('</div>')
                body=reading_block(code,topic['metrics'])
            else:
                at=text.index('\n',text.index(f'## {code}｜'))+1
                body=(f'\n**范围。** {period}。排除 1906。\n\n**单位。** {unit}。'
                      f'\n\n**读图。** {guide} [下载专题复核数据]({data})\n')
            text=text[:at]+f'<!-- CHART_GUIDE_START -->{body}<!-- CHART_GUIDE_END -->\n'+text[at:]
        path.write_text(text,encoding='utf-8')


def publish_topic_scopes(task):
    topics=json.loads((task/'十专题深度核验.json').read_text(encoding='utf-8'))
    start,end='<!-- TOPIC_SCOPE_START -->','<!-- TOPIC_SCOPE_END -->'
    for topic in topics:
        code=topic['code']
        page=task/topic['source']
        period,unit,guide,source=READING[code]
        def relative(target):
            return Path(os.path.relpath(task/target,page.parent)).as_posix()
        text=page.read_text(encoding='utf-8')
        text=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\n?', '',text,flags=re.S)
        if code not in FLAGSHIPS and 'id="topic-main-chart"' not in text:
            text,count=re.subn(r'<section class="viz"', '<section id="topic-main-chart" class="viz"', text, count=1)
            assert count, page
        marker='<!-- DEPTH_EXTENSION_START -->'
        if marker not in text:
            marker='</body>'
        assert marker in text,page
        block=(f'{start}<div role="region" class="topic-publication-scope" aria-label="统计口径与复核">'
               f'<p><strong>范围</strong> {escape(period)}。排除 1906。<br>'
               f'<strong>单位</strong> {escape(unit)}。</p><p>{escape(guide)}</p>'
               f'<a href="{escape(relative(source))}">下载复核数据</a> · '
               f'<a href="{escape(relative(REVIEW))}#{code}">查看读数与证据边界</a></div>{end}\n')
        text=text.replace(marker,block+marker,1)
        stylesheet=relative('../共享组件/research-closure.css')
        text=re.sub(r'<link[^>]*href=["\x27][^"\x27]*research-closure\.css[^"\x27]*["\x27][^>]*>', '',text)
        text=text.replace('</head>',f'<link rel="stylesheet" href="{stylesheet}?v=11"></head>',1)
        page.write_text(text,encoding='utf-8')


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
            links.append(f'<a class="ten-topic-next" href="#{following[0]}">下一站：{escape(following[1])} →</a>')
        else:
            links[-1]=f'<a class="ten-topic-next" href="{PORTAL}">回到任务三路线 →</a>'
        summary = STAGE_ENDS.get(code)
        overview = f'<p class="ten-topic-summary"><strong>本段小结</strong> {escape(summary)}</p>' if summary else ''
        if code in FLAGSHIPS:
            caption,anchor=FLAGSHIPS[code]
            links.insert(0,f'<a class="ten-topic-proof" href="三篇旗舰专题_研究闭环.html#{anchor}">主讲证据：{caption}</a>')
        closing = CLOSING if i==len(STOPS)-1 else ''
        nav=(f'{begin}{overview}{closing}<nav class="ten-topic-step" aria-label="第 {i+1} 站，共十站">'
             f'<p><span class="ten-topic-position">第 {i+1} / 10 站</span>{flagship_tag(code)}<span class="ten-topic-transition">{escape(transition)}</span></p><div>{"".join(links)}</div></nav>{end}')
        match=re.search(r'<section\b[^>]*\bid=[\x22\x27]'+code+r'[\x22\x27][^>]*>',text)
        assert match,code
        close=text.index('</section>',match.end())
        text=text[:close]+nav+text[close:]
    begin,end='<!-- EVIDENCE_INDEX_START -->','<!-- EVIDENCE_INDEX_END -->'
    text=re.sub(re.escape(begin)+r'.*?'+re.escape(end),'',text,flags=re.S)
    topics={item['code']:item for item in json.loads((task/'十专题深度核验.json').read_text(encoding='utf8'))}
    entries=[]
    for code,name,_ in STOPS:
        topic=topics[code]
        chart={
            'S1': '三篇旗舰专题_研究闭环.html#host-sensitivity-figure',
            'S2': '三篇旗舰专题_研究闭环.html#s2-medal-ranks',
            'S7': '三篇旗舰专题_研究闭环.html#dynasty-intervals',
        }.get(code, topic['source']+'#topic-main-chart')
        data=READING[code][3]
        if code in FLAGSHIPS:
            _,anchor=FLAGSHIPS[code]
            proof=f' · <a href="三篇旗舰专题_研究闭环.html#{anchor}">直接看结果表</a>'
        else:
            proof=''
        entries.append(f'<li><h3><a href="#{code}">{code} {escape(name)}</a></h3>'
                       f'<p>{escape(topic["counterexample"])}</p>'
                       f'<p><strong>边界</strong> {escape(topic["boundary"])}</p>'
                       f'<p><a href="{escape(chart)}">查看主图</a> · <a href="{escape(data)}" download>下载复核数据</a>{proof}</p></li>')
    index=(f'{begin}<details id="evidence-index" class="evidence-index" open><summary>十专题证据索引</summary>'
           f'<p>按问题跳查：<a href="#S1">固定参照后换口径</a> · <a href="#S2">换计数后看排名</a> · <a href="#S7">换来源后看区间</a></p>'
           f'<ol>{"".join(entries)}</ol></details>{end}')
    first=re.search(r'<section\b[^>]*\bid=["\x27]'+STOPS[0][0]+r'["\x27][^>]*>',text)
    assert first
    text=text[:first.start()]+index+text[first.start():]
    text,count=re.subn(r'research-closure\.css\?v=\d+','research-closure.css?v=11',text)
    if not count:
        text=text.replace('</head>','<link rel="stylesheet" href="../共享组件/research-closure.css?v=11"></head>',1)
    path.write_text(text,encoding='utf-8')
    publish_chart_guides(task)
    publish_topic_scopes(task)


if __name__ == '__main__':
    publish_review_route()
