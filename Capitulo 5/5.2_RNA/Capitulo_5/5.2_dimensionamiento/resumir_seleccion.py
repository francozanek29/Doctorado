"""Selection solely by validation; regenerate inference and diagnostics from saved model weights."""
from pathlib import Path
import numpy as np,pandas as pd,json,sys,calendar,shutil
from sklearn.linear_model import Ridge
import entrenar as e
P=Path(__file__).parent;O=P/'seleccion';O.mkdir(exist_ok=True);(O/'pesos').mkdir(exist_ok=True)
months=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
def predict(model,a):
 p=np.array(model['scaler']);w=[np.asarray(z) for z in model['weights']];b=[np.asarray(z) for z in model['biases']]
 return (np.tanh(e.transform(a,p)@w[0]+b[0])@w[1]+b[1]).ravel()*p[5]+p[4]
def metric(y,z):return e.metric(np.asarray(y),np.asarray(z))
def bootstrap(x,y,rng,days,rep=4000):
 # x,y: daily mean square errors, paired circular consecutive-day blocks
 n=len(x);nb=int(np.ceil(n/days)); starts=rng.integers(0,n,(rep,nb));inds=(starts[:,:,None]+np.arange(days)[None,None,:])%n;inds=inds.reshape(rep,-1)[:,:n];dif=np.sqrt(x[inds].mean(axis=1))-np.sqrt(y[inds].mean(axis=1));return np.percentile(dif,[2.5,97.5])
