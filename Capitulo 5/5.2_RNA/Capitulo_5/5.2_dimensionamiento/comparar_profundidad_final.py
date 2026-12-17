import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import entrenar as e
import numpy as np,pandas as pd,sys,warnings,time,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from sklearn.neural_network import MLPRegressor
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
P=Path(__file__).parent;O=P/'profundidad_final';O.mkdir(exist_ok=True)
# Compare two-layer candidates matched to the selected shallow width in trainable parameter count.
MATCH={2:(1,2),3:(2,2),5:(3,3),8:(4,5),9:(5,4),12:(6,5),15:(7,6),17:(8,6)}
SEEDS=(1951,1952,1953)
def work(arg):
 m,a=arg
 with threadpool_limits(limits=1):
  s=pd.concat([pd.read_csv(P/folder/f'{month:02}_summary.csv').assign(campaign=folder,budget=budget) for month in range(1,13) for folder,budget in [('comparacion_500',500),('ampliacion_500',500),('comparacion_1500',1500)]]).sort_values(['month','mean_rmse','hidden','budget']).drop_duplicates('month'); best=s.loc[s.month==m].iloc[0];h=int(best.hidden);depth=MATCH[h];budget=int(best.budget);dev=a[a[:,0]<2019];keys=dev[:,0]*1000+dev[:,2];rng=np.random.default_rng(1951+m);vk=[]
  for yr in range(2016,2019):
   ks=np.unique(keys[dev[:,0]==yr]);vk.extend(rng.choice(ks,size=round(.2*len(ks)),replace=False))
  mask=np.isin(keys,vk);tr=dev[~mask];va=dev[mask];p=e.params(tr);X=e.transform(tr,p);y=(tr[:,6]-p[4])/p[5];V=e.transform(va,p);rows=[]
  for seed in SEEDS:
   net=MLPRegressor(hidden_layer_sizes=depth,activation='tanh',solver='lbfgs',alpha=.01,max_iter=budget,tol=1e-6,random_state=seed,max_fun=15000);t=time.perf_counter()
   with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always',ConvergenceWarning);net.fit(X,y)
   z=net.predict(V)*p[5]+p[4];met=e.metric(va[:,6],z);count=sum(x.size for x in net.coefs_+net.intercepts_)
   rows.append(dict(month=m,shallow_hidden=h,deep_architecture=f'{depth[0]}-{depth[1]}',seed=seed,budget=budget,parameters=count,iterations=int(net.n_iter_),converged=not any(issubclass(q.category,ConvergenceWarning) for q in w),seconds=time.perf_counter()-t,validation_rmse=met['rmse'],validation_mae=met['mae']))
  e.save_csv(O/f'{m:02}_trials.csv',rows);print(m,h,depth,round(best.mean_rmse,4),round(np.mean([x['validation_rmse'] for x in rows]),4),flush=True)
if __name__=='__main__':
 a,quality=e.read_book(Path(sys.argv[1]));
 with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(work,[(m,a[a[:,1]==m]) for m in range(1,13)]))
