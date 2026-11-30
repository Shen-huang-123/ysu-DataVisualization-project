"""Freeze conditional 2028 neutral baseline intervals from rolling holdout errors."""
from pathlib import Path
from hashlib import sha256
import json
import math
import pandas as pd

root = Path(__file__).resolve().parents[2]
base = root/'交付文件/任务四_开放创作/05_满分升级'
model = base/'15_原项目模型时序核验'
board = model/'2028同口径重训情景榜.csv'
errors = model/'原模型逐队误差.csv'
out = base/'18_中性主榜区间冻结'
out.mkdir(exist_ok=True)
forecast = pd.read_csv(board).sort_values(['主阅读基准名次','NOC'])
residuals = pd.read_csv(errors)
years = [2012,2016,2024]
calibration = residuals.loc[
    residuals['来源'].eq('小项二次来源') & residuals['选择规则'].eq('仅此前届次')
    & residuals['模型'].eq('历史加权基线') & residuals.Year.isin(years),
    ['Year','NOC','预测','实际'],
].copy()
assert sorted(calibration.Year.unique()) == years and not calibration.duplicated(['Year','NOC']).any()
assert forecast.NOC.is_unique and math.isclose(forecast['历史加权基线'].sum(),1120)
calibration['绝对残差'] = (calibration['实际']-calibration['预测']).abs()
calibration['组别'] = calibration['预测'].ge(5).map({True:'至少5槽',False:'不足5槽'})
results = forecast.rename(columns={'历史加权基线':'点估计'}).loc[:,['NOC','主阅读基准名次','点估计']].copy()
results['组别'] = results['点估计'].ge(5).map({True:'至少5槽',False:'不足5槽'})
groups = []
for label, sample in calibration.groupby('组别'):
    rank = math.ceil(.8*(len(sample)+1))
    half = float(sample['绝对残差'].sort_values().iloc[rank-1])
    groups.append({'组别':label,'校准记录数':len(sample),'顺序统计量位次':rank,'半宽':half})
    results.loc[results['组别'].eq(label),'半宽'] = half
results['下限'] = (results['点估计']-results['半宽']).clip(lower=0)
results['上限'] = results['点估计']+results['半宽']
assert results[['下限','上限']].notna().all().all() and (results['下限']<=results['点估计']).all()
files = {'2028中性主榜逐队区间.csv':results,'冻结评分池.csv':results[['NOC','组别']],
         '校准残差.csv':calibration,'分组校准参数.csv':pd.DataFrame(groups)}
for name,frame in files.items():
    frame.to_csv(out/name,index=False,encoding='utf-8-sig',lineterminator='\n')
manifest = {
    '冻结版本':'2026-11-30-v1','预测总池':1120,'区间目标':.8,'校准届次':years,
    '分组':'赛前预测不足5槽或至少5槽，固定分组',
    '半宽':'组内绝对残差第 ceil(0.8*(n+1)) 小，点值加减半宽，下限截为0',
    '评分代表团数':len(results),'组参数':groups,
    '选样':'采用主榜同源的三折回放。东京为单列补充回放，不并入此版冻结。',
    '哈希口径':'CSV 换行归一为 LF，保留 BOM 与其他字节。',
    'sha256':{str(p.relative_to(root).as_posix()):sha256(p.read_bytes().replace(bytes([13, 10]), bytes([10]))).hexdigest()
              for p in [board,errors,*[out/name for name in files]]},
}
(out/'冻结清单.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(results.shape,groups)
