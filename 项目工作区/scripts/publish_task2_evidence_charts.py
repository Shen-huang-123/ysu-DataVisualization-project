from pathlib import Path
from html import escape
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from task2_localization import NOC_ZH, SPORT_ZH

TASK = Path(__file__).resolve().parents[2]/'交付文件/任务二_百年全景'
FIG = TASK/'04_核心图表'
READING = TASK/'11_四视角独立交付'
PAPER, BLUE, RED = '#fbfaf6','#236d80','#a03e57'
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':12,'figure.facecolor':PAPER,
                     'axes.facecolor':PAPER,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})

def read(name):
    return pd.read_csv(TASK/'02_数据表'/name,index_col=0)

def canvas():
    fig, ax = plt.subplots(figsize=(10,5.3))
    fig.subplots_adjust(left=.16,right=.94,top=.83,bottom=.23)
    return fig,ax

cases = []

def save(fig,code,name,title,scope,reading,source, *, write_assets):
    assert len(re.findall('[一-龥]',reading)) >= 100
    filename = f'{code}_{name}.png'
    fig.text(.065,.93,title,fontsize=20,weight='bold',color='#193039')
    fig.text(.065,.04,scope,fontsize=10,color='#36555c')
    if write_assets:
        fig.savefig(FIG/filename,dpi=220)
    plt.close(fig)
    cases.append((code,filename,title,scope,reading,source))

