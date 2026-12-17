"""Análisis de A3: resultados, sensibilidad y reproducibilidad. Tablas del Anexo 1.2."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import sys,json,argparse
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1]; MODEL=ROOT/'Capitulo 5'/'residencial'; REF=ROOT/'residencial_2016'/'resultados'
sys.path.insert(0,str(MODEL))
from artefactos import matrix,month_basis,draw_homes,prob,COUNTS,CONFIG,KW,KINDS,ratio,validate_inputs,metrics

def main():
 p=argparse.ArgumentParser();p.add_argument('--meteo',type=Path,default=ROOT/'residencial_2016/resultados/meteo_2016_reconstruida.csv');p.add_argument('--benchmark',type=Path,required=True);p.add_argument('--semillas',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out;out.mkdir(exist_ok=True,parents=True);validate_inputs()
 obs=pd.read_csv(MODEL/'data/referencia_energetica.csv')['2016'].values
 cl=pd.read_csv(a.meteo,index_col=0,parse_dates=True);idx=cl.index;x=cl[['t','rh']].values
 b=matrix(idx,x,heat=.6,summer=1,gradient=.012,blend=0,high=False);m=month_basis(idx,b)
 ref=np.load(a.benchmark/'horas_1_4.npz');coef=ref['coef'];hour=ref['hour'];v=(coef@m).sum(0)/1e6;dev=(coef*b.sum(0)).reshape(5,2,31).sum(1)/1e6;cat=dev.sum(1);np.testing.assert_allclose(v.sum(),cat.sum(),rtol=1e-12)
 maxdiff=0.
 for f in sorted(a.benchmark.glob('horas_*.npz')):
  q=np.load(f);maxdiff=max(maxdiff,float(np.max(abs(q['hour']-hour))));np.testing.assert_allclose(q['hour'],hour,rtol=1e-12,atol=1e-10)
 res=v-obs;score=metrics(obs,v);score.update(peak=int(v.argmax()+1),peak_value=float(v.max()),sum_abs=float(abs(res).sum()),spearman=float(spearmanr(obs,v).statistic),max_hora_diff_kWh=maxdiff,rmse_sin_mes_min=float(min(np.sqrt(np.mean(np.delete(res,i)**2)) for i in range(12))),rmse_sin_mes_max=float(max(np.sqrt(np.mean(np.delete(res,i)**2)) for i in range(12))))
 pd.DataFrame(dict(mes=range(1,13),referencia_GWh=obs,A3_GWh=v,residuo_GWh=res)).to_csv(out/'balances_mensuales.csv',index=False)
 pd.DataFrame(dict(R=range(1,6),viviendas=COUNTS,GWh=cat,kWh_por_vivienda=cat*1e6/COUNTS,participacion_pct=100*cat/cat.sum())).to_csv(out/'balances_estratos.csv',index=False)
 w=KW*1000*ratio(False);w[22:26]*=CONFIG.parametro.values[22:26]
 pd.DataFrame(dict(equipo=CONFIG.equipo,potencia_base_W=KW*1000,potencia_efectiva_W=w,tipo=KINDS,parametro=CONFIG.parametro,GWh=dev.sum(0),participacion_pct=100*dev.sum(0)/cat.sum())).to_csv(out/'potencias_y_energia.csv',index=False)
 rows=[];monthly=[]
 for f in [a.benchmark/'meses_1_4.csv',*sorted(a.semillas.glob('meses_*_4.csv'))]:
  vv=pd.read_csv(f).A3_GWh.to_numpy();seed=1951 if f.parent==a.benchmark else 1951+int(f.stem.split('_')[1]);rows.append(dict(semilla=seed,**metrics(obs,vv)));monthly.append(vv)
 s=pd.DataFrame(rows);s.to_csv(out/'semillas.csv',index=False);arr=np.array(monthly);pd.DataFrame(dict(mes=range(1,13),media=arr.mean(0),DE=arr.std(0,ddof=1),min=arr.min(0),max=arr.max(0))).to_csv(out/'dispersion_mensual.csv',index=False)
 score.update(semillas_n=len(s),semillas_media=float(s.sim_gwh.mean()),semillas_DE=float(s.sim_gwh.std()),semillas_CV_pct=float(100*s.sim_gwh.std()/s.sim_gwh.mean()),semillas_min=float(s.sim_gwh.min()),semillas_max=float(s.sim_gwh.max()))
 sens=[]
 for rho,exps in [(0,[6]),(.35,[0,2,4,6,8]),(.65,[6])]:
  vs=[draw_homes(i,40000,np.random.default_rng(910+i),rho).reshape(-1,62)@m for i in range(5)]
  for e in exps:
   ps=[prob(vv,i,e) for i,vv in enumerate(vs)];assert all(pp.sum()>0 for pp in ps);sv=sum((pp@vv)*n/pp.sum() for pp,vv,n in zip(ps,vs,COUNTS))/1e6;sens.append(dict(tipo='piloto ponderado',caso=f'rho={rho}; exponente={e}',**metrics(obs,sv),p_min=float(min(pp.mean() for pp in ps))))
 for name,bb in [('temperatura -2 C',matrix(idx,x,heat=.6,summer=1,gradient=.012,blend=0,dt=-2)),('temperatura +2 C',matrix(idx,x,heat=.6,summer=1,gradient=.012,blend=0,dt=2)),('potencias -10%',b*.9),('potencias +10%',b*1.1),('DVD 15 W',b*np.where(np.tile(np.arange(31),2)==7,.75,1)),('DVD 25 W',b*np.where(np.tile(np.arange(31),2)==7,1.25,1))]:
  sv=(coef@month_basis(idx,bb)).sum(0)/1e6;sens.append(dict(tipo='poblacion fija',caso=name,**metrics(obs,sv),p_min=None))
 pd.DataFrame(sens).to_csv(out/'sensibilidad.csv',index=False)
 t=pd.read_csv(a.benchmark/'tiempos_corridas.csv');tc=pd.read_csv(a.benchmark/'tiempos_estratos.csv');t.groupby('procesos')[['total_s','generacion_poblacion_s','simulacion_poblacion_s','preparacion_s']].agg(['mean','std','median']).to_csv(out/'tiempos_globales.csv');tc.groupby(['procesos','R'])[['generacion_total_s','simulacion_total_s']].agg(['mean','std','median']).to_csv(out/'tiempos_categorias.csv')
 med=t.groupby('procesos').total_s.median();score.update(t1=float(med[1]),t4=float(med[4]),reduccion_pct=float(100*(1-med[4]/med[1])),aceleracion=float(med[1]/med[4]),eficiencia_pct=float(100*med[1]/med[4]/4))
 (out/'indicadores.json').write_text(json.dumps(score,indent=2,ensure_ascii=False));print(json.dumps(score,indent=2))
if __name__=='__main__':main()
