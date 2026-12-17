"""Contraste descriptivo ENGHo 2012/13 y frecuencias de entrada locales 2016.
No atribuye al INDEC estimaciones por municipio; no utiliza resultados de A3.
"""
from pathlib import Path
import numpy as np,pandas as pd
import argparse
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'Capitulo 5/residencial/data'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'resultados');out=ap.parse_args().out.resolve();out.mkdir(parents=True,exist_ok=True)
S=pd.read_csv(DATA/'distribuciones_entrada.csv');N=np.array([75491,54990,6291,3651,620]);w=N/N.sum()
REF={'celular':87.7,'heladera con freezer':76.4,'heladera':21.5,'microondas':45.3,'aire acondicionado':36.3,'lavarropas automatico':65.2,'lavarropas semiautomatico':22.7,'reproductor dvd':62.0}
def probs(name,season):
 z=S[(S.equipo==name)&(S.estacion==season)].sort_values('categoria');return np.array([1-next((int(t.split(':')[1]) for t in r.cantidad.split(';') if t.startswith('0:')),0)/r.n for r in z.itertuples()])
rows=[]
for name in S.equipo.unique():
 for season in ['verano','invierno']:
  p=probs(name,season);ref=REF.get(name,np.nan);local=100*np.dot(w,p);rows.append(dict(equipo=name,estacion=season,ENGHo_nacional_pct=ref,Salta_Capital_ponderado_pct=local,diferencia_pp=local-ref,**{f'R{i+1}_pct':100*v for i,v in enumerate(p)},origen='hipótesis de entrada DVD, no encuesta observada' if name=='reproductor dvd' else 'frecuencias de entrada del relevamiento documentado'))
pd.DataFrame(rows).to_csv(out/'contraste_equipamiento.csv',index=False)
rows=[]
for name,group in [('heladera',['heladera','heladera con freezer']),('computadora',['computadora portatil','computadora escritorio']),('televisor',['television tubo','television lcd','television led'])]:
 for season in ['verano','invierno']:
  ps=np.array([probs(x,season) for x in group]);rows.append(dict(familia=name,estacion=season,min_pct=100*np.dot(w,ps.max(0)),max_pct=100*np.dot(w,np.minimum(1,ps.sum(0)))))
pd.DataFrame(rows).to_csv(out/'contraste_familias.csv',index=False)
# Cotas municipales lógicas a partir de los 137000 hogares del departamento y los 3660 de San Lorenzo.
rows=[]
for name,n in [('heladera',124041),('computadora',61186),('celular',115948)]:
 rows.append(dict(equipo=name,departamento_hogares_con_bien=n,Salta_Capital_min_hogares=max(0,n-3660),Salta_Capital_max_hogares=min(n,133340),Salta_Capital_min_pct=max(0,n-3660)/133340*100,Salta_Capital_max_pct=min(n,133340)/133340*100))
pd.DataFrame(rows).to_csv(out/'cotas_censo_2010.csv',index=False)
