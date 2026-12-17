from pathlib import Path
import numpy as np,pandas as pd,json,datetime as dt
D=Path(__file__).parent; R=D.parent.parent/'5.2_RNA'; S=R/'Capitulo_5/5.2_dimensionamiento/seleccion'; a=np.load(D/'training.npy'); dates=pd.to_datetime(a[::96,0].astype(int).astype(str),format='%Y')+pd.to_timedelta(a[::96,2]-1,unit='D'); vals=a[:,4:6].reshape(-1,96,2)
def daily(v):return np.array([v[:,0].min(),v[:,0].max(),v[:,0].mean(),v[:,1].mean()])
f=np.array([daily(v) for v in vals]); parts=pd.read_csv(R/'nuevos/particiones_dias.csv'); keys=set(zip(parts[parts.split=='train'].year,parts[parts.split=='train'].day)); mask=np.array([(int(y),int(d)) in keys for y,d in a[::96][:,[0,2]]]); models={m:json.loads((S/'pesos'/f'{m:02}_seleccionada.json').read_text()) for m in range(1,13)}
def net(m,day,v):
 p=np.array(models[m]['scaler']); w=[np.array(x) for x in models[m]['weights']];b=[np.array(x) for x in models[m]['biases']];x=np.column_stack([np.full(96,(day-1)/365),np.arange(96)/95,(v[:,0]-p[0])/p[1],(v[:,1]-p[2])/p[3]]);return (np.tanh(x@w[0]+b[0])@w[1]+b[1]).ravel()*p[5]+p[4]
def reconstruct(t,anchor):
 lo,hi,avg,hum=t;x=anchor[:,0];q=(x-x.min())/max(np.ptp(x),1e-12); target=(avg-lo)/max(hi-lo,1e-12); # monotone clipped offset preserving endpoints
 if hi==lo:T=np.full(96,lo)
 else:
  qmin=q==0;qmax=q==1;target=np.clip(target,qmax.mean(),1-qmin.mean());l=-1.;r=1.
  for _ in range(45):
   mid=(l+r)/2;v=np.clip(q+mid,0,1);v[qmin]=0;v[qmax]=1
   if v.mean()<target:l=mid
   else:r=mid
  T=lo+(hi-lo)*v
 l=-100.;r=100.;h=anchor[:,1]
 for _ in range(45):
  mid=(l+r)/2;H=np.clip(h+mid,0,100)
  if H.mean()<hum:l=mid
  else:r=mid
 return np.column_stack((T,H))
def analogs(m,t):
 inds=np.flatnonzero(mask&(dates.month==m)); scale=f[inds].std(0); dist=np.sum(((f[inds]-t)/np.maximum(scale,1e-9))**2,axis=1); ix=inds[np.argsort(dist,kind='stable')[:5]];return ix,[reconstruct(t,vals[i]) for i in ix]
