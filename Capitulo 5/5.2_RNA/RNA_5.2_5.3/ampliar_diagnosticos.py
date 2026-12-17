from pathlib import Path
import numpy as np,csv,json,sys
import entrenar as e
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=e.O;g=p/'graficos_ampliados';g.mkdir(exist_ok=True)
a,_=e.read_book(Path(sys.argv[1]));boot=[];diags=[];sens=[];comp=[]
for m in range(1,13):
 r=list(csv.DictReader(open(p/f'{m:02}'/'predicciones.csv',encoding='utf-8-sig')))
 mdl=json.load(open(p/f'{m:02}'/'modelo_evaluacion.json'));pa=np.array(mdl['scaler']);W,V=map(np.array,mdl['weights']);b,c=map(np.array,mdl['biases'])
 def infer(x):return (np.tanh(e.transform(x,pa)@W+b)@V+c).ravel()*pa[5]+pa[4]
 lookup={(int(x[0]),int(x[7])):x for x in a[a[:,1]==m]}
 for part in ['validation','test_2019']:
  q=[x for x in r if x['split']==part];x=np.array([lookup[int(v['year']),int(v['row'])] for v in q]);y=x[:,6];z=np.array([float(v['predicted']) for v in q]);base=np.array([float(v['slot_mean']) for v in q]);err=z-y;assert np.max(abs(infer(x)-z))<1e-8
  day=x[:,0]*1000+x[:,2];days=np.unique(day);stats=np.array([[np.mean((z[day==d]-y[day==d])**2),np.mean((base[day==d]-y[day==d])**2)] for d in days]);rng=np.random.default_rng(7162+m+(100 if part=='test_2019' else 0));idx=rng.integers(0,len(days),(2000,len(days)));diff=np.sqrt(stats[idx,0].mean(1))-np.sqrt(stats[idx,1].mean(1));lo,hi=np.quantile(diff,[.025,.975]);boot.append(dict(mes=m,particion=part,dias=len(days),dif=e.metric(y,z)['rmse']-e.metric(y,base)['rmse'],q025=lo,q975=hi))
  k=day[1:]==day[:-1];diags.append(dict(mes=m,particion=part,n=len(y),media_residuo=err.mean(),de_residuo=err.std(),q05=np.quantile(err,.05),mediana=np.quantile(err,.5),q95=np.quantile(err,.95),error_max=np.max(abs(err)),negativos=int((z<0).sum()),autocorrelacion_1=np.corrcoef(err[:-1][k],err[1:][k])[0,1]))
  if part=='validation':
   for v,delta in [('temperatura',-2),('temperatura',2),('humedad',-10),('humedad',10)]:
    xx=x.copy();col=4 if v=='temperatura' else 5;xx[:,col]+=delta
    if col==5:xx[:,col]=np.clip(xx[:,col],0,100)
    zz=infer(xx);sens.append(dict(mes=m,variable=v,perturbacion=delta,prediccion_base=z.sum(),prediccion_perturbada=zz.sum(),cambio_pct=100*(zz.sum()-z.sum())/z.sum()))
   fig,ax=plt.subplots(figsize=(7.3,3.2));
   for v,label,ls in [(y,'Referencia','-'),(z,'RNA','--'),(base,'Media por franja',':')]:ax.plot(np.arange(96)/4,[v[x[:,3]==k].mean() for k in range(96)],ls,label=label,lw=1.6)
   ax.set(xlabel='Hora local',ylabel='Respuesta (escala original)',xlim=(0,24));ax.legend(frameon=False,ncol=3,fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(g/f'validacion_{m:02}.png',dpi=180,facecolor='white');plt.close(fig)
   for name,v in [('RNA',z),('Media por franja',base),('Regresión regularizada',np.array([float(w['ridge']) for w in q])),('Media mensual',np.array([float(w['mean']) for w in q]))]:comp.append(dict(mes=m,modelo=name,**e.metric(y,v)))
for name,rr in [('bootstrap_por_dias',boot),('diagnostico_residuos',diags),('sensibilidad_entradas',sens),('comparacion_validacion_mensual',comp)]:e.save_csv(p/(name+'.csv'),rr)
print('diagnosticos:',len(boot),len(diags),len(sens),len(comp))
