import sys,json,numpy as np,pandas as pd
from pathlib import Path
import hourly as hr,close_calc as cc
p=Path(__file__).resolve().parent.parent;out=p/'resultados';d=pd.read_csv(p/'escenario_mensual.csv').sum_raw.to_numpy();a=pd.read_csv(p/'escenario_cuartohorario_2025.csv');a['hour']=a.slot//4;hr.PROFILES=a.groupby(['month','hour']).predicted.mean().unstack().values.tolist();hr.POWER=cc.power.copy();hr.COST=cc.cost.copy()
for name,scale,scenarios in [('S1_horario',d.sum(),list(hr.SCENARIOS)),('S4_2017',440710.117,['base']),('S4_2018',422405.06,['base'])]:
 hr.DEMAND=d*scale/d.sum();result={}
 for scenario in scenarios:
  months=[hr.evaluate(m,scenario)[0] for m in range(12)];result[scenario]={'monthly':hr.annual(months,'monthly'),'hourly':hr.annual(months,'hourly'),'months':months}
 (out/(name+'_completo.json')).write_text(json.dumps(result,indent=2));print(name,len(scenarios),flush=True)
