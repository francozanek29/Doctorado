"""Experimento reproducible: 12 MLP mensuales con 12 neuronas ocultas.
2016–2018 desarrollo; 2019 prueba cronológica. Reajuste final independiente para escenario 2018.
No se supone unidad física certificada para la columna Consumo Esperado."""
from pathlib import Path
from datetime import datetime,timedelta
import numpy as np, csv,json,calendar,sys,warnings,platform
from zipfile import ZipFile
from lxml import etree as ET
from sklearn.neural_network import MLPRegressor
from sklearn.linear_model import Ridge
from sklearn.exceptions import ConvergenceWarning
import sklearn,scipy
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent; O=P/'resultados';O.mkdir(exist_ok=True)
SEEDS=(1951,1952,1953); MAXITER=500; ALPHA=.01; TOL=1e-6
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def read_book(path):
    data=[]; checks=[]
    with ZipFile(path) as z:
      for i,year in enumerate(range(2016,2020),1):
        root=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')); rows=root.findall('s:sheetData/s:row',NS); valid=[]; invalid=[]; formulas=0
        for row in rows[1:]:
          cells={c.get('r')[0]:c for c in row.findall('s:c',NS)}
          try:
            v=[float(cells[k].findtext('s:v',namespaces=NS)) for k in 'ABCDE']; formulas+=sum(cells[k].find('s:f',NS) is not None for k in 'ABCDE')
            day,code,temp,hum,y=v; h=int(code); minute=round((code-h)*100)
            assert np.all(np.isfinite(v)) and day==int(day) and 1<=day<=365+calendar.isleap(year) and 0<=h<24 and minute in [0,15,30,45] and abs(code-(h+minute/100))<1e-7 and 0<=hum<=100 and y>=0
            date=datetime(year,1,1)+timedelta(days=int(day)-1); slot=h*4+minute//15
            valid.append([year,date.month,int(day),slot,temp,hum,y,int(row.get('r'))])
          except (ValueError,TypeError,KeyError,AssertionError,OverflowError):invalid.append(int(row.get('r')))
        a=np.array(valid,float);keys=a[:,2]*96+a[:,3]; assert len(np.unique(keys))==len(a),f'duplicates {year}'
        checks.append(dict(year=year,rows=len(rows)-1,valid=len(a),invalid=invalid,missing_slots=(365+calendar.isleap(year))*96-len(a),formulas_cached=formulas,target_min=float(a[:,6].min()),target_max=float(a[:,6].max()),target_mean=float(a[:,6].mean())))
        data.append(a)
    return np.vstack(data),checks

def params(a):return np.array([a[:,4].mean(),a[:,4].std(),a[:,5].mean(),a[:,5].std(),a[:,6].mean(),a[:,6].std()])
def transform(a,p):return np.column_stack(((a[:,2]-1)/365,a[:,3]/95,(a[:,4]-p[0])/p[1],(a[:,5]-p[2])/p[3]))
def train(a,seed):
  p=params(a);assert min(p[1],p[3],p[5])>0
  net=MLPRegressor(hidden_layer_sizes=(12,),activation='tanh',solver='lbfgs',alpha=ALPHA,max_iter=MAXITER,tol=TOL,random_state=seed,max_fun=15000)
  with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always',ConvergenceWarning);net.fit(transform(a,p),(a[:,6]-p[4])/p[5])
  return net,p,not any(issubclass(x.category,ConvergenceWarning) for x in w)
def pred(net,p,a):return net.predict(transform(a,p))*p[5]+p[4]
def metric(y,z):
  e=z-y;rmse=np.sqrt(np.mean(e*e));den=np.sum((y-y.mean())**2);mask=y!=0
  return dict(n=len(y),rmse=float(rmse),mae=float(np.mean(abs(e))),mape=float(100*np.mean(abs(e[mask]/y[mask]))) if mask.any() else None,nrmse=float(100*rmse/y.mean()),bias=float(100*e.sum()/y.sum()),r2=float(1-np.sum(e**2)/den) if den else None)
