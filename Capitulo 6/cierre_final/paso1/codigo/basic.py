from math import fsum, isclose
 
MONTHS = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
HOURS = [744,672,744,720,744,720,744,744,720,744,720,744]
DEMAND = [427895.12,376799.31,402933.91,395685.42,380023.27,415673.26,428953.12,416349.63,397651.54,406573.29,384619.28,410002.56]
POWER = [11,15,20,22.5,49.5,100,6.96,35,20.04,1,300,80,100,100,6,294.75,1,19]
COST = [62.55,62.25,50.67,60.75,50.58,50.82,50.52,65.25,50.58,49.26,188.82,65.10,49.62,67.80,66.09,180.06,154.68,115.55,164.80]
TECH = ['solar']*15 + ['wind','biomass','biomass','conventional']
GROUPS = ['solar','wind','biomass','conventional']
 
def solve(multiplier=1, price_group=None, price_multiplier=1, factors=(.25,.25,.25)):
    costs = [c*(price_multiplier if t==price_group else 1) for c,t in zip(COST,TECH)]
    order = sorted(range(19),key=lambda i:(costs[i], i!=18, i))
    monthly = []
    for demand,hours in zip(DEMAND,HOURS):
        demand *= multiplier
        caps = [p*hours*factors[GROUPS.index(t)] for p,t in zip(POWER,TECH)]
        allocation = [0.0]*19
        remaining = demand
        for i in order:
            allocation[i] = remaining if i==18 else min(remaining,caps[i])
            remaining -= allocation[i]
        renewable = fsum(allocation[:18])
        total = fsum(x*c for x,c in zip(allocation,costs))
        assert abs(fsum(allocation)-demand)<1e-7
        assert all(0<=x<=u+1e-7 for x,u in zip(allocation,caps))
        assert 0<=renewable/demand<=1+1e-10
        assert abs(total-(costs[18]*demand+fsum((costs[i]-costs[18])*allocation[i] for i in range(18))))<1e-6
        monthly.append(dict(demand=demand,renewable=renewable,conventional=allocation[18],available=fsum(caps),cost=total,saving=costs[18]*demand-total,allocation=allocation))
    annual = {k:fsum(m[k] for m in monthly) for k in ['demand','renewable','conventional','available','cost','saving']}
    for row in monthly+[annual]:
        row['share']=100*row['renewable']/row['demand']; row['average']=row['cost']/row['demand']
    annual['order']='-'.join('F'+str(i+1) for i in order[:order.index(18)])
    return monthly,annual
 
if __name__=='__main__':
    monthly,annual=solve()
    print(monthly); print(annual)
 
def demand_cases():
    return [(m,solve(multiplier=m)[1]) for m in (.8,.85,.9,.95,1,1.05,1.1,1.15,1.2)]
 
if __name__=='__main__':
    for case in demand_cases(): print(case)
 
def price_cases():
    return [(g,m,solve(price_group=g,price_multiplier=m)[1])
            for g in GROUPS for m in (.8,.9,1,1.1,1.2)]
 
def thresholds():
    return [(i+1,c,COST[-1]/c,100*(COST[-1]/c-1))
            for i,c in enumerate(COST[:-1])]
 
if __name__=='__main__':
    for case in price_cases(): print(case)
    for case in thresholds(): print(case)
 
AVAILABILITY_CASES = [('Uniforme',(.25,.25,.25)),('Diferenciado',(.20,.25,.15)),('Solar favorable',(.30,.20,.10)),('Eólica favorable',(.20,.35,.10)),('Sin biomasa',(.25,.25,0)),('Biomasa potencial',(.25,.20,.40))]
 
def availability_cases():
    return [(label,factors,solve(factors=factors)[1]) for label,factors in AVAILABILITY_CASES]
 
if __name__=='__main__':
    for case in availability_cases(): print(case)
 
THERMAL_CASES = [('natural gas',48,56.1,(.35,.45,.55)),
                 ('diesel',43,74.1,(.30,.40,.45))]
 
def fuel_equivalent(renewable):
    results = []
    for fuel,pci,emission,efficiencies in THERMAL_CASES:
        for efficiency in efficiencies:
            thermal = 3.6*renewable/efficiency
            mass = thermal/pci
            co2 = thermal*emission/1000
            assert isclose(mass*pci*efficiency/3.6,renewable)
            results.append((fuel,efficiency,mass,co2))
    return results
 
def fuel_cases():
    scenarios = [('Base',solve()[1])]
    scenarios += [(f'Demand {m:.2f}',r) for m,r in demand_cases() if m!=1]
    scenarios += [(f'{g} cost {m:.2f}',r) for g,m,r in price_cases() if m!=1]
    scenarios += [(label,r) for label,_,r in availability_cases() if label!='Uniforme']
    return [(label,r['renewable'],r['share'],fuel_equivalent(r['renewable']))
            for label,r in scenarios]
 
if __name__=='__main__':
    for case in fuel_cases(): print(case)
