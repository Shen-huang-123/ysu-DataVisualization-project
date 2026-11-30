from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from task2_localization import NOC_ZH

folder = Path(__file__).resolve().parents[2]/'交付文件/任务四_开放创作/02_2028洛杉矶预测'
back = pd.read_csv(folder/'历史回测逐队结果.csv').query('actual_total >= 2')
rank = pd.read_csv(folder/'LA2028奖牌预测完整榜.csv').head(15).sort_values('forecast_total_programme')
for theme, ink, grid, colors in (
    ('light','#18383e','#b9c7c2',('#976421','#267287','#a84362')),
    ('dark','#e3eeeb','#405258',('#e3ba73','#83cdda','#e6a0b4')),
):
    plt.rcParams.update({'font.family':'Microsoft YaHei','text.color':ink,'axes.labelcolor':ink,
                         'xtick.color':ink,'ytick.color':ink,'axes.unicode_minus':False})
    fig, ax = plt.subplots(figsize=(8,5.8), layout='constrained')
    for (year,group), color in zip(back.groupby('Year'),colors):
        ax.scatter(group.pred_total,group.actual_total,label=str(year),color=color,s=23,alpha=.72,edgecolors='none')
    limit = max(back.pred_total.max(),back.actual_total.max())
    ax.plot([0,limit],[0,limit],color=ink,lw=1,ls='--')
    ax.set(xlabel='回测预测奖牌数',ylabel='实际奖牌数')
    ax.legend(frameon=False,loc='upper left')
    ax.grid(color=grid,alpha=.55)
    for spine in ax.spines.values(): spine.set_visible(False)
    fig.savefig(folder/f'核心图表/validation-scatter-{theme}.png',transparent=True,dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8,5.8),layout='constrained')
    for i,row in enumerate(rank.itertuples()):
        ax.plot([row.lower80,row.upper80],[i,i],color=colors[2],lw=2.5)
        ax.scatter(row.forecast_total_programme,i,color=colors[1],s=28,zorder=3)
        ax.text(row.upper80+2,i,f'{row.forecast_total_programme:.0f} [{row.lower80:.0f}, {row.upper80:.0f}]',va='center',fontsize=9)
    ax.set_yticks(range(len(rank)),[NOC_ZH.get(code,code) for code in rank.NOC])
    ax.set(xlim=(0,205),xlabel='预测奖牌数（枚）')
    ax.grid(axis='x',color=grid,alpha=.55)
    ax.tick_params(length=0)
    for spine in ax.spines.values(): spine.set_visible(False)
    fig.savefig(folder/f'核心图表/validation-interval-{theme}.png',transparent=True,dpi=150)
    plt.close(fig)
