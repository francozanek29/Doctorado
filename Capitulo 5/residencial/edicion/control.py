"""Controles de la edición. Solo se lee el documento y se recalculan indicadores de series suministradas."""
from pathlib import Path
import numpy as np,pandas as pd,docx,re,json,hashlib
root=Path(__file__).resolve().parent
base=root.parent
model=base/'residencial_2016'
D=docx.Document(base/'Tesis_Zanek_Revisada.docx')
P=D.paragraphs
T=D.tables
s='\n'.join(p.text for p in P)
assert all(x not in s for x in ['31 de diciembre de 2016','hasta 2016','2016-12-31','31/12/2016','horizonte histórico limitado','concluye en 2016','terminan en 2016'])
assert not re.search(r'\b\d{1,2} de (enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b',s.lower())
z=s.split('Simulación del consumo eléctrico residencial de Salta Capital\n')[1].split('Estimación de la demanda eléctrica agregada mediante redes neuronales\n')[0]
for key in ['456,14 GWh','437,62 GWh','41,69 GWh','2,8399 GWh','27,150 s','42,594 s','36,26 %','76 bis','77 bis','77 ter','77 quater']:assert key in z,key
assert len([p for p in P if p.style.name=='Heading 3' and p.text in z and p.text])>=8
print('Redacción. Ocho apartados y comprobación de menciones temporales por año superada.')
X=pd.read_csv(root/'balances_GWh.csv')
V=pd.read_csv(root/'comparacion.csv')
S=pd.read_csv(model/'resultados/generacion_meses_1951.csv')
Z=pd.read_csv(root/'confirmacion/serie_reproducida.csv')
assert len(S)==len(X)==len(Z)==12
np.testing.assert_allclose(S,Z,rtol=1e-12,atol=1e-12)
np.testing.assert_allclose(S.prov_referencia_GWh,X.A3_GWh)
np.testing.assert_allclose(S.Capital_ponderado_GWh,X.Capital_A3_GWh)
np.testing.assert_allclose(X.A3_GWh*146268/300000,X.Capital_A3_GWh)
g=pd.read_csv(root/'confirmacion/tiempos_estratos.csv')
assert g.casos.sum()==300000 and g.procesos.eq(4).all()
assert sorted(g.casos)==sorted([160570,116964,13382,7765,1319])
print('Reejecución A3 con 4 procesos y semilla 1951. Casos',g.casos.sum(),'y máxima diferencia mensual en GWh',abs(S.prov_referencia_GWh-Z.prov_referencia_GWh).max())
def calc(x,y):
 dif=x-y;rmse=np.sqrt((dif**2).mean())
 return np.array([x.sum(),rmse,100*(x.sum()/y.sum()-1),1-(dif**2).sum()/((y-y.mean())**2).sum()])
for j,yr in enumerate(['2014','2015','2016'],1):
 y=X[yr];x=X.publicado
 E,rm,bias,r2=calc(x,y)
 ref=[rm,100*rm/y.mean(),abs(x-y).mean(),(100*abs(x-y)/y).mean(),-bias,r2,x.corr(y)]
 actual=[float(T[76].cell(i,j).text.replace('−','-'))for i in range(1,8)]
 np.testing.assert_allclose(ref,actual,rtol=0,atol=.000051)
 np.testing.assert_allclose([y.sum(),E,E-y.sum(),-bias],[float(c.text.replace('−','-')) for c in T[75].rows[j].cells[1:]],atol=.00051,rtol=0)
for i,x in enumerate([V.publicado,V.equipos,V.hibrido,V.tendencia,V.H2,X.A3_GWh],1):
 obs=[float(c.text.replace(',','.').replace('−','-'))for c in T[77].rows[i].cells[1:]]
 values=calc(x,X['2016'])
 assert all(abs(u-v)<.501*10**(-k) for u,v,k in zip(values,obs,[2,4,3,3])),(i,values,obs)
 print(T[77].cell(i,0).text,'GWh, RMSE, sesgo %, R²',values.round(6))
h=pd.read_csv(root/'H2_semillas.csv').query('rho==0.35').sim_gwh
assert len(h)==8 and round(100*h.std()/h.mean(),3)==.021
a=pd.read_csv(root/'pilotos_A3.csv')
v=a[(~a.high)&(a.heat==.6)&(a.gradient==.012)&(a.blend==0)].set_index('e')
assert list(v.loc[[0,6]].sim_gwh.round(2))==[654.10,934.63]
e=X.A3_GWh-X['2016']
assert [round(u,2) for u in [e.sum(),abs(e).sum(),e.max(),e.min(),e.iloc[5]]]==[10.35,28.23,5.49,-4.07,-2.64]
assert (e.argmax(),e.argmin())==(7,2)
assert X.Capital_A3_GWh.argmax()==5 and X['2016'].argmax()==5 and X.H2.argmax()==11
for k,x in [('H2',X.H2*.48756),('A3',X.Capital_A3_GWh)]:
 print('Capital',k,'GWh, sesgo frente a EDESA (%) y máximo simulado',x.sum(),100*(x.sum()/437.618957-1),x.max())
assert round(X.Capital_A3_GWh.sum(),2)==456.14 and round(X.Capital_A3_GWh.max(),2)==41.69
cl=pd.read_csv(model/'resultados/meteo_2016_reconstruida.csv',index_col=0,parse_dates=True)
assert len(cl)==8784 and cl.index.is_unique and cl.index.year.min()==cl.index.year.max()==2016
assert cl.observada.sum()==8503 and cl.rh.between(0,100).all() and (cl.t.min(),cl.t.max())==(-3,40)
ev=pd.read_csv(model/'resultados/imputacion_validacion_2014_2015.csv')
assert ev.n_ventanas.eq(200).all()
for k,n in [('regresion',16),('lineal',10)]:
 a=ev[ev.metodo==k]
 assert ((a.rmse_t_C<=2)&(a.rmse_hr_pp<=10)).sum()==n and len(a)==16
 print(k,n,'de 16. RMSE promedios',a.rmse_t_C.mean(),a.rmse_hr_pp.mean())
# Contraste de las tablas 107 y 108 con el insumo S1 y la normalización S5.
y=pd.read_csv(base/'Capitulo 6/reconstruccion/demanda.csv').energy.to_numpy()
def col(idx,k):return np.array([float(r.cells[k].text.replace(',','.'))for r in T[idx].rows[1:13]])
np.testing.assert_allclose(y,col(111,1),rtol=0,atol=.0001)
np.testing.assert_allclose(y,col(112,1),rtol=0,atol=.0001)
np.testing.assert_allclose(y*849422.332/y.sum(),col(112,4),rtol=0,atol=.000001)
print('S1 y S5, MWh anuales',y.sum(),col(112,4).sum())
for f in ['monthly','hourly']:
 data=json.loads((base/f'Capitulo 6/s5_results/{f}.json').read_text())
 for case,z in data.items():
  assert abs(z['demand']-849422.332)<1e-5 and abs(z['renewable']+z['conventional']-z['demand'])<1e-4
 print(f,len(data),'escenarios con balance conservado. D (%)',data['D']['share'])
print('Controles de consistencia de la edición superados.')
