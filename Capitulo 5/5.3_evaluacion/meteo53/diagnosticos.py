# Reuse model and disaggregation functions without executing main simulation.
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'simular.py').read_text().split('raw=pd.read_csv')[0])
# Deterministic alternative: daily means held constant; only a diagnostic reference.
err={k:[] for k in ['constante','analogo_1','analogo_2','analogo_3','analogo_4','analogo_5']}
for i in np.flatnonzero(dates.year==2019):
 date=dates[i];t=f[i];ix,vs=analogs(date.month,t); ref=net(date.month,date.dayofyear,vals[i]);obs=a[i*96:(i+1)*96,6]; alternatives=[np.tile(t[2:4],(96,1)),*vs]
 for k,v in zip(err,alternatives):
  y=net(date.month,date.dayofyear,v);err[k].append(np.column_stack((v-vals[i],y-ref,y-obs)))
rows=[]
for k,parts in err.items():
 z=np.vstack(parts);rows.append([k,len(z),*np.sqrt(np.mean(z*z,axis=0)),*np.mean(z,axis=0)])
q=pd.DataFrame(rows,columns=['metodo','n','RMSE_T','RMSE_HR','RMSE_RNA_vs_original','RMSE_RNA_vs_respuesta','sesgo_T','sesgo_HR','sesgo_RNA_vs_original','sesgo_RNA_vs_respuesta']);q.to_csv(P/'comparacion_desagregacion_2019.csv',index=False);print(q.to_string(index=False))
# Quantify transitions between reconstructed calendar days, comparing adjacent within-day changes.
c=pd.read_csv(P.parent/'Salta_Aero_2020_2025_clima_15min_reconstruido.csv'); x=c[['temperatura_C_estimada','humedad_relativa_pct_estimada']].to_numpy().reshape(-1,96,2);between=np.abs(x[1:,0]-x[:-1,-1]);inside=np.abs(np.diff(x,axis=1)).reshape(-1,2);rows=[]
for label,v in [('dentro_jornada',inside),('entre_jornadas',between)]:rows.append([label,len(v),*np.mean(v,axis=0),*np.quantile(v,.95,axis=0),*np.max(v,axis=0)])
q=pd.DataFrame(rows,columns=['transicion','n','media_T','media_HR','p95_T','p95_HR','max_T','max_HR']);q.to_csv(P/'continuidad.csv',index=False);print(q.to_string(index=False))