def draw(*, write_assets=True):
    cases.clear()
    a=read('A_逐届规模与集中度.csv')
    p=pd.read_csv(TASK/'07_结论压力测试/逐届集中度三口径.csv')
    p=p[p.unit=='运动员获奖行'].set_index('Year')
    fig,ax=canvas()
    rate=100*a.medal_records/a.participation_records
    ax.plot(rate.index,rate,color=BLUE,marker='o',markersize=3)
    ax.set(xlabel='夏奥届次',ylabel='每百条参赛记录中的获奖行',ylim=(0,rate.max()*1.17))
    ax.grid(axis='y',alpha=.24)
    save(fig,'A','参赛规模标准化奖牌记录','每百条参赛记录对应多少获奖行？',
         '1896—2024，排除 1906。参赛与获奖均按运动员记录行。' ,
         '原始获奖记录总量会随着奥运规模变化，这张图用同届全部参赛行作分母，考察每百条参赛记录对应的获奖行数。早期参赛规模较小，记录覆盖也和现代不同，局部高点需要连同当届背景阅读。比率的变化可能同时受到项目数量、团体人数和记录方式的影响。它适合和绝对量图一起读，以区分记录规模的增长与获奖记录密度的变化，也为比较不同年代提供一个共同的度量单位。\n\n把两个端点一起读：1896 年 143 ÷ 380，约每百条 37.6 条；2024 年 2,281 ÷ 14,892，约每百条 15.3 条。获奖行增至约 16 倍，参赛行增至约 39 倍。密度下降来自参赛行增长更快。','../02_数据表/A_逐届规模与集中度.csv',write_assets=write_assets)
    fig,ax=canvas()
    ax.plot(p.index,p.medal_nocs,color=BLUE,label='有获奖记录的队伍')
    ax.plot(p.index,p.effective_nocs,color=RED,label='有效获奖队数')
    ax.legend(frameon=False)
    ax.set(xlabel='夏奥届次',ylabel='代表团数',ylim=(0,None))
    ax.grid(axis='y',alpha=.24)
    save(fig,'A','覆盖与有效队数百年轨迹','有奖队伍数与有效队数如何分开变化？',
         '1896—2024，排除 1906。获奖按运动员行，有效队数为份额平方和的倒数。',
         '青线给出当届至少有一条获奖记录的队伍数，红线把获奖份额分布换算成等份额队伍数。两条线的距离越大，说明许多队已进入获奖范围，但记录仍集中在少数队中。用同一纵轴观察能同时看到覆盖扩大和分布不均匀，也能辨认近期局部反向变化。有效队数对大份额队伍尤其敏感，团体项目的多行记录仍会影响计算，跨届比较时需沿用相同的计量口径。\n\n2016 至 2024 年，获奖代表团从 86 增至 92，但前五份额从约 39.3% 回升到 41.8%，有效队数降到约 18.9。三项指标一起读，可以同时看到获奖覆盖扩大与份额向头部回移。','../07_结论压力测试/逐届集中度三口径.csv',write_assets=write_assets)
    b=read('B_十二代表团逐届份额.csv')
    fig,ax=canvas()
    for team,color in zip(('CHN','JPN','KOR'),(BLUE,RED,'#946c31')):
        sample=b[(b.NOC==team)&(b.index>=1984)]
        ax.plot(sample.index,sample.medal_share*100,label=NOC_ZH[team],color=color,marker='o',markersize=3)
    ax.legend(frameon=False)
    ax.set(xlabel='夏奥届次',ylabel='占当届全部获奖记录的比例（%）',ylim=(0,None))
    save(fig,'B','东亚三队份额轨迹','中、日、韩的份额变化各有节奏',
         '1984—2024，排除 1906。奖牌按获奖运动员行，缺席断开。',
         '三条线在同一比例尺上展示中国、日本和韩国的获奖记录份额。读图可先看每队自己的转折，再比较是否发生在同一届，例如把北京和东京附近的变化放到前后数届观察。分母采用当届全场获奖行，能避免把总量膨胀直接读成相对实力上升。主场、比赛设置和团队项目人数仍会影响份额，局部跃升需要结合项目构成和其他届次解释，不能单靠两点推断长期趋势。\n\n中国在北京 2008 约占 9%，到巴黎 2024 约占 7.4%。先沿中国曲线辨认峰值后的变化，再选同一届纵向比较日本和韩国。横向比较回答转折何时发生，纵向比较回答各队在同一分母下占多少。','../02_数据表/B_十二代表团逐届份额.csv',write_assets=write_assets)
    b=read('B_匹配DID逐案例.csv')
    fig,ax=canvas()
    y=range(len(b))
    ax.scatter(b.change_pp,y,color=BLUE,label='主办队原始变化')
    ax.scatter(b.did_pp,y,color=RED,label='扣除匹配组同期变化')
    for i,(_,r) in enumerate(b.iterrows()):
        ax.hlines(i,r.change_pp,r.did_pp,color='#9ba6a4',zorder=0)
    ax.axvline(0,color='#687d80',lw=.8)
    ax.set_yticks(list(y),[f'{year} {NOC_ZH.get(code,code)}' for year,code in zip(b.index,b.NOC)])
    ax.invert_yaxis()
    ax.set_xlabel('获奖记录份额变化（百分点）')
    ax.legend(frameon=False,loc='lower right')
    save(fig,'B','主场份额匹配前后','主办队的份额变化，扣去同期参照后怎样？',
         '1964—2024 九个主办案例，排除 1906。份额按获奖运动员行，差值为百分点。',
         '每行是一个主办案例，两个点给出主办队自身份额变化和扣除匹配队同期变化后的结果，连线显示参照组如何改变判断。巴西在主办届的原始份额下降，但参照组下降更多，调整结果略高于零。九个案例之间的距离也有差别，表明统一平均值无法概括每个主办队。匹配主要依据主办前表现，未观测的备战投入与资格变化仍可能影响估计，图中结果适合作为关联证据。\n\n巴西从约 3.04% 降至 2.47%，原始变化为 −0.57 个百分点。匹配差分约为 +0.13 个百分点。讲解时一起报出两个结果，正负号改变反映的是比较基准切换。','../02_数据表/B_匹配DID逐案例.csv',write_assets=write_assets)
    c=read('C_女性参与获奖与小项.csv')
    fig,ax=canvas()
    ax.plot(c.loc[:2016].index,c.loc[:2016].women_only_event_units,color=BLUE,marker='o',markersize=3,label='历史 Event 代理')
    ax.scatter([2024],c.loc[[2024],'women_only_event_units'],color=RED,marker='D',label='巴黎官方结构表')
    ax.legend(frameon=False)
    ax.set(xlabel='夏奥届次',ylabel='女子专属小项（项）',ylim=(0,None))
    save(fig,'C','女子专属小项数量轨迹','女子专属小项数量如何增加？',
         '1896—2016 为 Event 代理，2020 留空，2024 用官方结构表。排除 1906。',
         '这张图聚焦女子专属小项数量，呈现赛事设置直接提供的比赛机会。混合小项可以容纳女性参与，所以女子专属小项的数量只覆盖机会的一部分，需要和参赛记录比例一起理解。历史小项根据清洗后的事件标签识别，东京标签泛化后不再适用这套方法，因此留空；巴黎使用官方补充结构表并以独立点显示。两种来源之间的变化应结合口径差异看待，避免把数据来源切换解释成赛程突然变化。\n\n巴黎 329 个小项中有 151 个女子专属小项，占 45.9%。同届女性参赛记录占 49.1%，分母为全部参赛记录。两个比例分别说明赛程设置和参赛记录构成，混合小项也为女性提供参赛机会。','../02_数据表/C_女性参与获奖与小项.csv',write_assets=write_assets)
    c=read('C_2024代表团女性结构.csv').dropna(subset=['gap_pp'])
    fig,ax=canvas()
    ax.scatter(c.medal_records,c.gap_pp,color=BLUE,alpha=.58,s=25)
    ax.set_xscale('log')
    ax.axhline(0,color='#687d80',lw=.8)
    ax.set(xlabel='代表团全部获奖记录（条，对数刻度）',ylabel='女性获奖占比减参赛占比（百分点）')
    for code in ('LTU','BRA','FRA'):
        r=c.loc[code]
        ax.annotate(NOC_ZH[code],(r.medal_records,r.gap_pp),xytext=(6,-10),textcoords='offset points',fontsize=10)
    save(fig,'C','代表团差值与获奖分母','女性占比差需要连同获奖分母一起读',
         '仅巴黎 2024，1906 不在范围内。参赛及获奖按运动员记录行；零获奖队不计算差值。',
         '横轴是代表团全部获奖记录数，采用对数刻度，纵轴是女性获奖占比减去女性参赛占比。相同的百分点差可以对应完全不同的分母，例如立陶宛只有七条获奖记录，固定总数时一条就对应约十四个百分点。点靠近左侧时宜先核对记录数，再从运动构成寻找原因。图上的差值是描述性结果，参赛项目结构、团体成员人数和奖牌分布都可能影响它，不能直接用来判断制度公平或个人获奖概率。\n\n立陶宛女性参赛 25/63，女性获奖 2/7，两者相差 −11.11 个百分点。固定获奖分母为 7 时，若女性获奖行多一条，差值会移到约 +3.17。读这个点时，应把 2/7 和负差值一起读。','../02_数据表/C_2024代表团女性结构.csv',write_assets=write_assets)
    d=read('D_代表项目出现矩阵.csv')
    for i,(title,pattern) in enumerate((
        ('夏奥早期也留下冬季运动的记录','Tug-Of-War|Croquet|Polo|Art Competitions|Figure Skating|Ice Hockey'),
        ('现代运动的出现时间并不相同','Taekwondo|Rugby|Skateboarding|Surfing|Breaking'),
    )):
        subset=d[d.index.str.fullmatch(pattern)]
        assert not subset.empty
        subset=subset.loc[:,[year for year in subset if (int(year)<=1948 if i==0 else int(year)>=1988)]]
        fig,ax=canvas()
        fig.subplots_adjust(left=.22)
        for j,(name,row) in enumerate(subset.iterrows()):
            positions=[k for k,v in enumerate(row) if v]
            ax.scatter(positions,[j]*len(positions),color=BLUE,s=45)
        ax.set_yticks(range(len(subset)),[SPORT_ZH.get(name,name) for name in subset.index])
        ax.set_xticks(range(len(subset.columns)),subset.columns,rotation=40)
        ax.set_xlim(-.5,len(subset.columns)-.5)
        ax.invert_yaxis()
        ax.grid(axis='x',alpha=.2)
        text = (
            '每个点表示该届在赛题数据中有这项运动的参赛记录。早期同一张夏奥赛程曾容纳今天常与冬奥联系在一起的运动，花样滑冰在一九零八和一九二零两届留下记录，一九二零也有冰球。并列观察拔河等早期运动，可以看见某些项目连续出现一段时间后在已收录届次中消失。空白只表示这一数据集中没有观察到记录，解释历史项目变动时还应区分赛事分类与数据覆盖。\n\n沿拔河一行横读，可以看它在 1900—1920 年间的已收录届次。沿 1920 年一列纵读，则能看到拔河、花样滑冰和冰球同届出现。这两种读法分别回答一项运动的跨届轨迹和同届赛程有哪些记录。'
            if i==0 else
            '将跆拳道、橄榄球和近年新运动放在同一行列框架里，可以对照何时开始有参赛记录，以及后续届次是否仍出现。滑板与冲浪同时进入近届记录，霹雳舞只在图示末届出现，末端信息不足以判断之后的安排。运动大类与正式小项是不同计量层级，例如橄榄球家族标签覆盖具体赛制。要解释赛程为什么改变，还需查对应届次的正式项目表和规则。\n\n先沿跆拳道和橄榄球两行定位现代记录，再看滑板和冲浪在 2020、2024 两列的连续记录。霹雳舞在 2024 有记录，之后超出图的观察范围。由此可把某届出现和跨届持续分别讲清。'
        )
        save(fig,'D',('早期历史运动出现时间' if i==0 else '现代运动出现时间'),title,
             ('1896—1948' if i==0 else '1988—2024')+'，排除 1906。点表示该届有参赛记录；按归一运动类别。',text,
             '../02_数据表/D_代表项目出现矩阵.csv',write_assets=write_assets)

