"""Produce las tres figuras a partir del contraste mensual y los resultados por artefactos."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
a=pd.read_csv(root/'comparacion.csv')
r=root.parent
m=pd.read_csv(r/'residencial_2016/resultados/generacion_meses_1951.csv')
v=pd.read_csv(r/'Capitulo 5/residencial/data/edesa_tabla_publicada.csv')
for col in ['2014','2015','2016']:np.testing.assert_allclose(a[col],v[col])
np.testing.assert_allclose(a.publicado,v.simulado_publicado_gwh)
x=a.mes
data=a[['mes','2014','2015','2016','publicado','H2']].copy()
data['A3_GWh']=m.prov_referencia_GWh
data['diferencia_A3_GWh']=m.prov_referencia_GWh-a['2016']
data['Capital_A3_GWh']=m.Capital_ponderado_GWh
data.to_csv(root/'balances_GWh.csv',index=False)
blue,orange,teal,gray='#1C4164','#B34414','#006E66','#625681'
def cuadro(nombre,series,lim):
 fig,ax=plt.subplots(figsize=(7.2,3.48))
 ax.set_ylim(*lim);ax.set_xlim(.72,12.28)
 ax.spines[:].set_visible(False)
 ax.grid(axis='y',color='#d6e1e5',linewidth=.65)
 ax.set_axisbelow(True)
 for lab,y,c,mark,ls in series:
  ax.plot(x,y,marker=mark,label=lab,color=c,ms=4,lw=1.65,ls=ls)
 ax.set_xticks(x,'Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic'.split())
 ax.tick_params(length=0,pad=5,colors='#283d50',labelsize=9.6)
 ax.set_ylabel('Energía mensual (GWh)',fontsize=10,color='#223647')
 ax.legend(ncol=len(series),frameon=False,loc='lower center',bbox_to_anchor=(.5,1.015),fontsize=9.45,handlelength=2.1,columnspacing=1.35)
 fig.subplots_adjust(top=.85,left=.092,right=.975,bottom=.12)
 fig.savefig(root/(nombre+'.png'),dpi=265)
 plt.close(fig)
ref=('EDESA 2016',a['2016'],blue,'o','-')
cuadro('figura_26',[('EDESA 2014',a['2014'],gray,'x',':'),('EDESA 2015',a['2015'],teal,'^','-.'),ref,('Simulación inicial',a.publicado,orange,'s','--')],(54,91))
cuadro('figura_26_bis',[ref,('Simulación inicial',a.publicado,gray,'^',':'),('Híbrido H2',a.H2,orange,'s','--')],(64,91))
cuadro('figura_26_ter',[('EDESA provincial',a['2016'],blue,'o','-'),('A3 sin ponderar',m.prov_referencia_GWh,orange,'s','--'),('A3 Capital',m.Capital_ponderado_GWh,teal,'^','-.')],(28,93))
