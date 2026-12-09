"""Plot saved, independently checked temporal outputs."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
 
ROOT=Path(__file__).resolve().parent/'hourly_results'
MONTHS=['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
 
def daily_plot(label='day'):
    with (ROOT/f'{label}_hourly.csv').open() as f:
        rows=list(csv.DictReader(f))[:24]
    hours=np.arange(24)
    demand=np.array([float(r['demand_mwh']) for r in rows])
    solar=np.array([sum(float(r[f'x_F{i}']) for i in range(1,16)) for r in rows])
    wind=np.array([float(r['x_F16']) for r in rows])
    biomass=np.array([float(r['x_F17'])+float(r['x_F18']) for r in rows])
    conventional=np.array([float(r['x_F19']) for r in rows])
    available=np.array([sum(float(r[f'U_F{i}']) for i in range(1,19)) for r in rows])
    fig,ax=plt.subplots(figsize=(7.2,3.8))
    ax.stackplot(hours,solar,wind,biomass,conventional,labels=['Solar asignada','Eólica asignada','Biomasa asignada','F19'],colors=['#D9A441','#4F91A7','#79A26B','#B5BAC1'],alpha=.85)
    ax.plot(hours,demand,color='#203B4E',label='Demanda',lw=1.8)
    ax.plot(hours,available,color='#855C8E',label='Renovable disponible',ls='--')
    ax.set(xlabel='Hora civil (inicio del intervalo)',ylabel='MWh por hora',xticks=range(0,24,3),xlim=(0,23),ylim=(0,None))
    ax.legend(ncol=2,fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.18),frameon=False)
    fig.tight_layout();fig.savefig(ROOT/f'{label}_plot.png',dpi=180,bbox_inches='tight');plt.close(fig)
 
def annual_plot():
    result=json.loads((ROOT/'base.json').read_text())
    months=result['monthly']; x=np.arange(12)
    hourly=[m['hourly']['renewable']/1000 for m in months]
    monthly=[m['monthly']['renewable']/1000 for m in months]
    fig,ax=plt.subplots(figsize=(7.2,3.6));ax.bar(x-.18,monthly,.36,label='Mensual',color='#8DA7B8');ax.bar(x+.18,hourly,.36,label='Horaria',color='#365A6D')
    ax.set(xticks=x,xticklabels=MONTHS,ylabel='Renovable asignada (GWh)',ylim=(0,None));ax.legend(frameon=False);fig.tight_layout();fig.savefig(ROOT/'annual_plot.png',dpi=180);plt.close(fig)
 
def sensitivity_plot():
    labels=['base','flat_demand','evening_peak','solar_low','solar_high',
            'wind_high','seasonal','no_biomass','conv_high',
            'conv_high_wind_shift','conv_low']
    names=['Base','Plana','Pico tarde','Solar 18 %','Solar 35 %',
           'Eólica 40 %','Estacional','Sin biomasa','F19 +20 %',
           'F19 +20 % y fase','F19 −20 %']
    records=[json.loads((ROOT/f'{label}.json').read_text()) for label in labels]
    difference=[(r['monthly_aggregate']['renewable']-r['hourly_aggregate']['renewable'])/1000 for r in records]
    fig,ax=plt.subplots(figsize=(7.2,4.4))
    ax.barh(names,difference,color='#365A6D');ax.invert_yaxis()
    ax.set(xlabel='Renovable asignada adicional en modelo mensual (GWh)')
    ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
    fig.tight_layout();fig.savefig(ROOT/'sensitivity_plot.png',dpi=180);plt.close(fig)
 
if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='annual':annual_plot()
    elif len(sys.argv)>1 and sys.argv[1]=='sensitivity':sensitivity_plot()
    else:daily_plot(sys.argv[1] if len(sys.argv)>1 else 'day')