def publish():
    web=READING/'四视角核心图复核.html'
    text=web.read_text(encoding='utf-8')
    for code in 'ABCD':
        start,end=f'<!-- extra-evidence-{code}:start -->',f'<!-- extra-evidence-{code}:end -->'
        pattern=re.escape(start)+r'.*?'+re.escape(end)+r'\n?'
        text=re.sub(pattern,'',text,flags=re.S)
        body,notes=[],[]
        for _,filename,title,scope,reading,source in (case for case in cases if case[0]==code):
            url='../04_核心图表/'+filename
            paragraphs = ''.join(f'<p>{escape(paragraph)}</p>' for paragraph in reading.split('\n\n'))
            body.append(f'<h3>{escape(title)}</h3><figure class="additional-core-chart"><a href="{url}"><img class="chart-surface" src="{url}" alt="{escape(title)}" loading="lazy"></a><figcaption>{escape(scope)}</figcaption></figure>{paragraphs}<p><a href="{source}">下载复核数据</a></p>')
            notes.append(f'## {title}\n\n![{title}]({url})\n\n{reading}\n\n**口径。** {scope} [下载复核数据]({source})')
        index=text.index('</section>',text.index(f'id="view-{code}"'))
        text=text[:index]+start+'\n'+'\n'.join(body)+'\n'+end+'\n'+text[index:]
        path,=READING.glob(f'{code}_*.md')
        existing=re.sub(pattern,'',path.read_text(encoding='utf-8'),flags=re.S).rstrip()
        path.write_text(existing+'\n\n'+start+'\n'+'\n\n'.join(notes)+'\n'+end+'\n',encoding='utf-8')
    web.write_text(text,encoding='utf-8')

if __name__=='__main__':
    draw()
    publish()
