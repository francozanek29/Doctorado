"""Contrastes diagnósticos del año reservado. No ajusta ni selecciona la RNA."""
import csv,json,numpy as np
import entrenar as e
p=e.O; r=list(csv.DictReader(open(p/'predicciones_completas.csv',encoding='utf-8-sig')))
r=sorted([x for x in r if x['split']=='test_2019'],key=lambda x:(int(x['day']),int(x['slot'])))
y=np.array([float(x['observed']) for x in r]);z=np.array([float(x['predicted']) for x in r]);q=np.array([float(x['slot_mean']) for x in r]);m=np.array([int(x['month']) for x in r]);d=np.array([int(x['day']) for x in r]);assert len(y)==35040 and np.all(np.diff(d)>=0)
rows=[]
for lag in (96,672):
 for mm in range(0,13):
  mask=np.arange(lag,len(y));mask=mask if mm==0 else mask[m[mask]==mm]
  for name,xx in [('RNA',z[mask]),('Media por franja',q[mask]),('Persistencia',y[mask-lag])]:rows.append(dict(mes=mm,rezago_intervalos=lag,modelo=name,**e.metric(y[mask],xx)))
e.save_csv(p/'persistencia_2019.csv',rows)
# Circular moving blocks of seven consecutive days, each replicate retains 365 days.
stats=np.array([[np.mean((z[d==j]-y[d==j])**2),np.mean((q[d==j]-y[d==j])**2)] for j in range(1,366)]);rng=np.random.default_rng(7162);vals=[]
for L in (1,7,14):
 starts=rng.integers(0,365,(4000,int(np.ceil(365/L))));idx=((starts[:,:,None]+np.arange(L))%365).reshape(4000,-1)[:,:365];diff=np.sqrt(stats[idx,0].mean(1))-np.sqrt(stats[idx,1].mean(1));lo,hi=np.quantile(diff,[.025,.975]);vals.append(dict(bloque_dias=L,repeticiones=4000,diferencia_RMSE=e.metric(y,z)['rmse']-e.metric(y,q)['rmse'],q025=lo,q975=hi))
e.save_csv(p/'bootstrap_bloques_2019.csv',vals)
print(vals)
