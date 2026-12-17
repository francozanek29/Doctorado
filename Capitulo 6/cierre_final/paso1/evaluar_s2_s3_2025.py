from pathlib import Path
import sys,json,numpy as np,pandas as pd,time
from concurrent.futures import ProcessPoolExecutor
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'codigo'))
import meta_experiments as me, close_calc as cc
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
D=pd.read_csv(P/'escenario_mensual.csv').sum_raw.to_numpy()
old=json.loads((P.parents[1]/'actualizacion_cap6_2025/resultados/S2_exacto_sensibilidad.json').read_text());S2=np.array([r['demand'] for r in old if r['q']==0]);assert np.allclose(S2/S2.sum(),D/D.sum())
def job(task):
 model,kind,m=task;d=float(S2[m]);u=cc.base[m].tolist();binary=model=='BIN';lp=me.exact_lp(d,u);z,seconds,gap,bound=me.exact_bin(d,u);ref=z if binary else lp;rows=[]
 for i in range(30):
  seed=10000+i+1000*m+100000*(kind=='ABC')+200000*binary;r=me.run(kind,d,u,seed,me.BASE,ref,binary);r.update(model=model,kind=kind,month=m+1,reference=ref);rows.append(r)
 return dict(month=m+1,model=model,kind=kind,lp=lp,milp=z,mip_gap=gap,bound=bound,records=rows)
if __name__=='__main__':
 with threadpool_limits(limits=1),ProcessPoolExecutor(max_workers=3) as pool:
  results=list(pool.map(job,[(model,kind,m) for model in ('LP','BIN') for kind in ('AG','ABC') for m in range(12)]));(P/'resultados'/'S2_evaluacion_2025.json').write_text(json.dumps(results,indent=1))
 # July 2023 observed resource subset, demand July 2025. Not a historical dispatch.
 u=np.zeros(18)
 for i,p,f in cc.july+[(16,99.75,.2506),(16,50.4,.174)]:u[i-1]+=p*744*f
 rows=[]
 for q in np.arange(8)/10:
  dm=D[6];r=linprog(cc.cost,A_eq=[np.ones(19)],b_eq=[dm],A_ub=[[-1]*18+[0]],b_ub=[-q*dm],bounds=[(0,v) for v in u]+[(0,dm)],method='highs');v=dict(q=float(q),status=int(r.status),demand=float(dm),available=float(u.sum()))
  if r.success:
   x=r.x;assert abs(x.sum()-dm)<1e-6 and np.all(x[:18]<=u+1e-7);v.update(cost=float(r.fun),renewable=float(x[:18].sum()),share=float(x[:18].sum()/dm*100),conventional=float(x[-1]),allocation=x.tolist())
  rows.append(v)
 (P/'resultados'/'S3_julio_2025.json').write_text(json.dumps(rows,indent=2));print('S2',sum(len(r['records']) for r in results),'S3',len(rows),flush=True)
