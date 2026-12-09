"""Independent checks on persisted hourly results and CSV table exports."""
import csv
import json
import math
from pathlib import Path
import numpy as np
from temporal_inputs import HOURS, DEMAND, POWER, COST, PROFILES
 
ROOT = Path(__file__).resolve().parent / 'hourly_results'
POWER = np.asarray(POWER)
COST = np.asarray(COST)
 
 
def equal(actual, expected, atol=1e-6):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=atol)
 
 
def verify(label):
    report = json.loads((ROOT/f'{label}.json').read_text())
    config = report['config']
    prices = COST.copy()
    prices[18] *= config.get('conventional', 1)
    with (ROOT/f'{label}_hourly.csv').open() as stream:
        data = list(csv.DictReader(stream))
    assert len(data) == report['hours']
    months = np.array([int(r['month']) for r in data])
    demand = np.array([float(r['demand_mwh']) for r in data])
    capacity = np.array([[float(r[f'U_F{i}']) for i in range(1,19)] for r in data])
    x = np.array([[float(r[f'x_F{i}']) for i in range(1,20)] for r in data])
    costs = np.array([float(r['cost_usd']) for r in data])
    night = np.array([int(r['daylight']) == 0 for r in data])
    assert np.isfinite(x).all() and np.isfinite(capacity).all()
    assert (x >= -1e-8).all() and (capacity >= 0).all()
    assert (capacity <= POWER + 1e-8).all()
    assert (x[:, :18] <= capacity + 1e-8).all()
    assert (capacity[night, :15] == 0).all()
    equal(x.sum(axis=1), demand)
    equal(x@prices, costs)
    # Optimality certificate: no used dearer source can be exchanged for
    # any cheaper source with unused capacity. F19 has capacity D.
    upper = np.column_stack([capacity, demand])
    for i in range(19):
        for j in range(19):
            if prices[i] < prices[j]:
                assert not np.any((upper[:,i]-x[:,i]>1e-7) & (x[:,j]>1e-7))
    total = dict(demand=demand.sum(), available=capacity.sum(),
                 renewable=x[:,:18].sum(),conventional=x[:,18].sum(),
                 surplus=np.maximum(capacity.sum(axis=1)-demand,0).sum(),
                 unused=capacity.sum()-x[:,:18].sum(),cost=costs.sum())
    total['economic_unused']=total['unused']-total['surplus']
    total['share']=100*total['renewable']/total['demand']
    total['average_cost']=total['cost']/total['demand']
    total['savings']=total['demand']*prices[18]-total['cost']
    total.update(solar=x[:,:15].sum(),wind=x[:,15].sum(),biomass=x[:,16:18].sum(),
                 night_demand=demand[night].sum(),night_conventional=x[night,18].sum(),
                 solar_surplus=np.maximum(capacity[:,:15].sum(axis=1)-demand,0).sum(),
                 eligible_solar_surplus=np.maximum(capacity[:,:15][:,prices[:15]<prices[18]].sum(axis=1)-demand,0).sum())
    for key,value in total.items():
        equal(value,report['hourly_aggregate'][key],2e-5)
    for entry in report['monthly']:
        month=entry['month']-1
        mask=months==month+1
        dd=demand[mask]; uu=capacity[mask]; xx=x[mask]; zz=costs[mask]
        rows=[r for r in data if int(r['month'])==month+1]
        count=len(rows)
        assert count in (24,HOURS[month])
        assert [(int(r['day']),int(r['hour'])) for r in rows]==[(t//24+1,t%24) for t in range(count)]
        equal(dd.sum(),DEMAND[month]*count/HOURS[month])
        if count==HOURS[month]:
            season=math.cos(2*math.pi*month/12)
            factors=[config.get('solar',.25),config.get('wind',.25),config.get('biomass',.25)]
            if config.get('seasonal'):
                factors=[.25+.05*season,.25-.05*season,.40 if 4<=month<=9 else .10]
            equal(uu.sum(axis=0),POWER*count*np.repeat(factors,[15,1,2]))
        equal(xx[:,:18].sum(),entry['hourly']['renewable'])
        equal(zz.sum(),entry['hourly']['cost'])
        # Independent monthly optimum via cumulative cheaper supplies.
        caps=uu.sum(axis=0); d=dd.sum(); order=np.argsort(prices[:18],kind='stable')
        eligible=order[prices[order]<prices[18]]
        cumulative=np.r_[0,np.cumsum(caps[eligible])]
        quantities=np.diff(np.minimum(cumulative,d))
        z=(quantities@prices[eligible])+(d-quantities.sum())*prices[18]
        equal(z,entry['monthly']['cost'],2e-5)
        equal(quantities.sum(),entry['monthly']['renewable'])
        assert zz.sum()>=z-2e-5
    for resolution in ('hourly','monthly'):
        e=report[f'{resolution}_aggregate']['renewable']
        for fuel,pci,ef in [('gas',48,56.1),('diesel',43,74.1)]:
            for row in report[f'fuel_{resolution}'][fuel]:
                equal(row['tonnes']*pci*row['efficiency'],3.6*e,2e-5)
                equal(row['co2_tonnes'],row['tonnes']*pci*ef/1000,2e-5)
    return dict(label=label,hours=len(data),max_balance=float(abs(x.sum(axis=1)-demand).max()),max_cost_error=float(abs(x@prices-costs).max()),**{k:float(v) for k,v in total.items()})
 
 
if __name__=='__main__':
    reports=[]
    for path in sorted(ROOT.glob('*.json')):
        if not (ROOT/f'{path.stem}_hourly.csv').exists():continue
        reports.append(verify(path.stem))
    with (ROOT/'audit_summary.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(reports[0]))
        writer.writeheader();writer.writerows(reports)
    print('Verified',len(reports),'datasets;',sum(r['hours'] for r in reports),'hour records')
    print('Maximum balance residual:',max(r['max_balance'] for r in reports))
    print('Maximum hourly cost residual:',max(r['max_cost_error'] for r in reports))
