from pathlib import Path
import pandas as pd
P=Path(__file__).resolve().parent
p=pd.read_csv(P.parent/'Capitulo 5/5.3_evaluacion/final53/predicciones_2020_2025.csv')
p=p.loc[p.anio==2025].copy()
t=pd.to_datetime(p.fecha_hora)
p['slot']=t.dt.hour*4+t.dt.minute//15
q=p.rename(columns={'mes':'month','RNA':'predicted'})[['month','slot','predicted']]
m=q.groupby('month').predicted.agg(n='size',sum_raw='sum').reset_index()
for d in [P/'actualizacion_cap6_2025',P/'cierre_final/paso1']:
    q.to_csv(d/'escenario_cuartohorario_2025.csv',index=False)
    m.to_csv(d/'escenario_mensual.csv',index=False)
