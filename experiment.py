from pathlib import Path
import calendar, time, itertools, hashlib, platform
import numpy as np
import pandas as pd
import openpyxl
import scipy
from scipy.optimize import linprog
from scipy.stats import mannwhitneyu
P=Path(__file__).resolve().parent
BASE=P.parent
plants=pd.read_csv(BASE/'reconstruccion/centrales.csv')
plants=pd.concat([plants,pd.DataFrame([[17,'Compañía Inversora Industrial S.A. (Ingenio Leales)',1,154.68],[18,'Genneia S.A. (La Florida)',19,115.55]],columns=plants.columns)],ignore_index=True)
plants['tech']=['Solar']*15+['Eólica','Biomasa','Biomasa']
plants['province']=['Catamarca']*7+['La Rioja']*3+['Jujuy']+['Salta']*3+['Santiago del Estero','La Rioja','Tucumán','Tucumán']
plants.to_csv(P/'plants.csv',index=False)
D=pd.read_csv(BASE/'reconstruccion/demanda.csv'); demand=D.energy.to_numpy(); H=np.array([calendar.monthrange(2025,m)[1]*24 for m in range(1,13)])
c=plants.cost.to_numpy(); p=plants.power.to_numpy(); cc=164.80
# Workbook statistics: no claim about year grouping or unit beyond thesis description.
book=BASE/'BaseDatosDoctorado.xlsx'; wb=openpyxl.load_workbook(book,read_only=True,data_only=True)
stats=[]; profiles=[]; errors=[]
for m,ws in enumerate(wb,1):
 v=pd.DataFrame(list(ws.values)[1:],columns=['day','hour','temp','humidity','load']).apply(pd.to_numeric,errors='coerce'); x=v.load.dropna();
 stats.append([m,len(v),len(x),x.mean(),x.std(),x.min(),x.max(),x.sum(),x.sum()/4,x.sum()/16,demand[m-1]/(x.sum()/4)])
 for hr,g in v.groupby(v.hour.apply(np.floor)):
  profiles.append([m,int(hr),len(g),g.load.mean()])
 errors.append([m,len(v)-len(x),int((x<0).sum()),len(v)-4*H[m-1]*4])
pd.DataFrame(stats,columns='month rows valid mean sd min max total aggregate_energy aggregate_power ratio'.split()).to_csv(P/'stats.csv',index=False)
pd.DataFrame(profiles,columns='month hour n mean'.split()).to_csv(P/'profiles.csv',index=False)
pd.DataFrame(errors,columns='month missing negative count_difference'.split()).to_csv(P/'quality.csv',index=False)
# CAMMESA July 2023: published enabled capacity and monthly capacity factors, not current PPA availability.
records=[(1,'Fiambalá',11,20.94),(2,'Tinogasta',15,19.12),(4,'Saujil',22.5,20.00),(7,'Tinogasta II',7,19.16),(8,'Nonogasta',35,18.42),(11,'Cauchari I',100,24.07),(11,'Cauchari II',100,24.27),(11,'Cauchari III',100,24.41),(12,'Cafayate',80,18.80),(13,'Altiplano I',100,21.69),(14,'La Puna',100,23.44),(16,'Arauco II',99.75,25.06),(16,'Arauco',50.4,17.40)]
obs=pd.DataFrame(records,columns=['id','component','power','fc_pct']); obs['energy']=obs.power*744*obs.fc_pct/100; obs.to_csv(P/'observed.csv',index=False)
U_obs=np.zeros(18)
for i,g in obs.groupby('id'): U_obs[i-1]=g.energy.sum()
# Upper bounds used in physical-limit stress experiments; no observed generation implied.
# Full portfolio contains inactive and unverified entries as potential projects only.
B=((np.arange(1<<18,dtype=np.uint32)[:,None]>>np.arange(18,dtype=np.uint32))&1).astype(np.float64)
 
def exact_lp(D,U,q=0,conv=cc):
 if q*D>min(D,U.sum())+1e-7:return None
 res=linprog(np.r_[c,conv],A_eq=[np.ones(19)],b_eq=[D],A_ub=[np.r_[-np.ones(18),0]],b_ub=[-q*D],bounds=list(zip(np.zeros(18),U))+[(0,D)],method='highs'); assert res.success
 x=res.x;assert abs(x.sum()-D)<1e-6 and (x[:-1]<=U+1e-6).all() and x[:-1].sum()>=q*D-1e-6
 return x,res.fun
 
