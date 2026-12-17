from pathlib import Path
import numpy as np,sys,csv,json
from threadpoolctl import threadpool_limits
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'Capitulo_5/5.2_dimensionamiento'));import entrenar as e

def moments(v):
 mu=v[...,0];m2=v[...,1]-mu**2;m3=v[...,2]-3*mu*v[...,1]+2*mu**3;m4=v[...,3]-4*mu*v[...,2]+6*mu**2*v[...,1]-3*mu**4
 return np.stack((m3/m2**1.5,m4/m2**2-3),axis=-1)
def holm(rs):
 order=np.argsort([r['p'] for r in rs]);q=np.maximum.accumulate(np.array([rs[i]['p'] for i in order])*(len(rs)-np.arange(len(rs))))
 for i,v in zip(order,q):rs[i]['p_holm']=min(1,float(v))
with threadpool_limits(limits=1):
 a,_=e.read_book(Path(sys.argv[1]));out=[];B=9999
 for m in range(1,13):
  b=a[(a[:,0]<2019)&(a[:,1]==m)]
  for j,nm in [(4,'Temperatura'),(5,'Humedad'),(6,'Consumo')]:
   # initial common affine scaling for numerical stability only; moments invariant
   v=(b[:,j]-b[:,j].mean())/b[:,j].std();dd=np.stack([v.reshape(-1,96)**k for k in range(1,5)],axis=-1).mean(axis=1);yr=b[::96,0];obs=moments(dd.mean(axis=0))
   for L in [3,7,14]:
    rep=np.zeros((B,4));n=len(dd)
    for year in [2016,2017,2018]:
     d=dd[yr==year];N=len(d);rng=np.random.default_rng(590000+m*1000+j*100+L+year*10000);inds=(rng.integers(N,size=(B,int(np.ceil(N/L)),1))+np.arange(L))%N;rep+=d[inds.reshape(B,-1)[:,:N]].sum(axis=1)/n
    mr=moments(rep);se=mr.std(axis=0,ddof=1);assert np.all(se>0)
    simulated=np.max(np.abs((mr-obs)/se),axis=1)
    for label,target in [('Normal',(0,0)),('Uniforme continua',(0,-1.2))]:
     stat=np.max(np.abs((obs-target)/se));p=(1+np.count_nonzero(simulated>=stat))/(B+1)
     out.append(dict(month=m,variable=nm,distribution=label,L=L,n_days=n,B=B,skew=obs[0],excess=obs[1],se_skew=se[0],se_excess=se[1],stat=stat,p=p,p_holm=''))
 for L in [3,7,14]:holm([r for r in out if r['L']==L])
 with (R/'nuevos/momentos_bloques.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
 for L in [3,7,14]:
  for d in ['Normal','Uniforme continua']:print(L,d,sum(r['p_holm']<.05 for r in out if r['L']==L and r['distribution']==d),'/36')
