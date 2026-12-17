"""Sensibilidad al presupuesto de optimización: se compara 500 vs 1500 iteraciones.
Selección exclusivamente por RMSE de validación. El test no interviene en la regla."""
import entrenar as e,sys,json,csv,numpy as np
from pathlib import Path
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits

def main():
 a,quality=e.read_book(Path(sys.argv[1]));first,last=map(int,sys.argv[2:4]);e.MAXITER=1500
 for m in range(first,last+1):
  d=e.O/f'{m:02}';prev=json.loads((d/'modelo_evaluacion.json').read_text());seed=prev['seed'];oldtr=list(csv.DictReader(open(d/'ensayos_semillas.csv',encoding='utf-8-sig')));old=next(r for r in oldtr if int(r['seed'])==seed);am=a[a[:,1]==m];dev=am[am[:,0]<2019];test=am[am[:,0]==2019];keys=dev[:,0]*1000+dev[:,2];rng=np.random.default_rng(1951+m);valkeys=[]
  for yr in range(2016,2019):
   ks=np.unique(keys[dev[:,0]==yr]);valkeys.extend(rng.choice(ks,size=round(.2*len(ks)),replace=False))
  mask=np.isin(keys,valkeys);tr=dev[~mask];va=dev[mask];net,p,conv=e.train(tr,seed);val=e.metric(va[:,6],e.pred(net,p,va));improved=val['rmse']<float(old['rmse']);info={'month':m,'seed':seed,'old_budget':500,'new_budget':1500,'rmse_500':float(old['rmse']),'rmse_1500':val['rmse'],'converged_1500':conv,'iterations':net.n_iter_,'selected_budget':1500 if improved else 500};(d/'refinamiento.json').write_text(json.dumps(info,indent=2));print(info,flush=True)
  if not improved: continue
  # Keep first round immutable for audit.
  import shutil
  prior=d/'ronda_500';prior.mkdir(exist_ok=True)
  for name in ['metricas.csv','predicciones.csv','escenario_2018.csv','modelo_evaluacion.json','modelo_final.json']:shutil.copy2(d/name,prior/name)
  rows=[];predrows=[];slotmeans=np.array([tr[tr[:,3]==s,6].mean() for s in range(96)]);ridge=Ridge(alpha=1.).fit(e.transform(tr,p),(tr[:,6]-p[4])/p[5]);
  for split,b in [('train',tr),('validation',va),('test_2019',test)]:
   z=e.pred(net,p,b);ss=slotmeans[b[:,3].astype(int)];rr=ridge.predict(e.transform(b,p))*p[5]+p[4];mm=np.full(len(b),p[4]);
   for kind,zz in [('RNA',z),('mean',mm),('slot_mean',ss),('ridge',rr)]:rows.append(dict(month=m,split=split,model=kind,seed=seed,**e.metric(b[:,6],zz)))
   for v,yh,s,r,me in zip(b,z,ss,rr,mm):predrows.append(dict(split=split,year=int(v[0]),month=m,day=int(v[2]),slot=int(v[3]),row=int(v[7]),observed=float(v[6]),predicted=float(yh),slot_mean=float(s),ridge=float(r),mean=float(me)))
  fn,fp,fc=e.train(am,seed);b=am[am[:,0]==2018];z=e.pred(fn,fp,b);assert np.all(z>=0);scen=[dict(year=2018,month=m,day=int(v[2]),slot=int(v[3]),temperature=v[4],humidity=v[5],predicted=float(yh)) for v,yh in zip(b,z)]
  for name,r in [('metricas',rows),('predicciones',predrows),('escenario_2018',scen)]:e.save_csv(d/(name+'.csv'),r)
  for name,r in [('modelo_evaluacion',e.model_row(net,p,m,seed,conv)),('modelo_final',e.model_row(fn,fp,m,seed,fc))]:(d/(name+'.json')).write_text(json.dumps(r,indent=2))
if __name__=='__main__':
 with threadpool_limits(limits=1):main()
