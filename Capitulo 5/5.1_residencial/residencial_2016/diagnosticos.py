"""Diagnósticos de las ejecuciones de A3, sin modelos ni resultados de simulación antecedentes."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import argparse,json,sys
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t, spearmanr
ROOT=Path(__file__).resolve().parents[1]; MODEL=ROOT/'Capitulo 5'/'residencial'
sys.path.insert(0,str(MODEL))
from artefactos import matrix,month_basis,draw_homes,prob,COUNTS,CONFIG,metrics

def summary(x):
 x=np.asarray(x,float);n=len(x);sd=x.std(ddof=1);se=sd/np.sqrt(n);d=t.ppf(.975,n-1)*se
 return dict(n=n,media=x.mean(),DE=sd,mediana=np.median(x),min=x.min(),max=x.max(),CV_pct=100*sd/abs(x.mean()) if x.mean()!=0 else np.nan,EE=se,IC95_media_inf=x.mean()-d,IC95_media_sup=x.mean()+d)

def main():
 p=argparse.ArgumentParser();p.add_argument('--meteo',type=Path,default=ROOT/'residencial_2016/resultados/meteo_2016_reconstruida.csv');p.add_argument('--benchmark',type=Path,required=True);p.add_argument('--semillas',type=Path,required=True);p.add_argument('--analisis',type=Path,required=True);a=p.parse_args();out=a.analisis;out.mkdir(parents=True,exist_ok=True)
 obsfile=pd.read_csv(MODEL/'data/referencia_energetica.csv');obs=obsfile['2016'].to_numpy();cl=pd.read_csv(a.meteo,index_col=0,parse_dates=True);idx=cl.index;x=cl[['t','rh']].values
 b=matrix(idx,x,heat=.6,summer=1,gradient=.012,blend=0,high=False);m=month_basis(idx,b)
 ref=np.load(a.benchmark/'horas_1_4.npz');co=ref['coef'];h=ref['hour'];v=(co@m).sum(0)/1e6
 # Comparadores de datos observados, calculados aquí, sin usar simulaciones precedentes.
 baselines={'Persistencia estacional (referencia Salta Capital 2015)':obsfile['2015'].to_numpy(),'Media de referencia Salta Capital 2016 (diagnóstico interno)':np.full(12,obs.mean()),'A3 (semilla 1951)':v}
 pd.DataFrame([dict(serie=name,**metrics(obs,y)) for name,y in baselines.items()]).to_csv(out/'referencias_comparativas.csv',index=False)
 # Una realización por semilla; los ensayos repetidos no cuentan como muestras independientes.
 paths=[a.benchmark/'horas_1_4.npz',*sorted(a.semillas.glob('horas_*_4.npz'),key=lambda p:int(p.stem.split('_')[1]))]
 seedrows=[]; monthly=[]; category=[]; hours=[]
 for f in paths:
  z=np.load(f);hh=z['hour'];cc=z['coef'];seed=1951 if f.parent==a.benchmark else 1951+int(f.stem.split('_')[1]);vv=(cc@m).sum(0)/1e6;pp=hh.sum(1)/1000
  np.testing.assert_allclose(b@cc.T,hh,rtol=1e-10,atol=1e-8)
  seedrows.append(dict(semilla=seed,**metrics(obs,vv),pico_horario_MW=pp.max(),factor_carga=pp.mean()/pp.max(),spearman=spearmanr(obs,vv).statistic))
  for i,value in enumerate((cc@m).sum(1)/1e6):category.append(dict(semilla=seed,R=i+1,GWh=value))
  monthly.append(vv);hours.append(pp)
 seeds=pd.DataFrame(seedrows);seeds.to_csv(out/'metricas_por_semilla.csv',index=False)
 pd.DataFrame([dict(indicador=k,**summary(seeds[k])) for k in seeds.columns if k!='semilla']).to_csv(out/'resumen_estadistico_semillas.csv',index=False)
 pd.DataFrame([dict(mes=j+1,**summary(np.array(monthly)[:,j])) for j in range(12)]).to_csv(out/'incertidumbre_mensual.csv',index=False)
 cat=pd.DataFrame(category);pd.DataFrame([dict(R=i,**summary(g.GWh)) for i,g in cat.groupby('R')]).to_csv(out/'incertidumbre_estratos.csv',index=False)
 # Estabilidad temporal del perfil, diferencias por mes, y magnitudes de potencia media horaria.
 hourly=pd.DataFrame(h,index=idx,columns=[f'R{i}_kWh' for i in range(1,6)]);hourly['total_kWh']=h.sum(1);hourly['temperatura_C']=x[:,0];hourly['humedad_pct']=x[:,1];hourly['meteorologia_observada']=cl.observada;hourly.to_csv(out/'perfil_horario_1951.csv',index_label='fecha_hora')
 arr=np.array(hours);pwr=h.sum(1)/1000;monthdays=idx.days_in_month.to_numpy();pd.DataFrame([dict(mes=j,potencia_media_MW=pwr[idx.month==j].mean(),pico_medio_horario_MW=pwr[idx.month==j].max(),factor_carga=pwr[idx.month==j].mean()/pwr[idx.month==j].max(),energia_diaria_media_GWh=v[j-1]/monthdays[np.flatnonzero(idx.month==j)[0]]) for j in range(1,13)]).to_csv(out/'perfil_mensual_potencia.csv',index=False)
 pd.DataFrame([dict(hora=j,media_MW=pwr[idx.hour==j].mean(),p05_MW=np.quantile(pwr[idx.hour==j],.05),p95_MW=np.quantile(pwr[idx.hour==j],.95)) for j in range(24)]).to_csv(out/'perfil_diurno.csv',index=False)
 res=v-obs; diag=dict(potencia_media_MW=float(pwr.mean()),max_media_horaria_MW=float(pwr.max()),fecha_max_media_horaria=str(idx[pwr.argmax()]),min_media_horaria_MW=float(pwr.min()),factor_carga=float(pwr.mean()/pwr.max()),residuo_medio_GWh=float(res.mean()),residuo_DE_GWh=float(res.std(ddof=1)),mediana_error_absoluto_GWh=float(np.median(abs(res))),max_error_absoluto_GWh=float(abs(res).max()),mes_max_error=int(abs(res).argmax()+1),max_diferencia_semillas_hora_MW=float(np.ptp(arr,axis=0).max()),max_diferencia_horaria_entre_modos_kWh=float(max(np.max(abs(np.load(f)['hour']-h)) for f in a.benchmark.glob('horas_*.npz'))))
 # Pruebas de respuesta térmica/higrométrica usando la misma población (no se reclasifica).
 hv=[]
 for delta in [-10,0,10]:
  xx=x.copy();xx[:,1]=np.clip(xx[:,1]+delta,0,100);bb=matrix(idx,xx,heat=.6,summer=1,gradient=.012,blend=0,high=False);vv=(co@month_basis(idx,bb)).sum(0)/1e6
  hv.append(dict(caso=f'HR {delta:+d} pp',**metrics(obs,vv)))
 pd.DataFrame(hv).to_csv(out/'sensibilidad_humedad.csv',index=False)
 tt=x[:,0];rr=x[:,1];te=tt+.035*np.maximum(0,rr-70);cold=np.clip((18-tt)/12,0,1);cool=np.clip((te-23)/5,0,1);fan=np.clip((tt-23)/5,0,1)
 diag.update(horas_hr_mayor70=int((rr>70).sum()),horas_hr_mayor70_sin_refrigeracion=int(((rr>70)&(te<=23)).sum()),horas_refrigeracion_positiva=int((cool>0).sum()),horas_calefaccion_positiva=int((cold>0).sum()),horas_ventilacion_positiva=int((fan>0).sum()))
 # Tasas efectivas de aceptación retenida y resultados de controles internos.
 tcat=pd.read_csv(a.benchmark/'tiempos_estratos.csv');trun=pd.read_csv(a.benchmark/'tiempos_corridas.csv');base=tcat[(tcat.repeticion==1)&(tcat.procesos==4)].sort_values('R');base=base.assign(tasa_retenida_pct=100*base.casos/base.candidatos);base[['R','casos','candidatos','tasa_retenida_pct']].to_csv(out/'admision.csv',index=False)
 diag.update(total_candidatos=int(base.candidatos.sum()),tasa_retenida_pct=float(100*base.casos.sum()/base.candidatos.sum()),error_balance_max_kWh=float(trun.max_error_balance_kWh.max()),procesos_generacion=int(base.pid_generacion.nunique()),procesos_simulacion=int(base.pid_simulacion.nunique()))
 pair=trun.pivot(index='repeticion',columns='procesos',values='total_s');pd.DataFrame(dict(repeticion=pair.index,total_1_s=pair[1],total_4_s=pair[4],aceleracion=pair[1]/pair[4],reduccion_pct=100*(1-pair[4]/pair[1]))).to_csv(out/'comparacion_pareada.csv',index=False)
 # Repeticiones independientes de los pilotos ponderados; tamaños de muestra efectivos.
 pilots=[]
 for rep in range(1,6):
  for rho,exps in [(0,[6]),(.35,[0,2,4,6,8]),(.65,[6])]:
   vs=[draw_homes(i,40000,np.random.default_rng([910,i,rep]),rho).reshape(-1,62)@m for i in range(5)]
   for e in exps:
    ps=[prob(vv,i,e) for i,vv in enumerate(vs)];ess=[pp.sum()**2/(pp@pp) if pp.sum()>0 else 0 for pp in ps]
    if not all(pp.sum()>0 for pp in ps):
     pilots.append(dict(rep=rep,rho=rho,exponente=e,GWh=np.nan,RMSE=np.nan,ESS_min=min(ess)));continue
    sv=sum((pp@vv)*n/pp.sum() for pp,vv,n in zip(ps,vs,COUNTS))/1e6
    pilots.append(dict(rep=rep,rho=rho,exponente=e,GWh=sv.sum(),RMSE=metrics(obs,sv)['rmse_gwh'],ESS_min=min(ess)))
 pildf=pd.DataFrame(pilots);pildf.to_csv(out/'pilotos_repetidos.csv',index=False);pildf.groupby(['rho','exponente']).agg(GWh=('GWh','mean'),DE=('GWh','std'),RMSE=('RMSE','mean'),ESS_min=('ESS_min','min'),n=('GWh','count')).reset_index().to_csv(out/'resumen_pilotos_repetidos.csv',index=False)
 (out/'diagnosticos.json').write_text(json.dumps(diag,indent=2,ensure_ascii=False));print(json.dumps(diag,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
