"""Comprobación de la población completa, distribuciones y estabilidad por tamaño."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,sys,json
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'Capitulo 5/residencial'))
from artefactos import COUNTS,LOWER,UPPER,metrics

def main():
 p=argparse.ArgumentParser();p.add_argument('--individual',type=Path,required=True);p.add_argument('--benchmark',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out;out.mkdir(exist_ok=True,parents=True)
 z=np.load(a.individual);assert set(z.files)=={f'R{i}' for i in range(1,6)};annual=[];summary=[];prefix=[];vv=[];obs=pd.read_csv(ROOT/'Capitulo 5/residencial/data/referencia_energetica.csv')['2016'].to_numpy()
 for i,N in enumerate(COUNTS):
  h=z[f'R{i+1}'];assert h.shape==(N,12) and np.isfinite(h).all() and (h>=0).all();mx=h[:,[0,5]].max(1);assert (mx>max(0,LOWER[i])).all() and (mx<=UPPER[i]).all();annual.append(h.sum(1));vv.append(h.sum(0));q=np.quantile(annual[-1],[0,.05,.25,.5,.75,.95,1]);summary.append(dict(R=i+1,n=N,media_kWh=annual[-1].mean(),DE_kWh=annual[-1].std(ddof=1),min_kWh=q[0],p05_kWh=q[1],p25_kWh=q[2],mediana_kWh=q[3],p75_kWh=q[4],p95_kWh=q[5],max_kWh=q[6],min_pico_ene_jun_kWh=mx.min(),max_pico_ene_jun_kWh=mx.max(),fuera_banda_ene_jun=0,supera_techo_otro_mes=int((h.max(1)>UPPER[i]).sum())))
  for j in range(12):prefix.append(dict(R=i+1,mes=j+1,media_kWh=h[:,j].mean(),DE_kWh=h[:,j].std(ddof=1),p05_kWh=np.quantile(h[:,j],.05),mediana_kWh=np.median(h[:,j]),p95_kWh=np.quantile(h[:,j],.95)))
 ref=pd.read_csv(a.benchmark/'estratos_1_4.csv',index_col=0).values;np.testing.assert_allclose(np.array(vv)/1e6,ref,rtol=1e-10,atol=1e-9)
 pd.DataFrame(summary).to_csv(out/'distribucion_consumo_individual.csv',index=False);pd.DataFrame(prefix).to_csv(out/'estadistica_individual_mensual.csv',index=False)
 # Prefijos estratificados anidados; solo diagnóstico de convergencia de la media, nunca sustitución de la corrida completa.
 rows=[]
 for size in [3000,10000,30000,100000,141043]:
  counts=np.maximum(1,np.floor(COUNTS*size/141043).astype(int));remainder=size-counts.sum();order=np.argsort(-(COUNTS*size/141043-counts));
  for j in order[:remainder]:counts[j]+=1
  assert counts.sum()==size
  est=sum(z[f'R{i+1}'][:n].mean(0)*N for i,(n,N) in enumerate(zip(counts,COUNTS)))/1e6;true=np.array(vv).sum(0)/1e6
  rows.append(dict(n=size,**{f'n_R{i+1}':int(c) for i,c in enumerate(counts)},GWh=est.sum(),error_vs_141043_pct=100*(est.sum()/true.sum()-1),RMSE_EDESA_GWh=metrics(obs,est)['rmse_gwh']))
 pd.DataFrame(rows).to_csv(out/'convergencia_prefijos.csv',index=False)
 print('141043 viviendas: 1692516 consumos mensuales, 0 incumplimientos enero/junio, balances por estrato coincidentes.')
if __name__=='__main__':main()