def exact_binary(D,U,q=0,conv=cc):
 energy=B@U; cost=conv*D+B@(U*(c-conv)); mask=(energy<=D+1e-7)&(energy>=q*D-1e-7)
 if not mask.any():return None
 ix=int(np.argmin(np.where(mask,cost,np.inf))); x=np.r_[B[ix]*U,D-energy[ix]];return x,float(cost[ix]),B[ix].copy()
 
def repair(x,U,D,L):
 x=np.clip(x,0,U); s=x.sum()
 if s>D:x*=D/s
 elif s<L:
  x+=(L-s)*(U-x)/(U-x).sum()
 return x
 
def run(kind,D,U,seed,binary=False,budget=600):
 rng=np.random.default_rng(seed); n=20; coeff=c-cc; best=np.inf; bx=None; count=0
 def fix(x):
  if binary:
   x=(x>=.5).astype(float); energy=x@U
   # Feasible removal by random permutation, not a hidden optimal solver.
   if energy>D:
    for j in rng.permutation(np.flatnonzero(x)):
     x[j]=0;energy-=U[j]
     if energy<=D+1e-7:break
   return x
  return repair(x,U,D,0)
 def score(x):
  return cc*D+((x*U) if binary else x)@coeff
 def track(x,value):
  nonlocal best,bx
  if value<best:best=float(value);bx=x.copy()
 pop=np.array([fix(rng.random(18) if binary else rng.random(18)*U) for _ in range(n)]);f=np.array([score(x) for x in pop]);count=n
 for x,z in zip(pop,f):track(x,z)
 hist=[(count,best)];fail=np.zeros(n,int)
 while count<budget:
  if kind=='AG':
   new=[]
   for _ in range(min(n,budget-count)):
    a,b=[v[np.argmin(f[v])] for v in rng.integers(n,size=(2,3))]; r=rng.random(18); mask=rng.random(18)<.1
    if binary:x=np.where(r<.5,pop[a],pop[b]);x[mask]=1-x[mask]
    else:x=r*pop[a]+(1-r)*pop[b];x[mask]+=rng.normal(0,.2,mask.sum())*U[mask]
    new.append(fix(x))
   new=np.array(new); nf=np.array([score(x) for x in new]);count+=len(new)
   for x,z in zip(new,nf):track(x,z)
   pool=np.vstack((pop,new));values=np.r_[f,nf]; ix=np.argsort(values,kind='stable')[:n];pop=pool[ix];f=values[ix]
  else:
   for phase in range(2):
    prob=1/(1+(f-f.min())/(np.ptp(f)+1));prob/=prob.sum()
    for j in range(n):
     if count>=budget:break
     i=j if phase==0 else rng.choice(n,p=prob);k=rng.integers(n-1);k+=k>=i;x=pop[i].copy();t=rng.integers(18)
     if binary:
      if x[t]!=pop[k,t] or rng.random()<.2:x[t]=1-x[t]
     else:x[t]+=rng.uniform(-1,1)*(x[t]-pop[k,t])
     x=fix(x);z=score(x);count+=1;track(x,z)
     if z<f[i]:pop[i]=x;f[i]=z;fail[i]=0
     else:fail[i]+=1
   for i in np.flatnonzero(fail>=100):
    if count>=budget:break
    pop[i]=fix(rng.random(18) if binary else rng.random(18)*U); f[i]=score(pop[i]);count+=1;fail[i]=0;track(pop[i],f[i])
  hist.append((count,best))
 e=bx*U if binary else bx; xx=np.r_[e,D-e.sum()];assert min(xx)>-1e-6 and max(e-U)<1e-6 and abs(xx.sum()-D)<1e-6
 return xx,float(best),hist
 
