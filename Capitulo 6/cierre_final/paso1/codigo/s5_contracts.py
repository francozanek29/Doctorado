"""Reevaluate existing contract models on S5-A, without stochastic recalibration.
Requires s5_capital, close_calc, hourly, contract_hourly, risk_contract,
risk_compact and risk_compact_exact from the annex; numpy/scipy.
Outputs s5_results/contracts.json. All limits are solver time targets.
"""
import time, json, warnings
import numpy as np
from scipy.optimize import milp, linprog, Bounds, LinearConstraint
from s5_capital import DEMAND, cc, hr, OUT, write_json
import contract_hourly as ch
import risk_contract as rc
import risk_compact as compact
import risk_compact_exact as rce
 
 
def full_blocks(periods, levels, quota, uncertain):
    """Existing compact contract model, with all original monthly bounds active."""
    factors=[(1,1,1,1,1),(1.10,.90,.80,.80,1.10),(.90,1.10,1.20,1.20,.90)] if uncertain else [(1,1,1,1,1)]
    d=np.array([DEMAND*f[0] for f in factors])
    u=np.array([cc.base*np.array([f[1]]*15+[f[2]]+[f[3]]*2) for f in factors])
    conv=np.array([cc.cost[-1]*f[4] for f in factors]);price=cc.cost[:18]
    assert np.all(u<=cc.hours[None,:,None]*cc.power[None,None,:]+1e-8)
    n=18*periods;ns=len(factors);w=np.zeros((ns,12,n))
    for m in range(12):
        group=m//(12//periods);w[:,m,18*group:18*(group+1)]=u[:,m,:]/levels
    energy=w.sum(axis=1);target=quota*d.sum(axis=1)
    c=np.mean(energy*(np.tile(price,periods)[None,:]-conv[:,None]),axis=0)
    constant=float(np.mean(d.sum(axis=1)*conv));a=np.vstack([w.reshape(-1,n),energy])
    lo=np.r_[np.zeros(ns*12),target];hi=np.r_[d.ravel(),np.full(ns,np.inf)]
    start=time.perf_counter()
    lp=linprog(c/1e6,A_ub=np.vstack([w.reshape(-1,n),-energy]),b_ub=np.r_[d.ravel(),-target],bounds=[(0,levels)]*n,method='highs',options={'threads':1})
    lp_time=time.perf_counter()-start
    start=time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        r=milp(c/1e6,integrality=np.ones(n),bounds=Bounds(0,levels),constraints=LinearConstraint(a,lo,hi),options={'time_limit':2.,'mip_rel_gap':0.,'threads':1})
    elapsed=time.perf_counter()-start
    out=dict(periods=periods,levels=levels,expanded_variables=n*levels,groups=n,quota=quota,scenarios=ns,lp_status=int(lp.status),status=int(r.status),seconds=elapsed,lp_seconds=lp_time,lp_cost=float(lp.fun*1e6+constant) if lp.success else None,message=str(r.message))
    dual=getattr(r,'mip_dual_bound',None);out['bound']=float(dual*1e6+constant) if dual is not None and np.isfinite(dual) else None
    if r.x is not None:
        x=np.rint(r.x).astype(int);assert np.max(abs(r.x-x))<1e-4
        assert np.all((x>=0)&(x<=levels))
        delivery=np.empty_like(u)
        for m in range(12):
            group=m//(12//periods);delivery[:,m,:]=u[:,m,:]*x[18*group:18*(group+1)]/levels
        ren=delivery.sum(axis=2);residual=d-ren
        assert np.min(delivery)>=-1e-7 and np.max(delivery-u)<=1e-7
        assert np.min(residual)>=-1e-6 and np.max(abs(ren+residual-d))<1e-7
        assert np.all(ren.sum(axis=1)>=target-1e-6)
        z=float(np.mean((delivery*price).sum(axis=(1,2))+(residual*conv[:,None]).sum(axis=1)))
        assert abs(z-(constant+r.fun*1e6))<.05
        if lp.success:assert z>=out['lp_cost']-.05
        out.update(cost=z,shares=(100*ren.sum(axis=1)/d.sum(axis=1)).tolist(),x=x.tolist(),renewable=ren.sum(axis=1).tolist(),conventional=residual.sum(axis=1).tolist(),feasible=True)
        if out['bound'] is not None:
            assert out['bound']<=z+.05
            out['gap_bound']=100*max(0,z-out['bound'])/z
        if r.status==0 and out['bound'] is not None:assert abs(z-out['bound'])<.05
    return out
 
 
def main():
    reports={'blocks':[], 'prepaid':[], 'risk':[]}
    for periods,k,q,uncertain in [(1,1,.35,False),(2,1,.35,False),(4,1,.35,False),(4,2,.35,False),(4,4,.35,False),(4,8,.35,False),(4,16,.35,False),(4,2,.35,True),(4,2,.30,False),(4,2,.40,False),(4,2,.50,False)]:
        row=full_blocks(periods,k,q,uncertain);reports['blocks'].append(row);write_json('contracts',reports)
        print('BLOCKS',row['expanded_variables'],q,row['scenarios'],row['status'],row.get('cost'),flush=True)
    # Original hourly prepaid model and cut generator; replace only the demand.
    hr.DEMAND=DEMAND;hr.POWER=cc.power;hr.COST=cc.cost
    for name,months in [('January',[0]),('Annual',range(12))]:
        hourly=ch.build(months);monthly=ch.build(months,monthly=True)
        h=ch.solve_cuts(hourly,limit=3.);m=ch.solve_cuts(monthly,limit=3.)
        transfer=ch.audit(hourly,m['bits'],require_quota=False)
        reports['prepaid'].append(dict(name=name,hourly=h,monthly=m,transfer=transfer))
        write_json('contracts',reports);print('PREPAID',name,m['status'],h['status'],h['cost'],flush=True)
    # Existing five-scenario, prepaid, disjunctive quota; use original exact compact cuts.
    for name in ('annual','quarterly'):
        p=rc.build(name);basis=compact.compact_profiles(p)
        for failures in ([1] if name=='annual' else [0,1,2]):
            problem=(p[0],p[1],failures,p[3]);row=rce.solve_compact(problem,basis,3.)
            # Recheck complete source-hour allocations using the original audit.
            audit=rc.audit(problem,np.array(row['bits'],int));assert abs(audit['cost']-row['cost'])<.1
            row.update(case=name,failures=failures,scenarios=audit['scenarios'])
            reports['risk'].append(row);write_json('contracts',reports)
            print('RISK',name,failures,row['certified'],row['cost'],row['bound'],flush=True)
 
if __name__=='__main__':main()
