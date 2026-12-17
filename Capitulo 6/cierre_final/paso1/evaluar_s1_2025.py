from pathlib import Path
import sys,json,numpy as np,pandas as pd,time
from concurrent.futures import ProcessPoolExecutor
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'codigo'))
import meta_experiments as me
me.DEMAND=pd.read_csv(P/'escenario_mensual.csv').sum_raw.tolist()
settings={('LP','AG'):{'population':10,'budget':3000,'mutation':.05},('LP','ABC'):{'population':10,'budget':3000,'limit':20,'pressure':4,'components':3},('BIN','AG'):{'population':10,'budget':3000,'mutation':.05,'tournament':2},('BIN','ABC'):{'population':10,'budget':3000,'limit':10}}
def job(task):
 model,kind,m=task;binary=model=='BIN';d,u=me.instance(m);start=time.perf_counter();lp=me.exact_lp(d,u);lt=time.perf_counter()-start;z,bt,gap,bound=me.exact_bin(d,u);ref=z if binary else lp;rows=[]
 for k,(label,cfg) in enumerate([('base600',me.BASE),('base3000',{**me.BASE,'budget':3000}),('fija3000',{**me.BASE,**settings[model,kind]})]):
  for i in range(30):
   seed=3000+i+1000*m+10000*k+100000*(kind=='ABC')+200000*binary
   r=me.run(kind,d,u,seed,cfg,ref,binary);r.update(model=model,kind=kind,month=m+1,label=label,reference=ref,config=cfg);rows.append(r)
 return dict(month=m+1,model=model,kind=kind,lp=lp,milp=z,lp_seconds=lt,milp_seconds=bt,mip_gap=gap,bound=bound,records=rows)
if __name__=='__main__':
 with threadpool_limits(limits=1),ProcessPoolExecutor(max_workers=3) as pool:
  results=[]
  for r in pool.map(job,[(model,kind,m) for model in ('LP','BIN') for kind in ('AG','ABC') for m in range(12)]):
   results.append(r);print(len(results),r['model'],r['kind'],r['month'],flush=True)
  (P/'resultados'/'S1_evaluacion_2025.json').write_text(json.dumps(results,indent=1))
