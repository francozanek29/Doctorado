"""Sequential synthetic contract experiments. All inputs come from the prior package."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import json, time, sys, platform, warnings
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.stats import t, mannwhitneyu
from meta_experiments import DEMAND,HOURS,POWER,PRICE,CONVENTIONAL
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'scale_results'; OUT.mkdir(exist_ok=True)
CONFIG={name:json.loads((ROOT/'meta_results'/f'cal_{name}_True.json').read_text())['selected'] for name in ('AG','ABC')}
LIMIT=.15
SHAPES={18:(1,1),36:(2,1),72:(4,1),144:(4,2),288:(4,4),576:(4,8),1152:(4,16)}
 
def build(size,q=.35,uncertain=False):
    start=time.perf_counter(); periods,k=SHAPES[size]; groups=18*periods
    if uncertain:
        factors=[(1,1,1,1,1),(1.10,.90,.80,.80,1.10),(.90,1.10,1.20,1.20,.90)]
    else: factors=[(1,1,1,1,1)]
    demand=[]; capacity=[]; conventional=[]
    base=np.outer(HOURS,POWER)*.25
    for dm,solar,wind,biomass,cm in factors:
        demand.append(np.array(DEMAND)*dm)
        capacity.append(base*np.array([solar]*15+[wind]+[biomass]*2))
        conventional.append(CONVENTIONAL*cm)
    demand=np.array(demand); capacity=np.array(capacity); conventional=np.array(conventional)
    assert np.all(capacity<=np.outer(HOURS,POWER)[None,:,:]+1e-8)
    assert np.all(capacity.sum(axis=2)<=demand+1e-8), 'Upper demand constraints would need additional repair'
    # Each group is a supplier and a disjoint delivery period. Each alternative is a distinct fraction.
    weights=np.zeros((len(factors),12,groups)); prices=np.tile(PRICE,periods)
    for m in range(12):
        group=m//(12//periods)
        weights[:,m,group*18:(group+1)*18]=capacity[:,m,:]/k
    energy=weights.sum(axis=1); target=q*demand.sum(axis=1)
    coeff=np.mean(energy*(prices[None,:]-conventional[:,None]),axis=0)
    constant=float(np.mean(demand.sum(axis=1)*conventional))
    assert np.all(energy.sum(axis=1)*k>=target-1e-6)
    # One-hot choice for positive sizes; zero means no contract.
    fractions=np.tile(np.arange(1,k+1),groups)
    columns=np.repeat(np.arange(groups),k)
    exclusive=np.eye(groups)[:,columns]
    monthly=weights.reshape(-1,groups)[:,columns]*fractions
    annual=energy[:,columns]*fractions
    matrix=np.vstack([exclusive,monthly,annual]); lower=np.r_[np.zeros(groups+len(factors)*12),target]
    upper=np.r_[np.ones(groups),demand.ravel(),np.full(len(factors),np.inf)]
    compact_matrix=np.vstack([weights.reshape(-1,groups),energy]); compact_lower=np.r_[np.zeros(len(factors)*12),target]; compact_upper=np.r_[demand.ravel(),np.full(len(factors),np.inf)]
    return dict(size=size,q=q,uncertain=uncertain,periods=periods,k=k,groups=groups,weights=weights,energy=energy,target=target,demand=demand,capacity=capacity,conventional=conventional,prices=prices,coeff=coeff,constant=constant,matrix=matrix,lower=lower,upper=upper,columns=columns,fractions=fractions,compact_matrix=compact_matrix,compact_lower=compact_lower,compact_upper=compact_upper,prep=time.perf_counter()-start)
 
def audit(p,x,reported):
    assert len(x)==p['groups'] and np.all(x==np.rint(x)) and np.all((x>=0)&(x<=p['k']))
    # Reconstruct source-month delivery without relying on objective coefficients.
    delivery=np.empty_like(p['capacity']); periods=p['periods']
    for m in range(12):
        g=m//(12//periods); delivery[:,m,:]=p['capacity'][:,m,:]*x[g*18:(g+1)*18]/p['k']
    assert np.all(delivery>=-1e-7) and np.all(delivery<=p['capacity']+1e-7)
    renewable=delivery.sum(axis=2); residual=p['demand']-renewable
    assert np.all(residual>=-1e-7) and np.max(np.abs(renewable+residual-p['demand']))<1e-6
    assert np.all(renewable.sum(axis=1)>=p['target']-1e-6)
    cost=float(np.mean((delivery*np.array(PRICE)).sum(axis=(1,2))+(residual*p['conventional'][:,None]).sum(axis=1)))
    assert abs(cost-reported)<.001,(cost,reported)
    return (renewable.sum(axis=1)/p['demand'].sum(axis=1)).tolist()
 
def exact(p,limit,compact=False,relax=False):
    start=time.perf_counter(); k=p['k']; g=p['groups']; n=g if compact else p['size']
    if compact: c=p['coeff']; a=p['compact_matrix']; lo=p['compact_lower']; hi=p['compact_upper']; cap=k
    else: c=p['coeff'][p['columns']]*p['fractions']; a=p['matrix']; lo=p['lower']; hi=p['upper']; cap=1
    # Shared preparation is measured separately; solver construction and checking are included here.
    constraint=LinearConstraint(a,lo,hi); bounds=Bounds(0,cap)
    remaining=max(.001,limit-(time.perf_counter()-start))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        r=milp(c/1e6,integrality=np.zeros(n) if relax else np.ones(n),bounds=bounds,constraints=constraint,options={'time_limit':remaining,'mip_rel_gap':0.0,'threads':1})
    val=None; share=None; x=None
    if r.x is not None:
        val=float(r.fun*1e6+p['constant'])
        if not relax:
            raw=np.rint(r.x).astype(int); assert np.max(abs(r.x-raw))<1e-4
            if not compact:
                assert np.all(raw.reshape(g,k).sum(axis=1)<=1)
                x=raw.reshape(g,k)@np.arange(1,k+1)
            else:x=raw
            share=audit(p,x,val);x=x.tolist()
        else: assert np.all(a@r.x>=lo-1e-5) and np.all(a@r.x<=hi+1e-5)
    dual=getattr(r,'mip_dual_bound',None); bound=(float(dual*1e6+p['constant']) if dual is not None and np.isfinite(dual) else None)
    if r.status==0 and val is not None:bound=val
    return dict(method='LP' if relax else ('MILP compact' if compact else 'MILP'),status=int(r.status),message=r.message,cost=val,bound=bound,solver_gap=getattr(r,'mip_gap',None),seconds=time.perf_counter()-start,share=share,x=x,limit=limit,feasible=x is not None)
 
def search(p,kind,seed,limit=LIMIT):
    start=time.perf_counter(); rng=np.random.default_rng(seed); cfg=CONFIG[kind]; n=cfg['population']; k=p['k']; g=p['groups']; count=0; scouts=0; repairs=0; best=np.inf; bx=None; history=[]
    def fix(x):
        nonlocal repairs
        if np.any(p['energy']@x<p['target']-1e-6):
            repairs+=1
            for j in rng.permutation(g):
                if x[j]<k:x[j]+=rng.integers(1,k-x[j]+1)
                if np.all(p['energy']@x>=p['target']-1e-6):break
            # If a random increment was insufficient, a second pass saturates random groups.
            if np.any(p['energy']@x<p['target']-1e-6):
                for j in rng.permutation(g):
                    x[j]=k
                    if np.all(p['energy']@x>=p['target']-1e-6):break
        assert np.all(p['energy']@x>=p['target']-1e-6)
        return x
    def evaluate(x):
        nonlocal count,best,bx
        z=float(p['constant']+p['coeff']@x);count+=1
        if z<best-1e-8:
            best=z;bx=x.copy();history.append([time.perf_counter()-start,count,best])
        return z
    def init():return fix(rng.integers(0,k+1,g))
    pop=np.array([init() for _ in range(n)]); values=np.array([evaluate(x) for x in pop]); fail=np.zeros(n,int)
    def more():return time.perf_counter()-start<limit
    while more():
        if kind=='AG':
            children=[];scores=[]
            for _ in range(n):
                if not more():break
                a,b=[min(rng.integers(n,size=cfg['tournament']),key=lambda i:values[i]) for _ in range(2)]
                x=np.where(rng.random(g)<.5,pop[a],pop[b]); mask=rng.random(g)<cfg['mutation']; x[mask]=(x[mask]+rng.integers(1,k+1,size=mask.sum()))%(k+1)
                x=fix(x);children.append(x);scores.append(evaluate(x))
            if children:
                pool=np.vstack([pop,children]); all_values=np.r_[values,scores]; ids=np.argsort(all_values,kind='stable')[:n];pop=pool[ids];values=all_values[ids]
        else:
            for phase in range(2):
                w=(1+(values-values.min())/(np.ptp(values)+1))**(-cfg['pressure']);w/=w.sum()
                for j in range(n):
                    if not more():break
                    i=j if phase==0 else rng.choice(n,p=w); other=rng.integers(n-1);other+=other>=i;x=pop[i].copy()
                    for idx in rng.choice(g,size=cfg['components'],replace=False):
                        if x[idx]!=pop[other,idx]:x[idx]=pop[other,idx]
                        elif rng.random()<.2:x[idx]=(x[idx]+rng.integers(1,k+1))%(k+1)
                    x=fix(x);z=evaluate(x)
                    if z<values[i]:pop[i]=x;values[i]=z;fail[i]=0
                    else:fail[i]+=1
            for i in range(n):
                if not more():break
                if fail[i]>=cfg['limit']:pop[i]=init();values[i]=evaluate(pop[i]);fail[i]=0;scouts+=1
    share=audit(p,bx,best)
    return dict(method=kind,seed=seed,cost=best,seconds=time.perf_counter()-start,evaluations=count,scouts=scouts,repairs=repairs,share=share,x=bx.tolist(),history=history,feasible=True,limit=limit)
 
def execute(size,q,uncertain,count):
    p=build(size,q,uncertain); tag=f'{size}_{q}_{int(uncertain)}'; path=OUT/(tag+'.json')
    if path.exists():data=json.loads(path.read_text())
    else:
        # Full capacity is an independently checked feasibility witness before solving.
        witness=np.full(p['groups'],p['k']);audit(p,witness,p['constant']+p['coeff']@witness)
        reference=exact(p,2,compact=True);lp=exact(p,2,relax=True); timed=exact(p,LIMIT);compact=exact(p,LIMIT,compact=True)
        data=dict(size=size,q=q,uncertain=uncertain,groups=p['groups'],periods=p['periods'],k=p['k'],constraints=len(p['lower']),compact_constraints=len(p['compact_lower']),scenarios=len(p['target']),prep=p['prep'],reference=reference,lp=lp,timed=timed,compact=compact,runs=[])
        path.write_text(json.dumps(data,indent=1))
    # Pilot then additional seeds, one algorithm at a time. No historical runs are repeated.
    for kind in ('AG','ABC'):
        if not any(r['method']==kind for r in data['runs']):
            data['runs'].append(search(p,kind,50000+(kind=='ABC')*10000));path.write_text(json.dumps(data,indent=1))
    for kind in ('AG','ABC'):
        existing=sum(r['method']==kind for r in data['runs'])
        for j in range(existing,count):
            data['runs'].append(search(p,kind,50000+(kind=='ABC')*10000+j));path.write_text(json.dumps(data,indent=1))
    ref=data['reference']; valid_bounds=[r['bound'] for r in (ref,data['lp'],data['timed'],data['compact']) if r['bound'] is not None]; lower=max(valid_bounds)
    costs=[r['cost'] for r in (ref,data['timed'],data['compact'],*data['runs']) if r['cost'] is not None]; upper=min(costs); assert lower<=upper+.01
    data['lower']=lower;data['upper']=upper;data['certified']=abs(lower-upper)<.01
    for r in data['runs']:
        audit(p,np.array(r['x']),r['cost']);r['gap']=100*(r['cost']-lower)/lower;r['difference_best']=100*(r['cost']-upper)/upper
    path.write_text(json.dumps(data,indent=1));print(tag, 'bound',lower,'best',upper,'certified',data['certified'],'MILP',data['timed']['seconds'],'AG',np.mean([r['gap'] for r in data['runs'] if r['method']=='AG']),'ABC',np.mean([r['gap'] for r in data['runs'] if r['method']=='ABC']),flush=True)
    return data
 
if __name__=='__main__':
    if sys.argv[1]=='verify':
        p=build(18);r=exact(p,2,compact=True);assert abs(r['cost']-672759873.56)<.01;assert r['status']==0
        (OUT/'verification.json').write_text(json.dumps(r,indent=1));print(r['cost'],np.__version__,scipy.__version__,platform.platform())
    else:execute(int(sys.argv[1]),float(sys.argv[2]),bool(int(sys.argv[3])),int(sys.argv[4]))
