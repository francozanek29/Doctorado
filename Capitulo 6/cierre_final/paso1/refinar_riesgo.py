from pathlib import Path
import sys,json,numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'codigo'))
import hourly as hr,s5_capital as s5,close_calc as cc,risk_contract as rc,risk_compact as compact,risk_compact_exact as rce
D=pd.read_csv(P/'escenario_mensual.csv').sum_raw.to_numpy();a=pd.read_csv(P/'escenario_cuartohorario_2025.csv');a['hour']=a.slot//4
hr.PROFILES=a.groupby(['month','hour']).predicted.mean().unstack().values.tolist();hr.DEMAND=D*s5.ANCHOR/D.sum();hr.POWER=cc.power.copy();hr.COST=cc.cost.copy()
fail=int(sys.argv[1]);limit=float(sys.argv[2])
with threadpool_limits(limits=1):
 p=rc.build('quarterly');basis=compact.compact_profiles(p);problem=(p[0],p[1],fail,p[3]);r=rce.solve_compact(problem,basis,limit);r.update(case='quarterly',failures=fail);(P/'resultados'/f'risk_refined_{fail}.json').write_text(json.dumps(r,indent=2));print(fail,r['cost'],r['bound'],r['certified'],flush=True)
