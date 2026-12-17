"""Export the numerical contents of the temporal chapter tables."""
import csv
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'hourly_results'
LABELS=['base','flat_demand','evening_peak','solar_low','solar_high',
        'wind_high','seasonal','no_biomass','conv_high',
        'conv_high_wind_shift','conv_low']
 
def read(label):
    return json.loads((ROOT/f'{label}.json').read_text())
 
def write(name,rows):
    with (ROOT/f'{name}.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
 
def main():
    base=read('base')
    with (ROOT/'day_hourly.csv').open() as stream:
        rows=[]
        for r in csv.DictReader(stream):
            d=float(r['demand_mwh'])
            u=sum(float(r[f'U_F{i}']) for i in range(1,19))
            x=sum(float(r[f'x_F{i}']) for i in range(1,19))
            rows.append(dict(hour=int(r['hour']),demand=d,available=u,
                             renewable=x,conventional=float(r['x_F19']),
                             surplus=max(u-d,0),cost=float(r['cost_usd'])))
    write('table_43h_1',rows)
    rows=[]
    for month in base['monthly']:
        h,m=month['hourly'],month['monthly']
        rows.append(dict(month=month['month'],demand=h['demand'],
                         available=h['available'],monthly_renewable=m['renewable'],
                         hourly_renewable=h['renewable'],conventional=h['conventional'],
                         cost_difference=h['cost']-m['cost']))
    write('table_43h_2',rows)
    h,m=base['hourly_aggregate'],base['monthly_aggregate']
    write('table_43h_3',[dict(metric=k,monthly=m[k],hourly=h[k],difference=h[k]-m[k])
                         for k in m])
    rows=[];composition=[];fuel=[]
    for label in LABELS:
        r=read(label);h,m=r['hourly_aggregate'],r['monthly_aggregate']
        rows.append(dict(scenario=label,**{k:h[k] for k in
                         ('available','renewable','conventional','unused','surplus','cost','savings')}))
        composition.append(dict(scenario=label,monthly_renewable=m['renewable'],
                            difference_renewable=h['renewable']-m['renewable'],
                            difference_cost=h['cost']-m['cost'],share=h['share'],
                            difference_share=h['share']-m['share'],solar=h['solar'],
                            wind=h['wind'],biomass=h['biomass']))
        row=dict(scenario=label,renewable=h['renewable'],share=h['share'])
        for name,values in r['fuel_hourly'].items():
            for key in ('tonnes','co2_tonnes'):
                row[f'{name}_{key}_min']=min(v[key] for v in values)
                row[f'{name}_{key}_max']=max(v[key] for v in values)
        fuel.append(row)
    write('table_43h_4',rows);write('table_43h_5',composition)
    write('table_44t_2',fuel)
    rows=[]
    for name in ('gas','diesel'):
        for a,b in zip(base['fuel_monthly'][name],base['fuel_hourly'][name]):
            rows.append(dict(fuel=name,efficiency=a['efficiency'],monthly_mass=a['tonnes'],
                             hourly_mass=b['tonnes'],difference_mass=b['tonnes']-a['tonnes'],
                             monthly_co2=a['co2_tonnes'],hourly_co2=b['co2_tonnes']))
    write('table_44t_1',rows)
 
if __name__=='__main__':main()
