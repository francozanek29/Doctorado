from scipy.optimize import linprog
import numpy as np
# Inputs from tables 38 and A2.3; regional graph transcription supplied by author.
power=np.array([11,15,20,22.5,49.5,100,6.96,35,20.04,1,300,80,100,100,6,294.75,1,19])
cost=np.array([62.55,62.25,50.67,60.75,50.58,50.82,50.52,65.25,50.58,49.26,188.82,65.10,49.62,67.80,66.09,180.06,154.68,115.55,164.80])
demand=np.array([427895.12,376799.31,402933.91,395685.42,380023.27,415673.26,428953.12,416349.63,397651.54,406573.29,384619.28,410002.56])
hours=np.array([744,672,744,720,744,720,744,744,720,744,720,744])
solar=np.array([.30,.34,.33,.30,.25,.22,.22,.30,.35,.40,.40,.37])
# July 2023 individual component data, solar only (source, MW, factor).
july=[(1,11,.2094),(2,15,.1912),(4,22.5,.20),(7,7,.1916),(8,35,.1842),(11,100,.2407),(11,100,.2427),(11,100,.2441),(12,80,.188),(13,100,.2169),(14,100,.2344)]
# Pampa reports 284 GWh annual historical mean for 100 MW Arauco II.
# Use only identified 99.75 MW component, proportionally scaled.
# No monthly chronology is asserted; flat monthly factor is a planning allocation.
wind_mean=284000/(100*8760)
# The two observed July wind factors are used as a cross-sectional comparison, not annual bounds.
# Other wind capacity and biomass are excluded from the conservative scenario.
eligible=np.zeros(18)
for i,p,f in july: eligible[i-1]+=p
eligible[15]=99.75
base=hours[:,None]*power[None,:]*.25
season=np.zeros((12,18));season[:,:15]=hours[:,None]*solar[:,None]*eligible[None,:15];season[:,15]=hours*eligible[15]*wind_mean
potential=hours[:,None]*power[None,:]*.25;potential[:,:15]=hours[:,None]*solar[:,None]*power[None,:15]
# Historic award prices before transport; F16 uses only the verified component's
# price (mapping to the 99.8 MW award is approximate, not verified contract identity).
awards=np.array([53.73,53.43,41.85,51.93,41.76,42,41.70,56.43,40.44,41.76,60,56.28,40.80,58.98,52.27,67.19,145.86,106.73,156-0.02])
# F19 is a parameter, not a historical price. 155.98 = 164.80 - 8.82
# is an illustrative common-charge removal only, not documented F19.
awards[-1]=164.80-8.82

def solve(availability,prices):
    allocation=[]
    for m,u in enumerate(availability):
        x=np.zeros(19); residual=demand[m]
        for i in np.argsort(prices[:18],kind='stable'):
            if prices[i]>=prices[-1]:break
            x[i]=min(u[i],residual);residual-=x[i]
        x[-1]=residual
        lp=linprog(prices,A_eq=np.ones((1,19)),b_eq=[demand[m]],bounds=[(0,v) for v in u]+[(0,demand[m])],method='highs')
        assert lp.success and abs(lp.fun-x@prices)<1e-5
        assert abs(x.sum()-demand[m])<1e-7 and min(x)>=-1e-9 and np.all(x[:18]<=u+1e-8)
        allocation.append(x)
    a=np.array(allocation);r=a[:,:18].sum();z=(a@prices).sum();D=demand.sum()
    return dict(available=float(availability.sum()),renewable=float(r),conventional=float(a[:,-1].sum()),share=float(100*r/D),cost=float(z),mean=float(z/D),saving=float(prices[-1]*D-z),unused=float(availability.sum()-r),gas=float(r*3.6/(.45*48)),diesel=float(r*3.6/(.4*43)),co2gas=float(r*.4488),co2diesel=float(r*.6669),monthly=a.tolist())

if __name__=='__main__':
    scenarios={'A':solve(base,cost),'B':solve(season,cost),'C':solve(base,np.r_[awards[:15],(99.8*67.19+95*56.67+100*46.67)/294.8,awards[16:]]),'D':solve(season,awards)}
    # Sensitivity points are analytical test prices, not observed conventional costs.
    for p in [40,50,60,70,100,155.98]:
        c=awards.copy();c[-1]=p;scenarios[f'F19={p}']=solve(season,c)
    for delta in [-.01,.01]:
        u=season.copy();u[:,:15]=hours[:,None]*(solar[:,None]+delta)*eligible[None,:15];scenarios[f'PV{delta:+.2f}']=solve(u,awards)
    for f in [.174,.2506,.39]:
        u=season.copy();u[:,15]=hours*eligible[15]*f;scenarios[f'Wind{f}']=solve(u,awards)
    import json
    print(json.dumps(scenarios,indent=2))