sweep=[];alloc=[];sens=[];summary=[];runs=[];vectors=[];curves=[];profiles_out=[]
# Annual demand scenario: use table 37, no verified year. Uniform factor grid is mathematical sensitivity, not data.
for m,d in enumerate(demand,1):
 h=H[m-1]
 for f in [0,.1,.25,.5,.75,1]:
  U=p*h*f
  for q in [0,.3,.5,.7]:
   r=exact_lp(d,U,q)
   if r is None:sweep.append([m,f,q,False,np.nan,np.nan,np.nan]);continue
   x,z=r;sweep.append([m,f,q,True,z,x[:-1].sum()/d,x[-1]])
   if f==.25 and q==0:alloc.extend([[m,'S1_LP',i+1,u] for i,u in enumerate(x)])
 for ds in [.8,1,1.2]:
  for af in [.1,.25,.5]:
   for cs in [.8,1,1.2]:
    dd=d*ds;v=exact_lp(dd,p*h*af,0,cc*cs);sens.append([m,ds,af,cs,v[1],v[0][-1],v[0][:-1].sum()/dd])
 for model in ['LP','BIN']:
  # Same conditional demand and bounds in both models; conditional conversion, not verified MW.
  d=stats[m-1][9];U=p*h*.25
  t=time.perf_counter();r=exact_lp(d,U) if model=='LP' else exact_binary(d,U);elapsed=time.perf_counter()-t;x,z=r[:2]
  relax=exact_lp(d,U)[1]
  summary.append([m,model,d,U.sum(),z,x[:-1].sum()/d,x[-1],relax,elapsed])
  alloc.extend([[m,model,i+1,u] for i,u in enumerate(x)])
  for kseed in range(30):
   for kind in ['AG','ABC']:
    seed=kseed+(1000 if kind=='ABC' else 0);t=time.perf_counter();xx,zz,hist=run(kind,d,U,seed,binary=model=='BIN');dt=time.perf_counter()-t
    runs.append([m,model,seed,kind,zz,100*(zz-z)/z,dt]);vectors.append([m,model,seed,kind,*xx]);curves.extend([[m,model,seed,kind,n,100*(val-z)/z] for n,val in hist])
 print('mes',m,flush=True)
# Actual observed resource evidence: July 2023 matched subset, no exclusive commercial claim.
for q in [0,.1,.2,.3,.4,.5,.6,.7]:
 r=exact_lp(demand[6],U_obs,q)
 if r is None:profiles_out.append([q,False,np.nan,np.nan,np.nan]);continue
 x,z=r;profiles_out.append([q,True,z,x[:-1].sum()/demand[6],x[-1]]);alloc.extend([[7,'OBS_'+str(q),i+1,v] for i,v in enumerate(x)])
# Hourly demonstration with actual historical mean demand shape, no invented generation: exact bounds for July solar under no generation at night.
# Use only arithmetic lower/upper comparison, not claiming actual solar hourly data. For hourly demand, normalize actual load means to table total.
prof=pd.DataFrame(profiles,columns='month hour n mean'.split()); hour_rows=[]
for m,d in enumerate(demand,1):
 g=prof[prof.month==m].set_index('hour').reindex(range(24)); shape=g['mean'].to_numpy(); assert not np.isnan(shape).any(); hourly_energy=d*shape/shape.sum(); night=(np.arange(24)==0)
 # Artificial day/night partition for illustrative impossibility bound; not local sunrise/sunset observations.
 for hr in range(24):hour_rows.append([m,hr,shape[hr],hourly_energy[hr],bool(night[hr])])
for name,rr,cols in [('sweep',sweep,'month factor target feasible cost share conventional'),('alloc',alloc,'month model source energy'),('sensitivity',sens,'month demand_scale factor cost_scale cost conventional share'),('summary',summary,'month model demand availability cost share conventional relax seconds'),('runs',runs,'month model seed algorithm cost gap seconds'),('curves',curves,'month model seed algorithm evaluations gap'),('observed_results',profiles_out,'target feasible cost share conventional'),('hourly',hour_rows,'month hour source_mean normalized_energy night')]:pd.DataFrame(rr,columns=cols.split()).to_csv(P/(name+'.csv'),index=False)
pd.DataFrame(vectors,columns=['month','model','seed','algorithm']+[f'F{i}' for i in range(1,20)]).to_csv(P/'vectors.csv',index=False)
(P/'environment.txt').write_text(f'Python {platform.python_version()}; numpy {np.__version__}; pandas {pd.__version__}; scipy {scipy.__version__}; openpyxl {openpyxl.__version__}\nSHA256 BaseDatosDoctorado.xlsx: {hashlib.sha256(book.read_bytes()).hexdigest()}\n')
print('FIN',flush=True)
