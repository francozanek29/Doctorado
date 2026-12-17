from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import numpy as np, csv, json, datetime as dt, calendar
D=Path(__file__).resolve().parent; ROOT=D.parent; S=ROOT.parent/'5.2_RNA/Capitulo_5/5.2_dimensionamiento/seleccion'; W='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
source=ROOT/'BaseDatos20202025.xlsx'; hist=np.load(ROOT/'meteo53/training.npy'); parts=list(csv.DictReader(open(ROOT.parent/'5.2_RNA/nuevos/particiones_dias.csv',encoding='utf-8-sig'))); keys={(int(r['year']),int(r['day'])) for r in parts if r['split']=='train'}; mask=np.array([(int(y),int(d)) in keys for y,d in hist[:,[0,2]]]); models={m:json.loads((S/'pesos'/f'{m:02}_seleccionada.json').read_text()) for m in range(1,13)}
def net(m,day,slot,T,H):
 p=np.array(models[m]['scaler']); w=[np.array(x) for x in models[m]['weights']];b=[np.array(x) for x in models[m]['biases']];x=np.column_stack([(day-1)/365,slot/95,(T-p[0])/p[1],(H-p[2])/p[3]]);return (np.tanh(x@w[0]+b[0])@w[1]+b[1]).ravel()*p[5]+p[4]
def save(name,rows):
 with open(D/name,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# independently verify inference against archive, using actual historical rows
pred=list(csv.DictReader(open(S/'predicciones.csv',encoding='utf-8-sig'))); h19=hist[hist[:,0]==2019]; ref=np.array([float(r['seleccionada']) for r in pred if r['year']=='2019']); obs=h19[:,6]; pred19=np.empty(len(h19)); bounds={};
for m in range(1,13):
 q=h19[:,1]==m;v=h19[q];pred19[q]=net(m,v[:,2],np.arange(len(v))%96,v[:,4],v[:,5]); tr=hist[(hist[:,1]==m)&mask,4:6];bounds[m]=(tr.min(0),tr.max(0))
assert np.max(abs(ref-pred19))<1e-9
# read supplied spreadsheet directly from OOXML, no modification
rows=[]; monthly=[]; annual=[]; daily=[]; validation=[]; series={}
with ZipFile(source) as z:
 names=[e.get('name') for e in E.fromstring(z.read('xl/workbook.xml')).find(W+'sheets')]; assert names==[str(y) for y in range(2020,2026)],names
 for k,y in enumerate(range(2020,2026),1):
  root=E.fromstring(z.read(f'xl/worksheets/sheet{k}.xml')); r=root.find(W+'sheetData'); vals=np.array([[float(c.findtext(W+'v')) for c in row] for row in list(r)[1:]]);n=(365+calendar.isleap(y))*96; assert vals.shape==(n,4);day,hour,T,H=vals.T;slot=np.arange(n)%96;assert np.array_equal(day,np.arange(n)//96+1);assert np.allclose(hour,slot//4+slot%4*.15,atol=1e-10);assert np.isfinite(vals).all() and ((H>=0)&(H<=100)).all(); dates=[dt.datetime(y,1,1)+dt.timedelta(minutes=15*i) for i in range(n)];month=np.array([d.month for d in dates]); out=np.empty(n); flag=np.zeros(n,dtype=bool); flagT=flag.copy();flagH=flag.copy(); base=out.copy(); sensT=out.copy();sensH=out.copy()
  for m in range(1,13):
   q=month==m;lo,hi=bounds[m];flagT[q]=(T[q]<lo[0])|(T[q]>hi[0]);flagH[q]=(H[q]<lo[1])|(H[q]>hi[1]);flag[q]=flagT[q]|flagH[q];out[q]=net(m,day[q],slot[q],T[q],H[q]);p=models[m]['scaler'];base[q]=net(m,day[q],slot[q],np.full(q.sum(),p[0]),np.full(q.sum(),p[2]));sensT[q]=net(m,day[q],slot[q],T[q]+1,H[q]);sensH[q]=net(m,day[q],slot[q],T[q],np.minimum(H[q]+5,100));q19=h19[:,1]==m; v=out[q];p19=pred19[q19];o19=obs[q19];
   monthly.append(dict(anio=y,mes=m,n=int(q.sum()),suma=v.sum(),media=v.mean(),sd=v.std(),p05=np.quantile(v,.05),p50=np.quantile(v,.5),p95=np.quantile(v,.95),min=v.min(),max=v.max(),Tmedia=T[q].mean(),HRmedia=H[q].mean(),Tmin=T[q].min(),Tmax=T[q].max(),HRmin=H[q].min(),HRmax=H[q].max(),fuera=int(flag[q].sum()),fuera_T=int(flagT[q].sum()),fuera_H=int(flagH[q].sum()),media_ref2019_pred=p19.mean(),media_ref2019_respuesta=o19.mean(),dif_pred2019_pct=100*(v.mean()/p19.mean()-1),dif_resp2019_pct=100*(v.mean()/o19.mean()-1),media_clima_constante=base[q].mean(),delta_T1=(sensT[q]-v).mean(),delta_H5=(sensH[q]-v).mean(),negativos=int((v<0).sum())))
  for i,d in enumerate(dates):rows.append(dict(fecha_hora=d.isoformat(sep=' ',timespec='minutes'),anio=y,mes=int(month[i]),dia_juliano=int(day[i]),hora_HH_MM=round(hour[i],2),temperatura_C=T[i],humedad_pct=H[i],RNA=out[i],fuera_rango=int(flag[i])))
  annual.append(dict(anio=y,n=n,suma=out.sum(),media=out.mean(),fuera=int(flag.sum()),negativos=int((out<0).sum()),min=out.min(),max=out.max(),delta_T1=(sensT-out).mean(),delta_H5=(sensH-out).mean()));series[y]=(vals,out,month)
  print(y,n,out.sum(),out.mean(),flag.sum(),flush=True)
for m in range(1,13):
 q=h19[:,1]==m;p=pred19[q];o=obs[q];validation.append(dict(mes=m,n=int(q.sum()),suma_respuesta=o.sum(),suma_pred=p.sum(),media_respuesta=o.mean(),media_pred=p.mean(),rmse=np.sqrt(np.mean((p-o)**2)),mae=np.mean(abs(p-o)),sesgo_pct=100*(p.sum()/o.sum()-1),Tmin_ajuste=bounds[m][0][0],Tmax_ajuste=bounds[m][1][0],HRmin_ajuste=bounds[m][0][1],HRmax_ajuste=bounds[m][1][1]))
for name,data in [('predicciones_2020_2025.csv',rows),('comparaciones_mensuales.csv',monthly),('resumen_anual.csv',annual),('referencia_2019.csv',validation)]:save(name,data)