raw=pd.read_csv(D/'daily_raw.csv'); raw.fecha=pd.to_datetime(raw.fecha);cols=['Tmin','Tmax','Tmedia','HRmedia']; x=raw[cols].apply(pd.to_numeric,errors='coerce');miss=x.isna(); x=x.interpolate(limit_area='inside');x.Tmin=np.minimum(x.Tmin,x.Tmedia);x.Tmax=np.maximum(x.Tmax,x.Tmedia);x.Tmedia=x.Tmedia.clip(x.Tmin,x.Tmax);x.HRmedia=x.HRmedia.clip(0,100);assert not x.isna().any().any(); assert len(raw)==2192 and raw.fecha.equals(pd.Series(pd.date_range('2020-01-01','2025-12-31')))
records=[]; predictions=[]; dd=[]; qa=[]; back=[]
for i,date in enumerate(raw.fecha):
 t=x.iloc[i].to_numpy(); m=date.month; day=date.dayofyear; ix,vs=analogs(m,t);v=vs[0];y=np.array([net(m,day,w) for w in vs]);p=np.array(models[m]['scaler']); train=f # range training by month
 ar=a[(a[:,1]==m)&np.repeat(mask,96),4:6]; out=((v<ar.min(0))|(v>ar.max(0))).any(1); flag=';'.join(c for c in cols if miss.loc[i,c]) or 'ninguno'; ts=pd.date_range(date,periods=96,freq='15min');n=96
 records.extend(zip(ts.strftime('%Y-%m-%d %H:%M'),[date.year]*n,[m]*n,[day]*n,[h//4+(h%4)*.15 for h in range(n)],v[:,0],v[:,1],[87047]*n,[dates[ix[0]].strftime('%Y-%m-%d')]*n,[flag]*n));predictions.extend(zip(ts.strftime('%Y-%m-%d %H:%M'),[date.year]*n,[m]*n,y[0],y.min(0),y.max(0),out.astype(int)));dd.append([date,*t,flag,dates[ix[0]],y[0].sum(),*y.sum(1),int(out.sum()),int((y[0]<0).sum())]);qa.append(np.abs(daily(v)-t))
for i in np.flatnonzero(dates.year==2019):
 date=dates[i]; ix,vs=analogs(date.month,f[i]);v=vs[0];y=net(date.month,date.dayofyear,v);ref=net(date.month,date.dayofyear,vals[i]); obs=a[i*96:(i+1)*96,6];back.append(np.column_stack([np.full(96,date.month),v-vals[i],y-ref,y-obs,ref-obs]))
cl=pd.DataFrame(records,columns=['fecha_hora','anio','mes','dia_anual','hora_HH.MM','temperatura_C_estimada','humedad_relativa_pct_estimada','OMM','fecha_plantilla','campos_diarios_imputados']);pr=pd.DataFrame(predictions,columns=['fecha_hora','anio','mes','RNA_escala_original','min_5_analogos','max_5_analogos','fuera_rango_ajuste']);daily_out=pd.DataFrame(dd,columns=['fecha','Tmin','Tmax','Tmedia','HRmedia','imputados','analogo','suma','a1','a2','a3','a4','a5','fuera_rango','negativos']);daily_out['anio']=daily_out.fecha.dt.year;daily_out['mes']=daily_out.fecha.dt.month;daily_out.to_csv(D/'diarios_auditados.csv',index=False);cl.to_csv(D.parent/'Salta_Aero_2020_2025_clima_15min_reconstruido.csv',index=False,float_format='%.9f');pr.to_csv(D.parent/'Salta_Aero_2020_2025_RNA.csv',index=False,float_format='%.9f');
agg=daily_out.groupby(['anio','mes']).agg(dias=('suma','size'),suma=('suma','sum'),Tmedia=('Tmedia','mean'),HRmedia=('HRmedia','mean'),fuera_rango=('fuera_rango','sum'),negativos=('negativos','sum'),a1=('a1','sum'),a2=('a2','sum'),a3=('a3','sum'),a4=('a4','sum'),a5=('a5','sum')).reset_index();agg['media']=agg.suma/(agg.dias*96);agg['min_5']=agg[['a1','a2','a3','a4','a5']].min(axis=1);agg['max_5']=agg[['a1','a2','a3','a4','a5']].max(axis=1);agg.to_csv(D.parent/'RNA_2020_2025_resumen_mensual.csv',index=False); annual=daily_out.groupby('anio').agg(dias=('suma','size'),suma=('suma','sum'),fuera_rango=('fuera_rango','sum'),negativos=('negativos','sum'),a1=('a1','sum'),a2=('a2','sum'),a3=('a3','sum'),a4=('a4','sum'),a5=('a5','sum')).reset_index();annual['media']=annual.suma/(annual.dias*96);annual['min_5']=annual[['a1','a2','a3','a4','a5']].min(axis=1);annual['max_5']=annual[['a1','a2','a3','a4','a5']].max(axis=1);annual.to_csv(D/'anual.csv',index=False); b=np.vstack(back);bs=[]
for m in range(13):
 z=b if m==0 else b[b[:,0]==m];bs.append([m,len(z),*np.sqrt(np.mean(z[:,1:]**2,axis=0)),*np.mean(z[:,1:],axis=0)])
backdf=pd.DataFrame(bs,columns=['mes','n','RMSE_T','RMSE_HR','RMSE_RNA_recon_vs_original','RMSE_RNA_recon_vs_respuesta','RMSE_RNA_original_vs_respuesta','sesgo_T','sesgo_HR','sesgo_RNA_recon_vs_original','sesgo_RNA_recon_vs_respuesta','sesgo_RNA_original_vs_respuesta']);backdf.to_csv(D/'validacion_reconstruccion_2019.csv',index=False);print('QA',np.max(qa,axis=0),'rows',len(cl),'train days',mask.sum());print(annual.to_string(index=False));print(backdf.iloc[0]);print('imputados',daily_out[daily_out.imputados!='ninguno'].to_string(index=False));print('minmax',pr.RNA_escala_original.min(),pr.RNA_escala_original.max());
