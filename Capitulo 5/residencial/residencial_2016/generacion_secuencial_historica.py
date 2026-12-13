"""Regenera una población de 300.000 casos con meteorología reconstruida hasta 2016.
Usa configuración A3 ya seleccionada retrospectivamente; no es una nueva calibración.
Uso: python generacion_cierre_2016.py /ruta/evidencia_extraida /ruta/salidas [semilla]
"""
import os,sys,time
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();seed=int(sys.argv[3]) if len(sys.argv)>3 else 1951
res=root/'Capitulo 5'/'residencial';sys.path.insert(0,str(res));os.chdir(res)
import numpy as np,pandas as pd
from artefactos import matrix,month_basis,prob,COUNTS,LOWER,UPPER,draw_homes
from reproduce import metrics
start=time.perf_counter();cl=pd.read_csv(out/'meteo_2016_reconstruida.csv',index_col=0,parse_dates=True);idx=cl.index;weather=cl[['t','rh']].values
cfg=dict(heat=.6,summer=1.,gradient=.012,blend=0,high=False)
b=matrix(idx,weather,**cfg);m=month_basis(idx,b);base_s=time.perf_counter()-start
rows=[];sums=[];coef=[]
for i,n in enumerate(COUNTS):
 t=time.perf_counter();rng=np.random.default_rng([seed,i]);left=n;batch=[];proposed=0;draw_s=eval_s=select_s=0.
 while left:
  size=min(40000,max(5000,left*10));a=time.perf_counter();h=draw_homes(i,size,rng,.35).reshape(size,-1);c=time.perf_counter();v=h@m; p=prob(v,i,6);d=time.perf_counter();pick=h[rng.random(size)<p][:left];batch.append(pick);left-=len(pick);proposed+=size;e=time.perf_counter();draw_s+=c-a;eval_s+=d-c;select_s+=e-d
  if proposed>20000000:raise RuntimeError('insuficientes configuraciones')
 a=time.perf_counter();h=np.vstack(batch);monthly=h@m;pk=monthly[:,[0,5]].max(1);assert len(h)==n and (pk>LOWER[i]).all() and (pk<=UPPER[i]).all() and monthly.min()>=0
 sums.append(monthly.sum(0));coef.append(h.sum(0));finish=time.perf_counter();rows.append(dict(seed=seed,R=i+1,casos=n,candidatos=proposed,generacion_s=draw_s,calculo_y_prob_s=eval_s,seleccion_s=select_s,cierre_categoria_s=finish-a,total_s=finish-t));print('R',i+1,'segundos',round(finish-t,2),flush=True)
a=time.perf_counter();sums=np.array(sums);coef=np.array(coef);np.testing.assert_allclose(coef@m,sums,rtol=1e-10);hour=b@coef.T;np.testing.assert_allclose(np.stack([hour[idx.month==j].sum(0) for j in range(1,13)],1),sums,rtol=1e-10);end=time.perf_counter();sim=sums.sum(0)/1e6
obs=pd.read_csv('data/edesa_tabla_publicada.csv')['2016'].values
pd.DataFrame(rows).to_csv(out/f'generacion_estratos_{seed}.csv',index=False)
pd.DataFrame([dict(seed=seed,preparacion_s=base_s,verificacion_final_s=end-a,total_s=end-start,**metrics(obs,sim),mes_maximo=int(sim.argmax()+1),capital_GWh=sim.sum()*146268/300000,capital_sesgo_pct=100*(sim.sum()*146268/300000/437.618957-1))]).to_csv(out/f'generacion_resultados_{seed}.csv',index=False)
pd.DataFrame({'mes':range(1,13),'prov_referencia_GWh':sim,'Capital_ponderado_GWh':sim*146268/300000}).to_csv(out/f'generacion_meses_{seed}.csv',index=False)
print(pd.read_csv(out/f'generacion_resultados_{seed}.csv').to_string(index=False))
