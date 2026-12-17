from pathlib import Path
import numpy as np,pandas as pd,json
from zipfile import ZipFile
from lxml import etree as E
from scipy.stats import spearmanr
D=Path(__file__).resolve().parent; R=D.parent
src=R/'historicos_CAMMESA_72.csv'
h=pd.read_csv(src); assert len(h)==72 and not h.duplicated(['anio','mes']).any()
m=pd.read_csv(D/'comparaciones_mensuales.csv'); preds=pd.read_csv(D/'predicciones_2020_2025.csv'); assert len(preds)==210432 and not preds.fecha_hora.duplicated().any(); assert np.isfinite(preds.RNA).all()
check=preds.groupby(['anio','mes']).RNA.sum().reset_index();assert np.allclose(check.RNA,m.suma,rtol=1e-12)
x=h.merge(m,on=['anio','mes'],validate='one_to_one').sort_values(['anio','mes']);assert len(x)==72 and (x.historico>0).all()
x['error']=x.suma-x.historico;x['abs_error']=abs(x.error);x['error_pct']=100*x.error/x.historico;x['ape']=abs(x.error_pct);x['cuadrado']=x.error**2;x['fuera_pct']=100*x.fuera/x.n
x['historico_diario']=x.historico/(x.n/96);x['simulado_diario']=x.suma/(x.n/96)
x['persistencia']=x.groupby('mes').historico.shift(1)
# no target-based scaling

def metrics(g,col='suma'):
 o=g.historico.to_numpy();p=g[col].to_numpy();e=p-o;n=len(o); mse=np.mean(e*e);bias=e.mean();ss=np.sum((o-o.mean())**2)
 return dict(n=n,historico=o.sum(),simulado=p.sum(),RMSE=np.sqrt(mse),nRMSE=100*np.sqrt(mse)/o.mean(),MAE=np.mean(abs(e)),MAPE=np.mean(abs(100*e/o)),sMAPE=np.mean(200*abs(e)/(abs(o)+abs(p))),WAPE=100*np.sum(abs(e))/np.sum(o),MBE=bias,PBIAS=100*np.sum(e)/np.sum(o),MedAE=np.median(abs(e)),MaxAE=max(abs(e)),SD=np.std(e,ddof=0),Pearson=np.corrcoef(o,p)[0,1],Spearman=spearmanr(o,p).statistic,R2=1-n*mse/ss if ss>0 else np.nan,sesgo_cuadratico_pct=100*bias*bias/mse if mse else 0,positivos=int((e>0).sum()),negativos=int((e<0).sum()),diferencia=p.sum()-o.sum())
a=pd.DataFrame([dict(periodo=str(y),**metrics(g)) for y,g in x.groupby('anio')]+[dict(periodo='2020–2025',**metrics(x)),dict(periodo='2022–2025',**metrics(x[x.anio>=2022])),dict(periodo='2020–2021',**metrics(x[x.anio<=2021]))]);b=pd.DataFrame([dict(mes=int(y),**metrics(g)) for y,g in x.groupby('mes')]);comp=x[x.anio>=2021];c=pd.DataFrame([dict(modelo=model,**metrics(comp,col)) for model,col in [('RNA','suma'),('Persistencia estacional','persistencia')]])
for file,df in [('comparacion_72.csv',x),('metricas_anuales.csv',a),('metricas_por_mes.csv',b),('comparador_2021_2025.csv',c)]:df.to_csv(D/file,index=False,encoding='utf-8-sig')
print(a[['periodo','RMSE','MAPE','PBIAS','Pearson','R2','sesgo_cuadratico_pct']].to_string(index=False));print(c[['modelo','RMSE','MAE','MAPE']]); print(x.loc[x.abs_error.idxmax(),['anio','mes','error','error_pct']])
