import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import entrenar as e
import numpy as np,sys,json,time,warnings,csv
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from sklearn.neural_network import MLPRegressor
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
O=Path(__file__).parent/'comparacion_1500';O.mkdir(exist_ok=True)
WIDTHS=(2,3,5,8,9,12,15,17);SEEDS=(1951,1952,1953);BUDGET=1500
# Common comparison budget, not the earlier 500/1500 optimization campaign.
def work(arg):
 m,a=arg
 with threadpool_limits(limits=1):
  dev=a[a[:,0]<2019];test=a[a[:,0]==2019];keys=dev[:,0]*1000+dev[:,2];rng=np.random.default_rng(1951+m);vk=[]
  for yr in range(2016,2019):
   ks=np.unique(keys[dev[:,0]==yr]);vk.extend(rng.choice(ks,size=round(.2*len(ks)),replace=False))
  mask=np.isin(keys,vk);tr=dev[~mask];va=dev[mask];p=e.params(tr);X=e.transform(tr,p);y=(tr[:,6]-p[4])/p[5];V=e.transform(va,p);rows=[];models={}
  for h in WIDTHS:
   for seed in SEEDS:
    net=MLPRegressor(hidden_layer_sizes=(h,),activation='tanh',solver='lbfgs',alpha=.01,max_iter=BUDGET,tol=1e-6,random_state=seed,max_fun=15000)
    t=time.perf_counter()
    with warnings.catch_warnings(record=True) as w:
     warnings.simplefilter('always',ConvergenceWarning);net.fit(X,y)
    v=net.predict(V)*p[5]+p[4];met=e.metric(va[:,6],v)
    rows.append(dict(month=m,hidden=h,seed=seed,parameters=6*h+1,iterations=int(net.n_iter_),converged=not any(issubclass(q.category,ConvergenceWarning) for q in w),seconds=time.perf_counter()-t,train_rmse=e.metric(tr[:,6],net.predict(X)*p[5]+p[4])['rmse'],validation_rmse=met['rmse'],validation_mae=met['mae'],validation_mape=met['mape'],validation_r2=met['r2'],validation_bias=met['bias']))
    models[h,seed]=net
  summary=[]
  for h in WIDTHS:
   r=[x for x in rows if x['hidden']==h];v=np.array([x['validation_rmse'] for x in r]);summary.append(dict(month=m,hidden=h,parameters=6*h+1,mean_rmse=float(v.mean()),sd_rmse=float(v.std(ddof=1)),min_rmse=float(v.min()),max_rmse=float(v.max()),mean_mae=float(np.mean([x['validation_mae'] for x in r])),mean_seconds=float(np.mean([x['seconds'] for x in r])),converged=sum(x['converged'] for x in r)))
  chosen=min(summary,key=lambda x:(x['mean_rmse'],x['hidden']))['hidden'];best=min((x for x in rows if x['hidden']==chosen),key=lambda x:(x['validation_rmse'],x['seed']));fixed=min((x for x in rows if x['hidden']==12),key=lambda x:(x['validation_rmse'],x['seed']));results=[]
  for label,r in [('selected',best),('fixed12',fixed)]:
   net=models[r['hidden'],r['seed']];z=e.pred(net,p,test);results.append(dict(month=m,model=label,hidden=r['hidden'],seed=r['seed'],validation_rmse=r['validation_rmse'],**e.metric(test[:,6],z)));(O/f'{m:02}_{label}_weights.json').write_text(json.dumps(e.model_row(net,p,m,r['seed'],r['converged'])|{'hidden':r['hidden']},indent=2));e.save_csv(O/f'{m:02}_{label}_test.csv',[dict(year=int(v[0]),month=m,day=int(v[2]),slot=int(v[3]),observed=float(v[6]),predicted=float(zz)) for v,zz in zip(test,z)])
  for suffix,r in [('trials',rows),('summary',summary),('test_metrics',results)]:e.save_csv(O/f'{m:02}_{suffix}.csv',r)
  print('MES',m,'seleccion',chosen,'RMSE medio',min(x['mean_rmse'] for x in summary),flush=True)
if __name__=='__main__':
 a,quality=e.read_book(Path(sys.argv[1]));(O/'quality.json').write_text(json.dumps(quality,indent=2));(O/'design.json').write_text(json.dumps({'widths':WIDTHS,'seeds':SEEDS,'budget':BUDGET,'selection':'minimum mean validation RMSE across seeds; then minimum validation RMSE seed; 2019 not used for selection','workers':4,'alpha':.01,'tol':1e-6},indent=2));start,end=map(int,sys.argv[2:4]);
 with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(work,[(m,a[a[:,1]==m]) for m in range(start,end+1)]))
