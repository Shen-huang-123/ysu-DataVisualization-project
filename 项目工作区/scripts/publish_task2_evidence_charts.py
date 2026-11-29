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
    fig.text(.065,.04,scope,fontsize=10,color='#36555c')
    if write_assets:
        fig.savefig(FIG/filename,dpi=220)
    plt.close(fig)
    cases.append((code,filename,title,scope,reading,source))

def label(ax, x, y, text, *, offset=(8, 10), align='left', color=BLUE):
    ax.annotate(text, (x,y), xytext=offset, textcoords='offset points',
                ha=align, va='bottom', fontsize=11, weight='bold', color=color,
                bbox={'facecolor': PAPER, 'edgecolor': 'none', 'alpha': .94, 'pad': 2},
                arrowprops={'arrowstyle': '-', 'color': color, 'lw': .7})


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
    label(ax, 1896, rate.loc[1896], f'1896 · {rate.loc[1896]:.1f} 条', offset=(26,-25))
    label(ax, 2024, rate.loc[2024], f'2024 · {rate.loc[2024]:.1f} 条',
          offset=(-8,14), align='right')
    save(fig,'A','参赛规模标准化奖牌记录','每百条参赛记录的获奖行从 37.6 降到 15.3',
         '1896—2024，排除 1906。参赛与获奖均按运动员记录行。' ,
         '原始获奖记录总量会随着奥运规模变化，这张图用同届全部参赛行作分母，考察每百条参赛记录对应的获奖行数。早期参赛规模较小，记录覆盖也和现代不同，局部高点需要连同当届背景阅读。比率的变化可能同时受到项目数量、团体人数和记录方式的影响。它适合和绝对量图一起读，以区分记录规模的增长与获奖记录密度的变化，也为比较不同年代提供一个共同的度量单位。\n\n把两个端点一起读：1896 年 143 ÷ 380，约每百条 37.6 条；2024 年 2,281 ÷ 14,892，约每百条 15.3 条。获奖行增至约 16 倍，参赛行增至约 39 倍。密度下降来自参赛行增长更快。\n\n复核时，先取同一届的参赛记录和获奖记录，再用后者除以前者乘以 100。也可以把这条线和绝对数图对照起来讲：绝对数图上，巴黎拥有远多于首届的获奖行；换到这张图，每百行中的获奖行却更少。两种方向来自同一组数据，因为它们分别回答总量有多大与单位参赛规模有多少获奖记录。\n\n记录行的统计单位决定了这里能解释什么。一名运动员在不同小项留下多条记录时，会多次进入参赛分母；团体项目中的获奖队员也分别进入获奖分子。因此，37.6 和 15.3 表示数据中每百行对应的获奖行数，无法据此推断一名随机参赛运动员的个人获奖概率。\n\n遇到图中某届密度突变，可以先从下载表复核分子和分母，再追查同届运动构成以及团体项目的记录规模。即使两届的奖牌结果数量接近，参加人数、运动员出现在多个小项的情况及每支队伍的人数不同，也能改变记录密度。端点比较概括长期扩张，单届原因需要回到当届数据。','../02_数据表/A_逐届规模与集中度.csv',write_assets=write_assets)
    fig,ax=canvas()
    ax.plot(p.index,p.medal_nocs,color=BLUE,label='有获奖记录的队伍')
    ax.plot(p.index,p.effective_nocs,color=RED,label='有效获奖队数')
    ax.legend(frameon=False)
    ax.set(xlabel='夏奥届次',ylabel='代表团数',ylim=(0,None))
    ax.grid(axis='y',alpha=.24)
    for year in (2016,2024):
        ax.axvline(year,color='#cdd6d4',lw=.8,zorder=0)
        ax.scatter([year,year],p.loc[year,['medal_nocs','effective_nocs']],
                   color=[BLUE,RED],s=24,zorder=3)
    label(ax, 2024, p.loc[2024,'medal_nocs'],
          f'获奖队 {p.loc[2016,"medal_nocs"]:.0f} → {p.loc[2024,"medal_nocs"]:.0f}',
          offset=(-8,-26), align='right')
    label(ax, 2024, p.loc[2024,'effective_nocs'],
          f'有效队 {p.loc[2016,"effective_nocs"]:.1f} → {p.loc[2024,"effective_nocs"]:.1f}',
          offset=(-8,-19), align='right',color=RED)
    save(fig,'A','覆盖与有效队数百年轨迹','获奖队增至 92 支，有效获奖队数降至 18.9',
         '1896—2024，排除 1906。获奖按运动员行，有效队数为份额平方和的倒数。',
         '青线给出当届至少有一条获奖记录的队伍数，红线把获奖份额分布换算成等份额队伍数。两条线的距离越大，说明许多队已进入获奖范围，但记录仍集中在少数队中。用同一纵轴观察能同时看到覆盖扩大和分布不均匀，也能辨认近期局部反向变化。有效队数对大份额队伍尤其敏感，团体项目的多行记录仍会影响计算，跨届比较时需沿用相同的计量口径。\n\n2016 至 2024 年，获奖代表团从 86 增至 92，但前五份额从约 39.3% 回升到 41.8%，有效队数降到约 18.9。三项指标一起读，可以同时看到获奖覆盖扩大与份额向头部回移。\n\n有效获奖队数可以用一个假想例子说明：如果四队各占四分之一，份额平方和是四个 0.25 的平方相加，倒数正好为 4。如果同样四支队伍获奖，但大多数获奖行集中在一队，平方和会增大，倒数便低于 4。这让份额分布可以换算到与获奖队数相同的单位上。\n\n讲解时，先指向 2024 青线对应的 92，说明它只需要判断每队是否至少出现一条获奖记录。再指向有效队数曲线的 18.9，说明这来自所有队伍份额的分布。若需要解释有效队数下行，再去核对前五份额以及具体代表团的变化，因为单靠有效队数无法识别由哪几支队伍造成。\n\n复核表提供多套计量口径。复算本图时应先筛出运动员获奖行，再按历史代表团代码汇总。团体小项成员分别计行，会给阵容较大的项目更多记录权重。若用小项级结果重新计算，应该保留相同届次、代码归并与份额公式，再检查覆盖和集中度是否仍呈现同方向。','../07_结论压力测试/逐届集中度三口径.csv',write_assets=write_assets)
    b=read('B_十二代表团逐届份额.csv')
    fig,ax=canvas()
    for team,color in zip(('CHN','JPN','KOR'),(BLUE,RED,'#946c31')):
        sample=b[(b.NOC==team)&(b.index>=1984)]
        ax.plot(sample.index,sample.medal_share*100,label=NOC_ZH[team],color=color,marker='o',markersize=3)
    ax.legend(frameon=False)
    ax.set(xlabel='夏奥届次',ylabel='占当届全部获奖记录的比例（%）',ylim=(0,None))
    china=b[(b.NOC=='CHN')].medal_share.mul(100)
    label(ax, 2008, china.loc[2008], f'北京 · {china.loc[2008]:.2f}%', offset=(-8,-10),align='right')
    label(ax, 2024, china.loc[2024], f'巴黎 · {china.loc[2024]:.2f}%', offset=(-8,13),align='right')
    save(fig,'B','东亚三队份额轨迹','中国获奖份额在北京达峰，巴黎低于峰值',
         '1984—2024，排除 1906。奖牌按获奖运动员行，缺席断开。',
         '三条线在同一比例尺上展示中国、日本和韩国的获奖记录份额。读图可先看每队自己的转折，再比较是否发生在同一届，例如把北京和东京附近的变化放到前后数届观察。分母采用当届全场获奖行，能避免把总量膨胀直接读成相对实力上升。主场、比赛设置和团队项目人数仍会影响份额，局部跃升需要结合项目构成和其他届次解释，不能单靠两点推断长期趋势。\n\n中国在北京 2008 约占 9%，到巴黎 2024 约占 7.4%。先沿中国曲线辨认峰值后的变化，再选同一届纵向比较日本和韩国。横向比较回答转折何时发生，纵向比较回答各队在同一分母下占多少。\n\n份额的计算方式是某代表团在该届的获奖行数，除以当届全部代表团获奖行数。如果一队获奖行增加了，但全场获奖行增长得更快，曲线仍可能向下。这个机制也能接到前一组美国案例：把团队行数和年度全场分母一起报出来，听众就能判断变化来自哪一个量。\n\n同届比较时，三队共用一个分母，曲线的高低可以直接比较其获奖记录规模。跨届比较时，每届的分母会变化，应结合原始行数理解升降。复核表还保留代表团代码，沿中国、日本、韩国各自的记录查回去，可以把份额转折定位到具体年份，而无需把三条轨迹合成一个区域平均。\n\n讲北京和东京附近的变化时，可把主办届前后各放一届，确认尖峰是否持续。随后再回到运动构成，核查哪些项目贡献了较大份额。主办、项目更替与竞技表现可能同时变化，因此曲线适合提出逐届复核的问题，单凭局部高点无法估计主场带来的净变化。','../02_数据表/B_十二代表团逐届份额.csv',write_assets=write_assets)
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
    brazil=b[b.NOC=='BRA'].iloc[0]
    row=b.NOC.tolist().index('BRA')
    label(ax,brazil.change_pp,row,f'{brazil.change_pp:+.2f}',
          offset=(-12,3),align='right')
    label(ax,brazil.did_pp,row,f'{brazil.did_pp:+.2f}',offset=(12,3),color=RED)
    save(fig,'B','主场份额匹配前后','巴西主办届获奖份额下降，匹配差分略为正',
         '1964—2024 九个主办案例，排除 1906。份额按获奖运动员行，差值为百分点。',
         '每行是一个主办案例，两个点给出主办队自身份额变化和扣除匹配队同期变化后的结果，连线显示参照组如何改变判断。巴西在主办届的原始份额下降，但参照组下降更多，调整结果略高于零。九个案例之间的距离也有差别，表明统一平均值无法概括每个主办队。匹配主要依据主办前表现，未观测的备战投入与资格变化仍可能影响估计，图中结果适合作为关联证据。\n\n巴西从约 3.04% 降至 2.47%，原始变化为 −0.57 个百分点。匹配差分约为 +0.13 个百分点。讲解时一起报出两个结果，正负号改变反映的是比较基准切换。\n\n具体计算是先求主办队从前一届到主办届的份额变化，再减去匹配队同期的变化。巴西原始变化约为 −0.57 个百分点，匹配组同期约下降 0.70 个百分点，两者相减得到约 +0.13。它表示巴西相对参照组少降了一点，巴西自身的获奖记录份额仍从 3.04% 降到了 2.47%。\n\n逐行比较时，先看两个点位于零线的哪一边，再看连线朝哪边移动。两个点同在零线右侧，说明两种比较下方向相同。像巴西这样跨过零线的案例对参照组尤其敏感。即使调整后为正，也应同时交代幅度，因为很小的正值与明显上升的案例含义不同。\n\n核对某一行时，可以从案例表读取主办前份额、主办届份额、匹配组变化和最终差分，再重算图上的两个点。样本只覆盖图示的九个案例，匹配也依赖能够观察到的主办前信息。若要讨论主办带来的因果影响，还得核查主办前走势、对照组选择以及更换样本后的结果。','../02_数据表/B_匹配DID逐案例.csv',write_assets=write_assets)
    c=read('C_女性参与获奖与小项.csv')
    fig,ax=canvas()
    ax.plot(c.loc[:2016].index,c.loc[:2016].women_only_event_units,color=BLUE,marker='o',markersize=3,label='历史 Event 代理')
    ax.scatter([2024],c.loc[[2024],'women_only_event_units'],color=RED,marker='D',label='巴黎官方结构表')
    ax.legend(frameon=False)
    ax.set(xlabel='夏奥届次',ylabel='女子专属小项（项）',ylim=(0,None))
    ax.set_xlim(right=2033)
    label(ax,2024,c.loc[2024,'women_only_event_units'],'巴黎 · 151 / 329',
          offset=(-12,-13),align='right',color=RED)
    save(fig,'C','女子专属小项数量轨迹','巴黎 329 个小项中，151 个为女子专属',
         '1896—2016 为 Event 代理，2020 留空，2024 用官方结构表。排除 1906。',
         '这张图聚焦女子专属小项数量，呈现赛事设置直接提供的比赛机会。混合小项可以容纳女性参与，所以女子专属小项的数量只覆盖机会的一部分，需要和参赛记录比例一起理解。历史小项根据清洗后的事件标签识别，东京标签泛化后不再适用这套方法，因此留空；巴黎使用官方补充结构表并以独立点显示。两种来源之间的变化应结合口径差异看待，避免把数据来源切换解释成赛程突然变化。\n\n巴黎 329 个小项中有 151 个女子专属小项，占 45.9%。同届女性参赛记录占 49.1%，分母为全部参赛记录。两个比例分别说明赛程设置和参赛记录构成，混合小项也为女性提供参赛机会。\n\n现场可以依次报出分子和分母：151 是女子专属小项数，329 是巴黎正式小项总数；49.1% 则来自女性参赛记录除以全体参赛记录。一项运动可以设女子专属、男子专属和混合小项，且每类小项容纳的运动员人数不尽相同，所以赛程份额与参赛记录份额会有差距。\n\n读历史曲线时，关注的是历史事件标签可辨认的女子小项如何随届次变化。2020 年应保留空白，因为该届事件标签泛化，无法用同一规则复原女子小项数。巴黎单独画成一个点，读者可以先讨论历史段，再把巴黎当作使用官方结构表的独立观察值。\n\n如果听众追问女子专属小项占比为何没达到参赛占比，可以顺着赛程表查三类小项的数量，再回到各小项的参赛规模判断哪些项目容纳了更多女性。进一步比较获奖记录，也要回到同届的获奖分母。三个指标各自描述赛程、参赛和获奖，适合按这个顺序讲。','../02_数据表/C_女性参与获奖与小项.csv',write_assets=write_assets)
    c=read('C_2024代表团女性结构.csv').dropna(subset=['gap_pp'])
    fig,ax=canvas()
    ax.scatter(c.medal_records,c.gap_pp,color=BLUE,alpha=.58,s=25)
    ax.set_xscale('log')
    ax.axhline(0,color='#687d80',lw=.8)
    ax.set(xlabel='代表团全部获奖记录（条，对数刻度）',ylabel='女性获奖占比减参赛占比（百分点）')
    for code in ('BRA','FRA'):
        r=c.loc[code]
        ax.annotate(NOC_ZH[code],(r.medal_records,r.gap_pp),xytext=(6,-10),textcoords='offset points',fontsize=10)
    team=c.loc['LTU']
    label(ax,team.medal_records,team.gap_pp,
          f'立陶宛 · 2/7\n每条约 {100/team.medal_records:.1f} 个百分点',
          offset=(12,-25),color=RED)
    save(fig,'C','代表团差值与获奖分母','立陶宛获奖仅 7 条，一条约占 14.3 个百分点',
         '仅巴黎 2024，1906 不在范围内。参赛及获奖按运动员记录行；零获奖队不计算差值。',
         '横轴是代表团全部获奖记录数，采用对数刻度，纵轴是女性获奖占比减去女性参赛占比。相同的百分点差可以对应完全不同的分母，例如立陶宛只有七条获奖记录，固定总数时一条就对应约十四个百分点。点靠近左侧时宜先核对记录数，再从运动构成寻找原因。图上的差值是描述性结果，参赛项目结构、团体成员人数和奖牌分布都可能影响它，不能直接用来判断制度公平或个人获奖概率。\n\n立陶宛女性参赛 25/63，女性获奖 2/7，两者相差 −11.11 个百分点。固定获奖分母为 7 时，若女性获奖行多一条，差值会移到约 +3.17。读这个点时，应把 2/7 和负差值一起读。\n\n这个例子的算式可以完整报出来：女性参赛占比是 25 ÷ 63，约 39.68%；女性获奖占比是 2 ÷ 7，约 28.57%；后者减前者得到 −11.11 个百分点。假设获奖总行数固定而女性计数变为 3，女性获奖占比就变为 42.86%，所以负差值会跨过零线。\n\n接着可以对照巴西：女性参赛为 220/401，女性获奖为 54/67，差值约 +25.73 个百分点。如果同样固定获奖分母，巴西一条获奖记录只对应约 1.49 个百分点，立陶宛则约为 14.29 个百分点。两队数据对单条记录的敏感程度不同，差值旁的分母能帮助读者判断幅度。\n\n由散点进一步下钻时，先核查同队分母，再看哪些运动贡献了正差或负差。证据需要回到具体运动：例如一项团体赛事会同时给多名运动员记下获奖行，也可能使占比集中变化。横轴使用对数尺度用于容纳不同分母，复核一条记录的影响时应使用原始条数。','../02_数据表/C_2024代表团女性结构.csv',write_assets=write_assets)
    d=read('D_代表项目出现矩阵.csv')
    for i,(title,pattern) in enumerate((
        ('1920 夏奥同时有花样滑冰和冰球','Tug-Of-War|Croquet|Polo|Art Competitions|Figure Skating|Ice Hockey'),
        ('滑板与冲浪连续两届出现，霹雳舞见于巴黎','Taekwondo|Rugby|Skateboarding|Surfing|Breaking'),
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
        highlights=('1920',) if i==0 else ('2020','2024')
        for year in highlights:
            column=subset.columns.get_loc(year)
            ax.axvline(column,color=RED,lw=1.2,alpha=.55,zorder=0)
            ax.get_xticklabels()[column].set_color(RED)
            ax.get_xticklabels()[column].set_weight('bold')
        ax.grid(axis='x',alpha=.2)
        text = (
            '每个点表示该届在赛题数据中有这项运动的参赛记录。早期同一张夏奥赛程曾容纳今天常与冬奥联系在一起的运动，花样滑冰在一九零八和一九二零两届留下记录，一九二零也有冰球。并列观察拔河等早期运动，可以看见某些项目连续出现一段时间后在已收录届次中消失。空白只表示这一数据集中没有观察到记录，解释历史项目变动时还应区分赛事分类与数据覆盖。\n\n沿拔河一行横读，可以看它在 1900—1920 年间的已收录届次。沿 1920 年一列纵读，则能看到拔河、花样滑冰和冰球同届出现。这两种读法分别回答一项运动的跨届轨迹和同届赛程有哪些记录。\n\n讲解时可以把 1920 年这一列作为入口，在同一届看到拔河、花样滑冰和冰球的记录。随后沿花样滑冰一行向左回看 1908，再沿冰球一行核对其他列。这样既能解释为什么早期夏奥图中会出现今天熟悉的冬季运动，也能让听众确认不同运动出现在哪些届次。\n\n再对照槌球、马球、艺术竞赛与拔河。图中一点只判断对应届次有无该运动的参赛记录，所以点的个数可以用于复核所示范围内出现过几届。它无法直接回答一届开设多少小项、颁发多少奖牌，也不应依据两点之间的距离推断运动在表外年份一直进行。\n\n遇到时间列之间的空档，应先检查对应年份是否是已举办且纳入的数据届次。图排除了 1906，横轴每一格对应一届，适合对照同一列的记录。需要判断某项运动在正式赛程中何时退出、为何退出时，应继续查对应届次的项目设置和史料。'
            if i==0 else
            '将跆拳道、橄榄球和近年新运动放在同一行列框架里，可以对照何时开始有参赛记录，以及后续届次是否仍出现。滑板与冲浪同时进入近届记录，霹雳舞只在图示末届出现，末端信息不足以判断之后的安排。运动大类与正式小项是不同计量层级，例如橄榄球家族标签覆盖具体赛制。要解释赛程为什么改变，还需查对应届次的正式项目表和规则。\n\n先沿跆拳道和橄榄球两行定位现代记录，再看滑板和冲浪在 2020、2024 两列的连续记录。霹雳舞在 2024 有记录，之后超出图的观察范围。由此可把某届出现和跨届持续分别讲清。\n\n可以从巴黎 2024 一列讲起，找出哪些运动同时有记录，然后沿各自行回到东京 2020。滑板、冲浪两行在两届都有记录，霹雳舞在图示两届中只在巴黎有记录。同列对照给出单届的赛程切面，逐行对照为某项运动的持续性提供了可查证的起点。\n\n另一种读法是先核对跆拳道和橄榄球的出现轨迹，再回头比较滑板等较新的运动。对于橄榄球，图画的是归一后的运动大类，讲到具体赛制时还应回到正式小项名称。即使相邻两届矩阵都亮起，同一运动内部的小项和组别仍可能发生变化。\n\n这张图也可以和项目更替名单连起来。选择某项运动后，先查前一届是否有记录，再查当前届，最后回查此前所有纳入届次，区分首次观察与间隔后的再次出现。图的右端截止到巴黎 2024，未来届次需要独立的正式赛程依据；仅凭右端一个点无法判断是否继续。'
        )
        save(fig,'D',('早期历史运动出现时间' if i==0 else '现代运动出现时间'),title,
             ('1896—1948' if i==0 else '1988—2024')+'，排除 1906。点表示该届有参赛记录；按归一运动类别。',text,
             '../02_数据表/D_代表项目出现矩阵.csv',write_assets=write_assets)

def reading_sections(reading):
    overview, example, method, *limits = reading.split('\n\n')
    return (
        ('图表解读', (overview, example)),
        ('如何读图', (method,)),
        ('比较与边界', tuple(limits)),
    )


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
            sections = reading_sections(reading)
            paragraphs = ''.join(
                f'<h4>{heading}</h4>' + ''.join(f'<p>{escape(paragraph)}</p>' for paragraph in group)
                for heading, group in sections
            )
            markdown = '\n\n'.join(
                '### ' + heading + '\n\n' + '\n\n'.join(group)
                for heading, group in sections
            )
            body.append(f'<h3>{escape(title)}</h3><figure class="additional-core-chart"><a href="{url}"><img class="chart-surface" src="{url}" alt="{escape(title)}" loading="lazy"></a><figcaption>{escape(scope)}</figcaption></figure>{paragraphs}<p><a href="{source}">下载复核数据</a></p>')
            notes.append(f'## {title}\n\n![{title}]({url})\n\n{markdown}\n\n**口径。** {scope} [下载复核数据]({source})')
        index=text.index('</section>',text.index(f'id="view-{code}"'))
        text=text[:index]+start+'\n'+'\n'.join(body)+'\n'+end+'\n'+text[index:]
        path,=READING.glob(f'{code}_*.md')
        existing=re.sub(pattern,'',path.read_text(encoding='utf-8'),flags=re.S).rstrip()
        path.write_text(existing+'\n\n'+start+'\n'+'\n\n'.join(notes)+'\n'+end+'\n',encoding='utf-8')
    web.write_text(text,encoding='utf-8')

if __name__=='__main__':
    draw()
    publish()
