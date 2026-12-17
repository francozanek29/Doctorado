"""Diagnóstico por mes y extrapolación meteorológica de la prueba 2019."""
from pathlib import Path
import json,csv,sys,numpy as np
import entrenar as e
p=e.O;a,quality=e.read_book(Path(sys.argv[1]));out=[];des=[];scales=[];residual=[]
for m in range(1,13):
 d=p/f'{m:02}';r=list(csv.DictReader(open(d/'predicciones.csv',encoding='utf-8-sig')));mdl=json.load(open(d/'modelo_evaluacion.json'));f=json.load(open(d/'refinamiento.json'));v=np.array(mdl['scaler']);scales.append(dict(mes=m,media_T=v[0],de_T=v[1],media_HR=v[2],de_HR=v[3],media_Y=v[4],de_Y=v[5]));a1=a[a[:,1]==m];mp={(int(k[0]),int(k[7])):k for k in a1};tr=np.array([mp[(int(i['year']),int(i['row']))] for i in r if i['split']=='train']);te=np.array([mp[(int(i['year']),int(i['row']))] for i in r if i['split']=='test_2019']);q=[i for i in r if i['split']=='test_2019'];z=np.array([float(i['predicted']) for i in q]);y=te[:,6];outside=((te[:,4:6]<tr[:,4:6].min(axis=0))|(te[:,4:6]>tr[:,4:6].max(axis=0))).any(axis=1)
 out.append(dict(mes=m,entrenamiento=len(tr),validacion=sum(i['split']=='validation' for i in r),prueba=len(te),semilla=mdl['seed'],iteraciones=f['selected_budget'],RMSE_entrenamiento=e.metric(tr[:,6],np.array([float(i['predicted']) for i in r if i['split']=='train']))['rmse'],RMSE_validacion=min(f['rmse_500'],f['rmse_1500']),RMSE_2019=e.metric(y,z)['rmse'],MAE_2019=e.metric(y,z)['mae'],MAPE_2019=e.metric(y,z)['mape'],sesgo_2019=e.metric(y,z)['bias'],fuera_rango_T_HR=int(outside.sum()),dentro_rango=int((~outside).sum()),RMSE_fuera=e.metric(y[outside],z[outside])['rmse'] if outside.any() else None,RMSE_dentro=e.metric(y[~outside],z[~outside])['rmse'] if (~outside).any() else None))
 for split in ['train','validation','test_2019']:
  b=np.array([mp[(int(i['year']),int(i['row']))] for i in r if i['split']==split]);
  for col,name in [(4,'Temperatura'),(5,'Humedad relativa'),(6,'Consumo esperado')]:des.append(dict(mes=m,particion=split,variable=name,n=len(b),media=float(b[:,col].mean()),desviacion_poblacional=float(b[:,col].std()),minimo=float(b[:,col].min()),maximo=float(b[:,col].max())))
 for h in range(24):
  q2=te[:,3].astype(int)//4==h;residual.append(dict(mes=m,hora=h,**e.metric(y[q2],z[q2])))
for name,rows in [('resumen_mensual_RNA',out),('descriptivos_por_particion',des),('escaladores',scales),('residuos_por_hora',residual)]:e.save_csv(p/(name+'.csv'),rows)
print('Fuera rango',sum(x['fuera_rango_T_HR'] for x in out),'de',sum(x['prueba'] for x in out))