def main():
 book=Path(sys.argv[1]);a,quality=e.read_book(book);summary=[];trials=[];depth=[];pred=[];monthly=[];selected=[];sens=[];audit=[]
 for m in range(1,13):
  allsum=[]
  for folder,budget in [('comparacion',200),('comparacion_500',500),('ampliacion_500',500),('comparacion_1500',1500)]:
   d=pd.read_csv(P/folder/f'{m:02}_summary.csv').assign(campaign=folder,budget=budget);summary.append(d);allsum.append(d)
   trials.append(pd.read_csv(P/folder/f'{m:02}_trials.csv').assign(campaign=folder,budget=budget))
  s=pd.concat(allsum);eligible=s[s.budget>=500];best=eligible.sort_values(['mean_rmse','hidden','budget']).iloc[0];f12=eligible[eligible.hidden==12].sort_values(['mean_rmse','budget']).iloc[0];h=int(best.hidden);b=int(best.budget);dev=a[(a[:,1]==m)&(a[:,0]<2019)];test=a[(a[:,1]==m)&(a[:,0]==2019)];keys=dev[:,0]*1000+dev[:,2];rng=np.random.default_rng(1951+m);vk=[]
  for yr in range(2016,2019):
   ks=np.unique(keys[dev[:,0]==yr]);vk.extend(rng.choice(ks,size=round(.2*len(ks)),replace=False))
  mask=np.isin(keys,vk);train=dev[~mask];val=dev[mask];p=e.params(train);slotmeans=np.array([train[train[:,3]==j,6].mean() for j in range(96)]);ridge=Ridge(alpha=1.).fit(e.transform(train,p),(train[:,6]-p[4])/p[5]); models={};besttrial={}
  for label,row in [('seleccionada',best),('fija12',f12)]:
   folder=row.campaign;kind='selected' if label=='seleccionada' else 'fixed12';model=json.loads((P/folder/f'{m:02}_{kind}_weights.json').read_text());assert int(model['hidden'])==int(row.hidden);models[label]=model;archived=pd.read_csv(P/folder/f'{m:02}_{kind}_test.csv');z=predict(model,test);delta=np.max(np.abs(z-archived.predicted.to_numpy()));scale=float(np.max(np.abs(np.array(model['scaler'])-p)));assert delta<1e-9 and scale<1e-12;shutil.copyfile(P/folder/f'{m:02}_{kind}_weights.json',O/'pesos'/f'{m:02}_{label}.json');audit.append(dict(month=m,model=label,hidden=int(row.hidden),budget=int(row.budget),seed=model['seed'],max_abs_inference_diff=delta,max_abs_scaler_diff=scale,converged=model['converged'],iterations=model['iterations']));besttrial[label]=model['seed']
  dep=pd.read_csv(P/'profundidad_final'/f'{m:02}_trials.csv');depth.append(dep.assign(campaign='final'))
  olddep=pd.read_csv(P/'profundidad'/f'{m:02}_trials.csv');depth.append(olddep.assign(campaign='preliminar'))
  bestseed=metric(val[:,6],predict(models['seleccionada'],val))['rmse'];s12=metric(val[:,6],predict(models['fija12'],val))['rmse']
  selected.append(dict(month=m,mes=months[m-1],hidden=h,budget=b,seed=int(besttrial['seleccionada']),parameters=int(best.parameters),mean_rmse=best.mean_rmse,sd_rmse=best.sd_rmse,min_rmse=best.min_rmse,mean_rmse12=f12.mean_rmse,budget12=int(f12.budget),seed12=int(besttrial['fija12']),chosen_seed_rmse=bestseed,chosen_seed_rmse12=s12,depth=dep.deep_architecture.iloc[0],parameters_depth=int(dep.parameters.iloc[0]),mean_rmse_depth=dep.validation_rmse.mean(),sd_rmse_depth=dep.validation_rmse.std(ddof=1),mean_seconds=best.mean_seconds,mean_seconds_depth=dep.seconds.mean(),converged=int(best.converged),n_train=len(train),n_val=len(val),n_test=len(test)))
  for split,arr in [('train',train),('validation',val),('test_2019',test)]:
   y=arr[:,6];zz=predict(models['seleccionada'],arr);zf=predict(models['fija12'],arr);mean=np.full(len(arr),p[4]);slot=slotmeans[arr[:,3].astype(int)];r=ridge.predict(e.transform(arr,p))*p[5]+p[4];cols={'seleccionada':zz,'fija12':zf,'media_franja':slot,'regresion':r,'media_mes':mean}
   for label,z in cols.items():monthly.append(dict(month=m,split=split,model=label,**metric(y,z),sum_observed=float(y.sum()),sum_predicted=float(z.sum())))
   pred.append(pd.DataFrame(dict(year=arr[:,0].astype(int),month=m,day=arr[:,2].astype(int),slot=arr[:,3].astype(int),split=split,observed=y,**cols)))
   if split!='train':
    for col,delta in [(4,-2),(4,2),(5,-10),(5,10)]:
     v=arr.copy();v[:,col]+=delta
     if col==5:v[:,col]=np.clip(v[:,col],0,100)
     sens.append(dict(month=m,split=split,variable='temperatura' if col==4 else 'humedad',delta=delta,variation_pct=float(100*(predict(models['seleccionada'],v).sum()/zz.sum()-1))))
 ss=pd.DataFrame(selected);ss.to_csv(O/'seleccion_por_mes.csv',index=False);pd.concat(summary).to_csv(O/'resumen_anchuras.csv',index=False);pd.concat(trials).to_csv(O/'ensayos_anchuras.csv',index=False);pd.concat(depth).to_csv(O/'ensayos_profundidad.csv',index=False);mm=pd.DataFrame(monthly);mm.to_csv(O/'metricas_mensuales.csv',index=False);pp=pd.concat(pred).sort_values(['year','day','slot']);pp.to_csv(O/'predicciones.csv',index=False);pd.DataFrame(sens).to_csv(O/'sensibilidad_seleccionada.csv',index=False)
 globalm=[];annual=[];boot=[];diags=[]
 for split,g in pp.groupby('split'):
  for label in ['seleccionada','fija12','media_franja','regresion','media_mes']:
   globalm.append(dict(split=split,model=label,**metric(g.observed,g[label]),sum_observed=float(g.observed.sum()),sum_predicted=float(g[label].sum())))
   if split=='test_2019':
    v=g.groupby('month')[['observed',label]].sum();annual.append(dict(model=label,**metric(v.observed,v[label]),sum_observed=float(v.observed.sum()),sum_predicted=float(v[label].sum())))
  if split=='test_2019':
   assert len(g)==35040
   for comp in ['fija12','media_franja']:
    x=((g.seleccionada-g.observed)**2).to_numpy().reshape(-1,96).mean(1);y=((g[comp]-g.observed)**2).to_numpy().reshape(-1,96).mean(1)
    for days in [1,7,14]:
     lo,hi=bootstrap(x,y,np.random.default_rng(8191+days),days);boot.append(dict(comparator=comp,block_days=days,replications=4000,delta_rmse=np.sqrt(x.mean())-np.sqrt(y.mean()),p025=lo,p975=hi))
  if split!='train':
   for m,gm in g.groupby('month'):
    rr=(gm.seleccionada-gm.observed).to_numpy().reshape(-1,96);a1=rr[:,:-1].ravel();a2=rr[:,1:].ravel();diags.append(dict(split=split,month=m,residual_lag1=np.corrcoef(a1,a2)[0,1],p025=np.percentile(rr,2.5),median=np.percentile(rr,50),p975=np.percentile(rr,97.5)))
 for name,data in [('metricas_globales',globalm),('metricas_mensuales_2019_agregadas',annual),('remuestreo_2019',boot),('residuos_seleccionada',diags)]:pd.DataFrame(data).to_csv(O/(name+'.csv'),index=False)
 report={'width_trials':sum(len(x) for x in trials),'depth_trials':sum(len(x) for x in depth),'width_converged':int(pd.concat(trials).converged.sum()),'depth_converged':int(pd.concat(depth).converged.sum()),'parameters':int(ss.parameters.sum()),'mean_month_rmse_selected':float(ss.mean_rmse.mean()),'mean_month_rmse_fixed12':float(ss.mean_rmse12.mean()),'mean_month_rmse_depth':float(ss.mean_rmse_depth.mean()),'shallow_better_count':int((ss.mean_rmse<ss.mean_rmse_depth).sum()),'max_inference_diff':float(pd.DataFrame(audit).max_abs_inference_diff.max()),'max_scaler_diff':float(pd.DataFrame(audit).max_abs_scaler_diff.max()),'selection':'min mean validation RMSE for all three seeds among widths 2,3,5,8,9,12,15,17 at 500 or 1500; ties lower width then lower budget; then min seed RMSE; test 2019 not selection criterion'};(O/'control.json').write_text(json.dumps(report,indent=2));print(report);print(ss[['mes','hidden','budget','mean_rmse','mean_rmse12','mean_rmse_depth','depth']].round(4).to_string(index=False));print(pd.DataFrame(globalm).round(4).to_string(index=False));print(pd.DataFrame(annual).round(4).to_string(index=False));print(pd.DataFrame(boot).round(4).to_string(index=False))
if __name__=='__main__':main()