def save_csv(path,rows):
  with path.open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def model_row(net,p,m,seed,converged):return dict(month=m,seed=seed,converged=converged,iterations=int(net.n_iter_),loss=float(net.loss_),scaler=p.tolist(),weights=[v.tolist() for v in net.coefs_],biases=[v.tolist() for v in net.intercepts_])
def main():
  path=Path(sys.argv[1]); first=int(sys.argv[2]);last=int(sys.argv[3]); a,quality=read_book(path);(O/'calidad.json').write_text(json.dumps(quality,indent=2));(O/'config.json').write_text(json.dumps({'seeds':SEEDS,'split_seed':1951,'hidden':12,'alpha':ALPHA,'max_iter':MAXITER,'tol':TOL,'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__},indent=2));print(quality,flush=True)
  for m in range(first,last+1):
    am=a[a[:,1]==m];dev=am[am[:,0]<2019];test=am[am[:,0]==2019];daykeys=dev[:,0]*1000+dev[:,2];rng=np.random.default_rng(1951+m);valkeys=[]
    for yr in range(2016,2019):
      keys=np.unique(daykeys[dev[:,0]==yr]);valkeys.extend(rng.choice(keys,size=round(.2*len(keys)),replace=False))
    mask=np.isin(daykeys,valkeys);tr=dev[~mask];va=dev[mask];assert len(tr)+len(va)==len(dev) and not set(daykeys[mask])&set(daykeys[~mask]);best=None;trials=[];rows=[]
    for seed in SEEDS:
      net,p,conv=train(tr,seed);met=metric(va[:,6],pred(net,p,va));trials.append(dict(month=m,seed=seed,converged=conv,iterations=net.n_iter_,train_rmse=metric(tr[:,6],pred(net,p,tr))['rmse'],**met))
      if best is None or met['rmse']<best[0]:best=(met['rmse'],net,p,seed,conv)
    _,net,p,seed,conv=best;slotmeans=np.array([tr[tr[:,3]==s,6].mean() for s in range(96)]);ridge=Ridge(alpha=1.).fit(transform(tr,p),(tr[:,6]-p[4])/p[5]);predrows=[]
    for split,b in [('train',tr),('validation',va),('test_2019',test)]:
      z=pred(net,p,b);ss=slotmeans[b[:,3].astype(int)];rr=ridge.predict(transform(b,p))*p[5]+p[4];mm=np.full(len(b),p[4]);
      for kind,zz in [('RNA',z),('mean',mm),('slot_mean',ss),('ridge',rr)]:rows.append(dict(month=m,split=split,model=kind,seed=seed,**metric(b[:,6],zz)))
      for v,yh,s,r,me in zip(b,z,ss,rr,mm):predrows.append(dict(split=split,year=int(v[0]),month=m,day=int(v[2]),slot=int(v[3]),row=int(v[7]),observed=float(v[6]),predicted=float(yh),slot_mean=float(s),ridge=float(r),mean=float(me)))
    fn,fp,fc=train(am,seed);b=am[am[:,0]==2018];z=pred(fn,fp,b);assert np.all(z>=0);scen=[dict(year=2018,month=m,day=int(v[2]),slot=int(v[3]),temperature=v[4],humidity=v[5],predicted=float(yh)) for v,yh in zip(b,z)]
    d=O/f'{m:02}';d.mkdir(exist_ok=True)
    for name,r in [('metricas',rows),('ensayos_semillas',trials),('predicciones',predrows),('escenario_2018',scen)]:save_csv(d/(name+'.csv'),r)
    for name,r in [('modelo_evaluacion',model_row(net,p,m,seed,conv)),('modelo_final',model_row(fn,fp,m,seed,fc))]:(d/(name+'.json')).write_text(json.dumps(r,indent=2))
    print(m,'train',len(tr),'val',len(va),'test',len(test),'seed',seed,'val RMSE',round(best[0],5),'2019 RMSE',round(metric(test[:,6],pred(net,p,test))['rmse'],5),'converged',conv,fc,flush=True)
if __name__=='__main__':
  with threadpool_limits(limits=1):main()
