from pathlib import Path
import sys,csv,json,calendar,platform
import numpy as np
from scipy import stats
import scipy, sklearn
from sklearn.linear_model import Ridge
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
S=ROOT/'Capitulo_5/5.2_dimensionamiento/seleccion'; O=ROOT/'nuevos'; O.mkdir(exist_ok=True); F=O/'figuras';F.mkdir(exist_ok=True)
sys.path.insert(0,str(S.parent)); import entrenar as e
BOOK=Path(sys.argv[1])
MONTHS=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
MODELS=['seleccionada','fija12','media_franja','regresion','media_mes']
def rows(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,data):
 with open(O/name,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def net(a,mod):
 p=np.array(mod['scaler']);w=list(map(np.array,mod['weights']));b=list(map(np.array,mod['biases']));return (np.tanh(e.transform(a,p)@w[0]+b[0])@w[1]+b[1]).ravel()*p[5]+p[4]
def holm(rs):
 order=np.argsort([r['p'] for r in rs]); q=np.maximum.accumulate(np.array([rs[i]['p'] for i in order])*(len(rs)-np.arange(len(rs))));
 for i,v in zip(order,q):rs[i]['p_holm']=min(1,float(v))
def boot_mean(x,L,rng,B=9999):
 n=len(x);inds=(rng.integers(n,size=(B,int(np.ceil(n/L)),1))+np.arange(L))%n;return x[inds.reshape(B,-1)[:,:n]].mean(1)
def test(mean,rep):
 # centered null, percentile CI for effect; two-sided approximate Monte Carlo p
 p=(1+np.count_nonzero(np.abs(rep-mean)>=abs(mean)))/(len(rep)+1)
 return {'efecto':float(mean),'ic_inf':float(np.quantile(rep,.025)),'ic_sup':float(np.quantile(rep,.975)),'p':float(p)}
def style(ax):ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False)
with threadpool_limits(limits=1):
 a,quality=e.read_book(BOOK); (O/'calidad.json').write_text(json.dumps(quality,indent=2)); assert all(q['missing_slots']==0 and not q['invalid'] for q in quality)
 desc=[]; norm=[]; metrics=[]; hyp=[]; daily={}; audit=[]; profiles=[]; scores=[]; shift=[]; grid=[]; sens=[]; train_days=[]
 trials=rows(S/'ensayos_anchuras.csv'); sel=rows(S/'seleccion_por_mes.csv'); alltest=[]
 for m in range(1,13):
  am=a[a[:,1]==m]; dev=am[am[:,0]<2019]; te=am[am[:,0]==2019]; keys=dev[:,0]*1000+dev[:,2];rng=np.random.default_rng(1951+m);vk=[]
  for yr in range(2016,2019):
   k=np.unique(keys[dev[:,0]==yr]);vk.extend(rng.choice(k,size=round(.2*len(k)),replace=False))
  mask=np.isin(keys,vk);tr=dev[~mask];va=dev[mask];p=e.params(tr); sm=sel[m-1];mods={k:json.loads((S/'pesos'/f'{m:02}_{k}.json').read_text()) for k in MODELS[:2]};
  assert not set(keys[~mask])&set(keys[mask]); assert all(np.array_equal(np.array(v['scaler']),p) for v in mods.values())
  for v in [tr,va,te]:assert np.all(v[:,3].reshape(-1,96)==np.arange(96))
  for key,isval in zip(keys[::96],mask[::96]):train_days.append({'year':int(key//1000),'day':int(key%1000),'month':m,'split':'validation' if isval else 'train'})
  for h in [2,3,5,8,9,12,15,17]:
   for budget in [500,1500]:
    t=[r for r in trials if int(r['month'])==m and int(r['hidden'])==h and int(r['budget'])==budget];assert len(t)==3
    r=np.array([float(i['validation_rmse']) for i in sorted(t,key=lambda r:int(r['seed']))]);grid.append(dict(month=m,H=h,budget=budget,rmse1951=r[0],rmse1952=r[1],rmse1953=r[2],mean=r.mean(),sd=r.std(ddof=1),converged=sum(i['converged']=='True' for i in t)))
  gg=[r for r in grid if r['month']==m];best=min(gg,key=lambda r:(r['mean'],r['H'],r['budget']));assert best['H']==int(sm['hidden']) and best['budget']==int(sm['budget']);assert abs(best['mean']-float(sm['mean_rmse']))<1e-10
  for part,b in [('train',tr),('validation',va),('test_2019',te)]:
   for j,name in [(4,'Temperatura'),(5,'Humedad'),(6,'Consumo')]:
    v=b[:,j];z=(v-p[(j-4)*2])/p[(j-4)*2+1];dd=v.reshape(-1,96).mean(1);W,pw=stats.shapiro(dd); D=stats.kstest(v,'uniform',args=(v.min(),v.max()-v.min())).statistic
    desc.append(dict(month=m,split=part,variable=name,n=len(v),days=len(dd),mean=v.mean(),sd=v.std(),min=v.min(),q05=np.quantile(v,.05),median=np.median(v),q95=np.quantile(v,.95),max=v.max(),skew=stats.skew(v,bias=False),excess=stats.kurtosis(v,bias=False),zmean=z.mean(),zsd=z.std(),zmin=z.min(),zmax=z.max(),pct_absz_gt3=100*np.mean(abs(z)>3)))
    norm.append(dict(month=m,split=part,variable=name,n_days=len(dd),W=W,p_nominal=pw,KS_D_uniforme_ajustada=D,lag1_daily=np.corrcoef(dd[:-1],dd[1:])[0,1],note='Shapiro sobre medias diarias: p nominal iid; D uniforme ajustada descriptivo, sin p'))
   slot=np.array([tr[tr[:,3]==s,6].mean() for s in range(96)]); rr=Ridge(alpha=1).fit(e.transform(tr,p),(tr[:,6]-p[4])/p[5]);y=b[:,6];pred={k:net(b,v) for k,v in mods.items()};pred.update(media_franja=slot[b[:,3].astype(int)],regresion=rr.predict(e.transform(b,p))*p[5]+p[4],media_mes=np.full(len(b),p[4]));
   for k,z in pred.items():
    er=z-y; met=e.metric(y,z);metrics.append(dict(month=m,split=part,model=k,**met,sum_y=float(y.sum()),sum_hat=float(z.sum()),min_hat=float(z.min()),max_hat=float(z.max()),q025=float(np.quantile(er,.025)),q975=float(np.quantile(er,.975)),lag1=float(np.corrcoef(er.reshape(-1,96)[:,:-1].ravel(),er.reshape(-1,96)[:,1:].ravel())[0,1])))
   if part=='validation': assert abs(e.metric(y,pred['seleccionada'])['rmse']-float(sm['chosen_seed_rmse']))<1e-10
   if part!='train':
    z=pred['seleccionada'];
    for j,delta in [(4,-2),(4,2),(5,-10),(5,10)]:
     v=b.copy();v[:,j]+=delta
     if j==5:v[:,j]=np.clip(v[:,j],0,100)
     nh=net(v,mods['seleccionada']);sens.append(dict(month=m,split=part,variable='T' if j==4 else 'HR',delta=delta,variation_pct=100*(nh.sum()/z.sum()-1),negative=int(np.sum(nh<0))))
   if part=='test_2019':
    alltest.append((y,pred)); err=pred['seleccionada']-y; d={'sesgo':err.reshape(-1,96).mean(1),'MSE_vs_fija12':((err**2-(pred['fija12']-y)**2).reshape(-1,96).mean(1)),'MSE_vs_franja':((err**2-(pred['media_franja']-y)**2).reshape(-1,96).mean(1))};daily[m]=d
    for k,x in d.items():
     for L in [3,7,14]:
      rep=boot_mean(x,L,np.random.default_rng(82000+100*m+L+10000*list(d).index(k)));hyp.append(dict(scope='month',month=m,contrast=k,block=L,n_days=len(x),B=len(rep),**test(x.mean(),rep),p_holm=''))
    for k,z in pred.items():profiles.extend(dict(month=m,slot=s,model=k,reference=y.reshape(-1,96).mean(0)[s],prediction=z.reshape(-1,96).mean(0)[s]) for s in range(96))
    # figures: validation RMSE grid, test profile and residual timeline, training distribution Q-Q
    fig,axs=plt.subplots(1,2,figsize=(10,3.55),layout='constrained')
    for budget in [500,1500]:
     g=[r for r in gg if r['budget']==budget];axs[0].errorbar([r['H'] for r in g],[r['mean'] for r in g],yerr=[r['sd'] for r in g],marker='o',capsize=3,label=str(budget))
    axs[0].set(xlabel='Unidades ocultas H',ylabel='RMSE de validación (escala original)',xticks=[2,3,5,8,9,12,15,17]);axs[0].legend(title='Iteraciones');style(axs[0]);axs[1].plot(np.arange(96)/4,y.reshape(-1,96).mean(0),label='Referencia',lw=2);axs[1].plot(np.arange(96)/4,pred['seleccionada'].reshape(-1,96).mean(0),label='RNA seleccionada');axs[1].plot(np.arange(96)/4,pred['fija12'].reshape(-1,96).mean(0),'--',label='RNA 12');axs[1].plot(np.arange(96)/4,pred['media_franja'].reshape(-1,96).mean(0),':',label='Media franja');axs[1].set(xlabel='Hora del día (2019)',ylabel='Respuesta (escala original)');axs[1].legend(fontsize=8);style(axs[1]);fig.savefig(F/f'{m:02}_comparacion.png',dpi=180);plt.close(fig)
    fig,axs=plt.subplots(2,2,figsize=(9,5.3),layout='constrained');axs=axs.ravel();
    for ax,j,name in zip(axs[:3],[4,5,6],['Temperatura','Humedad','Respuesta']):
     z=tr[:,j].reshape(-1,96).mean(1);(q,s),(sl,it,r)=stats.probplot(z,dist='norm');ax.scatter(q,s,s=9);ax.plot(q,it+sl*q,'--',lw=1);ax.set(xlabel='Cuantil normal teórico',ylabel='Media diaria',title=name);style(ax)
    axs[3].plot(np.arange(1,len(err)//96+1),err.reshape(-1,96).mean(1),marker='.',lw=1);axs[3].axhline(0,ls='--',color='gray');axs[3].set(xlabel='Día del mes (2019)',ylabel='Residuo diario medio',title='Error de la RNA seleccionada');style(axs[3]);fig.savefig(F/f'{m:02}_diagnostico.png',dpi=180);plt.close(fig)
 for k in daily[1]:
  for L in [3,7,14]:
   reps=[];obs=[];ns=[]
   for m,d in daily.items():
    x=d[k];reps.append(boot_mean(x,L,np.random.default_rng(333000+100*m+L+10000*list(d).index(k))));obs.append(x.mean());ns.append(len(x))
   rep=np.average(reps,axis=0,weights=ns);mean=np.average(obs,weights=ns);hyp.append(dict(scope='annual',month=0,contrast=k,block=L,n_days=sum(ns),B=len(rep),**test(mean,rep),p_holm=''))
 for sc in ['month','annual']:
  for L in [3,7,14]:holm([r for r in hyp if r['scope']==sc and r['block']==L])
 # global metrics exact from concatenated records
 gm=[]; yy=np.concatenate([t[0] for t in alltest]);
 for k in MODELS:
  z=np.concatenate([t[1][k] for t in alltest]);gm.append(dict(model=k,**e.metric(yy,z),sum_y=yy.sum(),sum_hat=z.sum()))
 for name,data in [('descriptivos.csv',desc),('normalidad_diagnostica.csv',norm),('metricas_recalculadas.csv',metrics),('hipotesis_bloques.csv',hyp),('grilla_recalculada.csv',grid),('particiones_dias.csv',train_days),('perfiles_2019.csv',profiles),('sensibilidad.csv',sens),('metricas_2019.csv',gm)]:save(name,data)
 (O/'config.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,B=9999,blocks=[3,7,14],alpha=.05,notes='Pruebas bootstrap circular aproximadas, estratificadas por mes en anual; diagnósticos Shapiro nominales.'),indent=2))
 print('quality',quality);print('global',gm);print('annual primary',[(r['contrast'],r['efecto'],r['p'],r['p_holm'],r['ic_inf'],r['ic_sup']) for r in hyp if r['scope']=='annual' and r['block']==7]);print('monthly Holm',sum(r['p_holm']<.05 for r in hyp if r['scope']=='month' and r['block']==7)); print('shapiro train nominal',sum(r['p_nominal']<.05 for r in norm if r['split']=='train'),'/36')
