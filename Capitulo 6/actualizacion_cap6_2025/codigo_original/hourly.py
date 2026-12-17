"""Representative hourly dispatch; no historical chronology or external inputs."""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
from temporal_inputs import HOURS, DEMAND, POWER, COST, PROFILES
 
OUTPUT = Path(__file__).resolve().parent / 'hourly_results'
POWER = np.array(POWER)
COST = np.array(COST)
SCENARIOS = {
    'base': {},
    'flat_demand': {'shape': 'flat'},
    'evening_peak': {'shape': 'evening'},
    'solar_low': {'solar': .18},
    'solar_high': {'solar': .35},
    'wind_high': {'wind': .40},
    'seasonal': {'seasonal': True},
    'no_biomass': {'biomass': 0},
    'conv_high': {'conventional': 1.20},
    'conv_high_wind_shift': {'conventional': 1.20, 'wind_shift': 12},
    'conv_low': {'conventional': .80},
}
 
 
def bounded_shape(raw, target):
    """Find a multiplier with clipping at nameplate; preserve total energy."""
    raw = np.asarray(raw, dtype=float)
    assert 0 <= target <= np.count_nonzero(raw) + 1e-9
    if target == 0:
        return np.zeros_like(raw)
    lo, hi = 0., 1.
    while np.minimum(1, hi * raw).sum() < target - 1e-10:
        hi *= 2
    for _ in range(65):
        mid = (lo + hi) / 2
        if np.minimum(1, mid * raw).sum() < target:
            lo = mid
        else:
            hi = mid
    result = np.minimum(1, hi * raw)
    assert abs(result.sum() - target) < 1e-7
    return result
 
 
def profiles(month, config):
    hours = HOURS[month]
    days = hours // 24
    time = np.arange(hours)
    hour = time % 24 + .5
    day = time // 24
    raw = np.tile(PROFILES[month], days)
    if config.get('shape') == 'flat':
        raw = np.ones(hours)
    if config.get('shape') == 'evening':
        raw = raw * (1 + .25 * np.exp(-((hour - 21) / 2)**2))
    demand = raw * DEMAND[month] / raw.sum()
    season = math.cos(2 * math.pi * month / 12)
    daylight = 12 + 1.4 * season
    sunrise, sunset = 13.2 - daylight / 2, 13.2 + daylight / 2
    day_mask = (hour > sunrise) & (hour < sunset)
    solar_raw = np.where(day_mask, np.sin(np.pi * (hour - sunrise) / daylight), 0)
    # Deterministic synthetic cloud and wind modulation; not measured weather.
    solar_raw *= .85 + .15 * np.sin(2 * np.pi * day / 7 + month)
    phase = config.get('wind_shift', 0)
    wind_raw = (1 + .28 * np.sin(2 * np.pi * (hour + phase) / 24)
                + .35 * np.sin(2 * np.pi * time / 120 + month))
    solar_fc = config.get('solar', .25)
    wind_fc = config.get('wind', .25)
    biomass_fc = config.get('biomass', .25)
    if config.get('seasonal'):
        solar_fc = .25 + .05 * season
        wind_fc = .25 - .05 * season
        biomass_fc = .40 if 4 <= month <= 9 else .10
    solar = bounded_shape(solar_raw, hours * solar_fc)
    wind = bounded_shape(wind_raw, hours * wind_fc)
    fractions = np.column_stack([solar] * 15 + [wind] +
                                [np.full(hours, biomass_fc)] * 2)
    availability = fractions * POWER
    assert np.all(availability[~day_mask, :15] == 0)
    assert np.all(availability >= 0) and np.all(availability <= POWER + 1e-9)
    expected = POWER * hours * np.array([solar_fc]*15+[wind_fc]+[biomass_fc]*2)
    assert np.allclose(availability.sum(axis=0), expected, rtol=0, atol=1e-6)
    assert abs(demand.sum() - DEMAND[month]) < 1e-7
    costs = COST.copy()
    costs[18] *= config.get('conventional', 1)
    return demand, availability, costs, day_mask
 
 
def dispatch(demand, availability, costs):
    """Exact merit order for independent continuous intervals, q=0."""
    demand = np.atleast_1d(demand)
    availability = np.atleast_2d(availability)
    allocation = np.zeros((len(demand), 19))
    remaining = demand.copy()
    for i in sorted(range(18), key=lambda i: (costs[i], i)):
        if costs[i] < costs[18]:
            allocation[:, i] = np.minimum(remaining, availability[:, i])
            remaining -= allocation[:, i]
    allocation[:, 18] = remaining
    assert np.max(abs(allocation.sum(axis=1) - demand)) < 1e-7
    assert np.min(allocation) >= -1e-8
    assert np.all(allocation[:, :18] <= availability + 1e-8)
    return allocation
 
 
