# Python 3; standard library only. Inputs from tables 38, A2.3, A2.8.
from math import isclose
power = [11.0, 15.0, 20.0, 22.5, 49.5, 100.0, 6.96, 35.0, 20.04, 1.0, 300.0, 80.0, 100.0, 100.0, 6.0, 294.75, 1.0, 19.0]
cost = [62.55, 62.25, 50.67, 60.75, 50.58, 50.82, 50.52, 65.25, 50.58, 49.26, 188.82, 65.1, 49.62, 67.8, 66.09, 180.06, 154.68, 115.55, 164.8]
demand = [427895.12, 376799.31, 402933.91, 395685.42, 380023.27, 415673.26, 428953.12, 416349.63, 397651.54, 406573.29, 384619.28, 410002.56]
hours = [744, 672, 744, 720, 744, 720, 744, 744, 720, 744, 720, 744]
components = [(0, 11.0, 0.2094), (1, 15.0, 0.1912), (3, 22.5, 0.2), (6, 7.0, 0.1916), (7, 35.0, 0.18420000000000003), (10, 100.0, 0.2407), (10, 100.0, 0.2427), (10, 100.0, 0.2441), (11, 80.0, 0.188), (12, 100.0, 0.2169), (13, 100.0, 0.23440000000000003), (15, 99.75, 0.2506), (15, 50.4, 0.174)]
# Awarded capacities, not observed energy weights.
wind_weights = [99.8, 95.0, 100.0]
wind_awards = [67.19, 56.67, 46.67]
wind_proxy = sum(w*c for w,c in zip(wind_weights,wind_awards))/sum(wind_weights)
transport = 8.82  # inherited experimental charge, not independently verified
base = [[p*h*0.25 for p in power] for h in hours]
observed_july = [0.0]*18
for i,p,f in components:
    assert 0 <= f <= 1
    observed_july[i] += p*744*f

def merit(demand, availability, cost):
    residual = demand
    allocation = [0.0]*19
    for i in sorted(range(18), key=lambda i:cost[i]):
        if cost[i] < cost[18]:
            allocation[i] = min(residual, availability[i])
            residual -= allocation[i]
    allocation[18] = residual
    assert isclose(sum(allocation), demand, abs_tol=1e-6)
    assert all(0 <= allocation[i] <= availability[i]+1e-7 for i in range(18))
    renewable = sum(allocation[:18])
    total = sum(x*c for x,c in zip(allocation,cost))
    return [demand, sum(availability), renewable, residual, total,
            demand*cost[18]-total, allocation[10], allocation[15]]

def aggregate(availability, cost, months):
    rows = [merit(demand[m],availability[m],cost) for m in months]
    return [sum(col) for col in zip(*rows)]

solar_cost = cost.copy(); solar_cost[10] = 60+transport
wind_cost = cost.copy(); wind_cost[15] = wind_proxy+transport
both_cost = solar_cost.copy(); both_cost[15] = wind_cost[15]
partial = [row.copy() for row in base]; partial[6] = observed_july
# July-only documentary resource comparison; unmatched sources excluded.
results = {}
for label, availability, coefficients, months in [
    ('A',base,cost,range(12)),
    ('B11',base,solar_cost,range(12)),
    ('B16',base,wind_cost,range(12)),
    ('B11+16',base,both_cost,range(12)),
    ('A-jul',base,cost,[6]),
    ('B-jul',base,both_cost,[6]),
    ('C-jul',partial,cost,[6]),
    ('D-jul',partial,both_cost,[6])]:
    results[label] = aggregate(availability, coefficients, months)
assert isclose(sum(demand),4843159.71,abs_tol=0.01)
for label,row in results.items():
    print(label, [round(x,4) for x in row])
print('Wind proxy',wind_proxy)
