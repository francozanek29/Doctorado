"""Reconstrucción meteorológica retrospectiva hasta 2016. No ajusta la demanda.
Uso: python residencial_2016/reconstruir_meteorologia.py . /ruta/salidas
"""
import sys,os,time
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True,parents=True)
res=root/'Capitulo 5'/'residencial';sys.path.insert(0,str(res));os.chdir(res)
import pandas as pd,numpy as np
from weather import prepare
def training(raw):
 donors=raw.loc[:'2013'].values;bank={}
 for n in range(1,9):
  for h in range(24):
   pos=np.arange((h-1)%24,len(donors)-n-1,24); b=donors[pos[:,None]+np.arange(n+2)];bank[n,h]=b[np.isfinite(b).all(axis=(1,2))]
 return bank
def runs(mask):return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
f,_=prepare(end='2016-12-31 23:00');raw=f[['t','rh']].where(f.original,axis=0)
bank=training(raw);betas={}
for (n,h),v in bank.items():
 X=np.c_[np.ones(len(v)),v[:,0],v[:,-1]]; Y=v[:,1:-1].reshape(len(v),-1);betas[n,h]=np.linalg.lstsq(X,Y,rcond=None)[0]
def predict(l,r,n,h,kind):
 if kind=='lineal':
  q=np.arange(1,n+1)[:,None]/(n+1);p=l*(1-q)+r*q
 else:p=(np.r_[1,l,r]@betas[n,h]).reshape(n,2)
 p[:,1]=np.clip(p[:,1],0,100);return p
rng=np.random.default_rng(1615);errors=[]
for year in [2014,2015]:
 a=raw.loc[str(year)].to_numpy(); hours=raw.loc[str(year)].index.hour.to_numpy()
 for n in range(1,9):
  valid=np.flatnonzero(np.isfinite(np.lib.stride_tricks.sliding_window_view(a[:,0],n+2)).all(1));starts=rng.choice(valid,size=min(200,len(valid)),replace=False)+1
  for kind in ['lineal','regresion']:
   e=np.array([predict(a[l-1],a[l+n],n,hours[l],kind)-a[l:l+n] for l in starts]);err=np.sqrt(np.mean(e**2,axis=(0,1)));errors.append(dict(anio=year,hueco_h=n,metodo=kind,n_ventanas=len(starts),rmse_t_C=err[0],rmse_hr_pp=err[1],cumple=bool(err[0]<=2 and err[1]<=10)))
pd.DataFrame(errors).to_csv(out/'imputacion_validacion_2014_2015.csv',index=False)
# Selección explícita usando solo datos hasta 2015; todos los resultados se publican.
e=pd.DataFrame(errors); ranking=e.groupby('metodo').agg(cumple=('cumple','sum'),rmse_t=('rmse_t_C','mean'),rmse_hr=('rmse_hr_pp','mean')).sort_values(['cumple','rmse_t','rmse_hr'],ascending=[False,True,True]);kind=ranking.index[0];ranking.to_csv(out/'imputacion_seleccion.csv')
# Se permiten extremos observados de ambos lados del hueco, siempre <=2016: reconstrucción, no pronóstico.
a=raw.loc['2015-12-31':'2016-12-31'].copy(); v=a.to_numpy(copy=True);gaps=runs(~np.isfinite(v[:,0])); target=a.index.year==2016
for l,r in gaps:
 if not target[l:r].any():continue
 if l==0 or r==len(v) or r-l>8:raise ValueError('hueco fuera de alcance')
 v[l:r]=predict(v[l-1],v[r],r-l,a.index[l].hour,kind)
z=v[target];idx=a.index[target]; assert z.shape==(8784,2) and np.isfinite(z).all();assert np.all((z[:,1]>=0)&(z[:,1]<=100)); assert np.all((z[:,0]>=-20)&(z[:,0]<=50))
pd.DataFrame(z,index=idx,columns=['t','rh']).assign(observada=f.loc['2016'].original.values).to_csv(out/'meteo_2016_reconstruida.csv')
print(ranking);print("Horas:",len(idx),"observadas:",int(f.loc["2016"].original.sum()))
