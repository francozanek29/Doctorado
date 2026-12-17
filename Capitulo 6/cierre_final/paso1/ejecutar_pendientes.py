from pathlib import Path
import os,sys,json,numpy as np,pandas as pd
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'codigo'))
import hourly as hr, s5_capital as s5, close_calc as cc
import meta_experiments as me
import s5_contracts as sc
D=pd.read_csv(P/'escenario_mensual.csv').sum_raw.to_numpy()
a=pd.read_csv(P/'escenario_cuartohorario_2025.csv'); a['hour']=a.slot//4
assert len(a)==35040 and np.allclose(a.groupby('month').predicted.sum(),D,rtol=0,atol=1e-6)
s5.S1=D; s5.FACTOR=s5.ANCHOR/D.sum(); s5.DEMAND=D*s5.FACTOR
hr.PROFILES=a.groupby(['month','hour']).predicted.mean().unstack().values.tolist(); hr.DEMAND=s5.DEMAND.copy(); hr.POWER=cc.power.copy();hr.COST=cc.cost.copy()
s5.OUT=P/'resultados';s5.OUT.mkdir(exist_ok=True);sc.DEMAND=s5.DEMAND
with threadpool_limits(limits=1):
 if sys.argv[1]=='algoritmos':s5.algorithms()
 elif sys.argv[1]=='contratos':sc.main()
 elif sys.argv[1]=='s1':
  me.DEMAND=D.tolist()
  settings={('LP','AG'):{'population':10,'budget':3000,'mutation':.05},('LP','ABC'):{'population':10,'budget':3000,'limit':20,'pressure':4,'components':3},('BIN','AG'):{'population':10,'budget':3000,'mutation':.05,'tournament':2},('BIN','ABC'):{'population':10,'budget':3000,'limit':10}}
  records=[]; refs=[]
  for m in range(12):
   d,u=me.instance(m); lp=me.exact_lp(d,u); z,sec,gap,bound=me.exact_bin(d,u); refs.append(dict(month=m+1,lp=lp,milp=z,mip_gap=gap,bound=bound,milp_seconds=sec))
  for model in ('LP','BIN'):
   for kind in ('AG','ABC'):
    config={**me.BASE,**settings[model,kind]}
    for m in range(12):
     d,u=me.instance(m);ref=refs[m]['milp' if model=='BIN' else 'lp']
     for seed in range(5):
      r=me.run(kind,d,u,91000+seed,config,ref,model=='BIN');r.update(model=model,kind=kind,month=m+1,reference=ref,config=config); records.append(r)
    s5.write_json('S1_algoritmos',dict(references=refs,records=records)); print('S1',model,kind,len(records),flush=True)