def metrics(demand, availability, allocation, costs):
    renewable = allocation[:, :18].sum(axis=1)
    conventional = allocation[:, 18]
    available = availability.sum(axis=1)
    surplus = np.maximum(available - demand, 0)
    unused = available - renewable
    economic_unused = unused - surplus
    assert np.min(economic_unused) >= -1e-7
    total_cost = float(np.sum(allocation * costs))
    return dict(demand=float(demand.sum()), available=float(available.sum()),
                renewable=float(renewable.sum()), conventional=float(conventional.sum()),
                surplus=float(surplus.sum()), unused=float(unused.sum()),
                economic_unused=float(economic_unused.sum()), cost=total_cost,
                solar=float(allocation[:, :15].sum()), wind=float(allocation[:, 15].sum()),
                biomass=float(allocation[:, 16:18].sum()),
                savings=float(demand.sum()*costs[18] - total_cost),
                share=float(100*renewable.sum()/demand.sum()),
                average_cost=float(total_cost/demand.sum()))
 
 
def evaluate(month, scenario, day_only=False):
    demand, availability, costs, daylight = profiles(month, SCENARIOS[scenario])
    if day_only:
        demand, availability, daylight = demand[:24], availability[:24], daylight[:24]
    allocation = dispatch(demand, availability, costs)
    hourly = metrics(demand, availability, allocation, costs)
    monthly_demand = np.array([demand.sum()])
    monthly_availability = availability.sum(axis=0, keepdims=True)
    monthly_allocation = dispatch(monthly_demand, monthly_availability, costs)
    monthly = metrics(monthly_demand, monthly_availability, monthly_allocation, costs)
    assert hourly['cost'] >= monthly['cost'] - 1e-5
    hourly['night_demand'] = float(demand[~daylight].sum())
    hourly['night_conventional'] = float(allocation[~daylight, 18].sum())
    hourly['solar_surplus'] = float(np.maximum(availability[:, :15].sum(axis=1)-demand, 0).sum())
    eligible = costs[:15] < costs[18]
    hourly['eligible_solar_surplus'] = float(np.maximum(availability[:, :15][:, eligible].sum(axis=1)-demand, 0).sum())
    rows = []
    for t in range(len(demand)):
        rows.append([month+1,t//24+1,t%24,int(daylight[t]),demand[t],
                     *availability[t],*allocation[t],float(allocation[t]@costs)])
    return dict(month=month+1,hourly=hourly,monthly=monthly), rows
 
 
def annual(months, resolution):
    records = [m[resolution] for m in months]
    result = {k:sum(r[k] for r in records) for k in records[0]
              if k not in ('share','average_cost')}
    result['share'] = 100*result['renewable']/result['demand']
    result['average_cost'] = result['cost']/result['demand']
    return result
 
 
def fuel(energy):
    result = {}
    for name, pci, factor, efficiencies in [('gas',48,56.1,[.35,.45,.55]),
                                            ('diesel',43,74.1,[.30,.40,.45])]:
        result[name] = [{'efficiency':eta,'tonnes':3.6*energy/(eta*pci),
                         'co2_tonnes':3.6*energy*factor/(eta*1000)}
                        for eta in efficiencies]
    return result
 
 
def run(scenario, months, day_only=False, label=None):
    OUTPUT.mkdir(exist_ok=True)
    label = label or scenario
    reports = []
    header = ['month','day','hour','daylight','demand_mwh'] + [f'U_F{i}' for i in range(1,19)] + [f'x_F{i}' for i in range(1,20)] + ['cost_usd']
    with (OUTPUT/f'{label}_hourly.csv').open('w',newline='') as file:
        writer = csv.writer(file)
        writer.writerow(header)
        for month in months:
            result, rows = evaluate(month, scenario, day_only)
            reports.append(result)
            writer.writerows(rows)
    h, m = annual(reports,'hourly'),annual(reports,'monthly')
    result = dict(scenario=scenario,config=SCENARIOS[scenario],hours=sum(24 if day_only else HOURS[i] for i in months),monthly=reports,hourly_aggregate=h,monthly_aggregate=m,fuel_hourly=fuel(h['renewable']),fuel_monthly=fuel(m['renewable']))
    (OUTPUT/f'{label}.json').write_text(json.dumps(result,indent=2))
    print(label, result['hours'], h['renewable'],m['renewable'],h['cost']-m['cost'])
    return result
 
 
if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('scenario',choices=SCENARIOS)
    parser.add_argument('--month',type=int,choices=range(1,13))
    parser.add_argument('--day',action='store_true')
    parser.add_argument('--label')
    args=parser.parse_args()
    run(args.scenario,[args.month-1] if args.month else range(12),args.day,args.label)
