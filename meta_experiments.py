"""Self-contained S1 calibration; S2 diagnostic only. No external input files."""
import json, math, random, statistics as st, time, sys
from pathlib import Path
from itertools import product
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint
from scipy.stats import mannwhitneyu, t
DEMAND=[427895.12,376799.31,402933.91,395685.42,380023.27,415673.26,428953.12,416349.63,397651.54,406573.29,384619.28,410002.56]
S2=[105413.77,92339.23,99747.95,89508.02,99274.09,102835.84,99110.69,94721.86,90413.86,94795.28,92503.71,97736.75]
HOURS=[744,672,744,720,744,720,744,744,720,744,720,744]
POWER=[11,15,20,22.5,49.5,100,6.96,35,20.04,1,300,80,100,100,6,294.75,1,19]
PRICE=[62.55,62.25,50.67,60.75,50.58,50.82,50.52,65.25,50.58,49.26,188.82,65.10,49.62,67.80,66.09,180.06,154.68,115.55]
CONVENTIONAL=164.80
DELTA=[c-CONVENTIONAL for c in PRICE]
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'meta_results';OUT.mkdir(exist_ok=True)
TRAIN=(0,6); TEST=tuple(m for m in range(12) if m not in TRAIN)
BASE={'population':20,'budget':600,'mutation':.1,'intensity':.2,'tournament':3,'limit':100,'pressure':1,'components':1,'normalized':False,'diverse':False,'repair_mode':'proportional'}
CAL_SEEDS=range(100,105); TEST_SEEDS=range(3000,3030)

def instance(month,scenario='S1'):
    return (DEMAND if scenario=='S1' else S2)[month],[p*HOURS[month]*.25 for p in POWER]

def audit(x,d,u,reported_cost,q=0,binary=False):
    renewable=sum(x); conventional=d-renewable
    actual=sum(v*c for v,c in zip(x,PRICE))+conventional*CONVENTIONAL
    assert all(-1e-7<=v<=cap+1e-7 for v,cap in zip(x,u))
    assert conventional>=-1e-6 and abs(renewable+conventional-d)<1e-6
    assert renewable>=q*d-1e-6 and math.isclose(actual,reported_cost,rel_tol=1e-12,abs_tol=1e-5)
    if binary: assert all(min(abs(v),abs(v-cap))<1e-6 for v,cap in zip(x,u))
    return renewable/d

def merit(d,u,q=0):
    x=[0.]*18; remaining=d
    for i in sorted(range(18),key=lambda i:PRICE[i]):
        if PRICE[i]>=CONVENTIONAL and sum(x)>=q*d-1e-8:break
        take=min(u[i],remaining if PRICE[i]<CONVENTIONAL else q*d-sum(x));x[i]=max(0,take);remaining-=x[i]
    z=CONVENTIONAL*d+sum(a*b for a,b in zip(x,DELTA));audit(x,d,u,z,q)
    return z

def exact_lp(d,u,q=0):
    result=linprog(PRICE+[CONVENTIONAL],A_eq=[np.ones(19)],b_eq=[d],A_ub=[[-1]*18+[0]],b_ub=[-q*d],bounds=[(0,v) for v in u]+[(0,d)],method='highs')
    assert result.success
    audit(result.x[:-1],d,u,result.fun,q)
    return float(result.fun)

def exact_bin(d,u,q=0):
    start=time.perf_counter()
    result=milp(np.array(u)*DELTA,integrality=np.ones(18),bounds=Bounds(0,1),constraints=LinearConstraint([u],q*d,d),options={'mip_rel_gap':0.0,'time_limit':5})
    assert result.success
    z=CONVENTIONAL*d+float(result.fun);audit(np.rint(result.x)*u,d,u,z,q,True)
    return z,time.perf_counter()-start,float(result.mip_gap),CONVENTIONAL*d+float(result.mip_dual_bound)

def run(kind,d,u,seed,config,reference,binary=False,q=0):
    start=time.perf_counter(); rng=random.Random(seed); n=config['population']; budget=config['budget']; norm=config['normalized'] and not binary
    caps=[1.]*18 if norm or binary else u; coeff=[a*b for a,b in zip(u,DELTA)] if norm or binary else DELTA
    scale=u if norm or binary else [1.]*18; need_repair=sum(u)>d or q>0
    repair_count=0; scouts=0; count=0; best=float('inf'); best_x=None; history=[]; max_fail=0
    def energy(x):return sum(a*b for a,b in zip(x,scale))
    def fix(x):
        nonlocal repair_count
        if binary:x=[int(v>=.5) for v in x]
        else:x=[max(0,min(v,cap)) for v,cap in zip(x,caps)]
        if not need_repair:return x
        s=energy(x)
        if s>d+1e-7:
            repair_count+=1
            if binary or config['repair_mode']=='random':
                order=list(range(18));rng.shuffle(order)
                for j in order:
                    if binary: s-=x[j]*u[j];x[j]=0
                    else:
                        drop=min(x[j]*scale[j],s-d);x[j]-=drop/scale[j];s-=drop
                    if s<=d+1e-7:break
            else:x=[v*d/s for v in x]
        if q and energy(x)<q*d-1e-7:
            # This repair is used only on the annual contract instance, where all blocks fit.
            assert binary and sum(u)<=d
            order=list(range(18));rng.shuffle(order)
            for j in order:
                x[j]=1
                if energy(x)>=q*d-1e-7:break
        return x
    def initial():
        if config['diverse'] and not binary:return fix([cap*(rng.random() if rng.random()<.5 else rng.choice((0.,1.))) for cap in caps])
        return fix([rng.random()*cap for cap in caps])
    def score(x):
        nonlocal count,best,best_x
        z=CONVENTIONAL*d+sum(a*b for a,b in zip(x,coeff));count+=1
        if z<best:best=z;best_x=x.copy()
        if count==n or count%100==0 or count==budget:history.append((count,100*(best-reference)/reference))
        return z
    pop=[initial() for _ in range(n)]; values=[score(x) for x in pop]; fail=[0]*n
    initial_diversity=st.mean(st.pstdev([x[j]/caps[j] for x in pop]) for j in range(18))
    while count<budget:
        if kind=='AG':
            children=[]; child_values=[]
            for _ in range(min(n,budget-count)):
                a,b=[min((rng.randrange(n) for _ in range(config['tournament'])),key=values.__getitem__) for _ in range(2)]
                weights=[rng.random() for _ in range(18)]; mask=[rng.random()<config['mutation'] for _ in range(18)]
                if binary:x=[(pop[a][j] if weights[j]<.5 else pop[b][j]) for j in range(18)];x=[1-v if mask[j] else v for j,v in enumerate(x)]
                else:x=[weights[j]*pop[a][j]+(1-weights[j])*pop[b][j]+(rng.gauss(0,config['intensity'])*caps[j] if mask[j] else 0) for j in range(18)]
                x=fix(x);children.append(x);child_values.append(score(x))
            pool=pop+children; all_values=values+child_values; indices=sorted(range(len(pool)),key=all_values.__getitem__)[:n];pop=[pool[j] for j in indices];values=[all_values[j] for j in indices]
        else:
            for phase in range(2):
                low=min(values); spread=max(values)-low+1
                weights=[(1+(v-low)/spread)**(-config['pressure']) for v in values]
                for j in range(n):
                    if count>=budget:break
                    i=j if phase==0 else rng.choices(range(n),weights=weights,k=1)[0]
                    k=rng.randrange(n-1);k+=k>=i;x=pop[i].copy()
                    indices=[rng.randrange(18)] if config['components']==1 else rng.sample(range(18),config['components'])
                    for idx in indices:
                        if binary:
                            if x[idx]!=pop[k][idx] or rng.random()<.2:x[idx]=1-x[idx]
                        else:x[idx]+=rng.uniform(-1,1)*(x[idx]-pop[k][idx])
                    x=fix(x);z=score(x)
                    if z<values[i]:pop[i]=x;values[i]=z;fail[i]=0
                    else:fail[i]+=1;max_fail=max(max_fail,fail[i])
            for i in range(n):
                if count>=budget:break
                if fail[i]>=config['limit']:
                    pop[i]=initial();values[i]=score(pop[i]);fail[i]=0;scouts+=1
    x=[a*b for a,b in zip(best_x,scale)];share=audit(x,d,u,best,q,binary)
    assert count==budget and best>=reference-1e-5 and all(b[1]<=a[1]+1e-9 for a,b in zip(history,history[1:]))
    return {'seed':seed,'gap':max(0.,100*(best-reference)/reference),'cost':best,'seconds':time.perf_counter()-start,'evaluations':count,'scouts':scouts,'max_fail':max_fail,'repair_count':repair_count,'diversity':initial_diversity,'share':share,'x':x,'history':history,'feasible':True}

def save(name,obj): (OUT/(name+'.json')).write_text(json.dumps(obj,indent=1),encoding='utf8')
def read(name):return json.loads((OUT/(name+'.json')).read_text())
def batch(kind,months,seeds,config,binary=False,scenario='S1',label='',q=0):
    records=[]
    for m in months:
        d,u=instance(m,scenario);reference=exact_bin(d,u,q)[0] if binary else merit(d,u,q)
        for seed in seeds:
            row=run(kind,d,u,seed,config,reference,binary,q);row.update(month=m+1,kind=kind,scenario=scenario,model='BIN' if binary else 'LP',label=label,config=config,reference=reference);records.append(row)
    return records

def summary(records):
    gaps=[r['gap'] for r in records]; n=len(gaps); mean=st.mean(gaps);sd=st.stdev(gaps) if n>1 else 0
    margin=float(t.ppf(.975,n-1))*sd/math.sqrt(n) if n>1 else 0
    return dict(n=n,mean=mean,median=st.median(gaps),sd=sd,min=min(gaps),max=max(gaps),ci_low=mean-margin,ci_high=mean+margin,opt=sum(g<=1e-7 for g in gaps),seconds=st.mean(r['seconds'] for r in records),scouts=st.mean(r['scouts'] for r in records),repairs=st.mean(r['repair_count'] for r in records),diversity=st.mean(r['diversity'] for r in records),max_fail=max(r['max_fail'] for r in records),feasible=sum(r['feasible'] for r in records))

def calibration(kind,binary=False):
    # Coordinate search at a common fixed budget; training only.
    base=BASE.copy();base['budget']=3000; results=[]
    def evaluate(config,label):
        records=batch(kind,TRAIN,CAL_SEEDS,config,binary,label=label);results.extend(records);return summary(records)['mean']
    for budget in (600,1200,3000,6000):evaluate({**BASE,'budget':budget},f'budget={budget}')
    axes=([('limit',[10,20,50,100]),('population',[10,20,40]),('pressure',[1,4]),('components',[1,3])] if kind=='ABC' else [('population',[10,20,40]),('mutation',[.05,.1,.2]),('tournament',[2,3,5])]+([] if binary else [('intensity',[.1,.2,.4])]))
    for key,values in axes:
        options=[]
        for v in values:
            trial={**base,key:v};options.append((evaluate(trial,f'{key}={v}'),v,trial))
        base=min(options,key=lambda a:(a[0],a[1]))[2]
    save(f'cal_{kind}_{binary}',{'records':results,'selected':base});print(kind,binary,base,flush=True)

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='reference':
        assert abs(sum(DEMAND)-4843159.71)<.001 and sum(HOURS)==8760 and abs(sum(POWER)-1181.75)<1e-6
        refs=[]
        for m in range(12):
            d,u=instance(m);start=time.perf_counter();z=merit(d,u);merit_time=time.perf_counter()-start;start=time.perf_counter();lp=exact_lp(d,u);lp_time=time.perf_counter()-start;assert abs(z-lp)<1e-5
            refs.append(dict(month=m+1,d=d,u=sum(u),z=z,lp=lp,merit_time=merit_time,lp_time=lp_time))
        d,u=instance(0);bad=[0.]*18;bad[0]=u[0]+1
        try:audit(bad,d,u,CONVENTIONAL*d+sum(a*b for a,b in zip(bad,DELTA)));raise RuntimeError('Invalid vector was accepted')
        except AssertionError:pass
        save('reference',refs);print(refs[0],flush=True)
    elif stage.startswith('pilot'):
        kind=stage.split('_')[1];records=batch(kind,[0],[0 if kind=='AG' else 1000],BASE,label='pilot');save(stage,records);records+=batch(kind,[0],range(1,5) if kind=='AG' else range(1001,1005),BASE,label='pilot');save(stage,records);print(summary(records),flush=True)
    elif stage=='diagnosis':
        cases=[('base',{}),('budget1200',{'budget':1200}),('limit10',{'limit':10}),('pressure4',{'pressure':4}),('components3',{'components':3}),('normalized',{'normalized':True}),('diverse',{'diverse':True}),('random_repair',{'repair_mode':'random'})];records=[]
        for scenario in ('S1','S2'):
            for label,change in cases:
                records+=batch('ABC',[0],range(1000,1005),{**BASE,**change},scenario=scenario,label=label)
        save(stage,records);print('diagnosis',len(records),flush=True)
    elif stage.startswith('cal_'):
        _,kind,model=stage.split('_');calibration(kind,model=='BIN')
    elif stage.startswith('eval_'):
        _,kind,model=stage.split('_');binary=model=='BIN';chosen=read(f'cal_{kind}_{binary}')['selected'];records=[]
        for label,config in [('original600',BASE),('original3000',{**BASE,'budget':3000}),('calibrated3000',chosen)]:
            for m in range(12):
                for start,end in [(3000,3005),(3005,3010),(3010,3030)]:
                    # Independent streams across methods, configurations and months.
                    offset=(100000 if kind=='ABC' else 0)+(200000 if binary else 0)+1000*m+10000*['original600','original3000','calibrated3000'].index(label)
                    records+=batch(kind,[m],range(start+offset,end+offset),config,binary,label=label)
                    save(stage,records)
            print(stage,label,len(records),flush=True)
    elif stage=='binary_reference':
        records=[]
        for m in range(12):
            d,u=instance(m);z,seconds,gap,bound=exact_bin(d,u);lp=merit(d,u);assert abs(z-lp)<1e-5 and sum(u)<d
            records.append(dict(month=m+1,z=z,lp=lp,seconds=seconds,gap=gap,bound=bound))
        save(stage,records);print(records[0],flush=True)
    elif stage=='annual':
        # One contract decision per source, binding for all twelve months.
        d=sum(DEMAND);u=[p*sum(HOURS)*.25 for p in POWER];q=.35
        assert all(sum(instance(m)[1])<DEMAND[m] for m in range(12))
        z,seconds,gap,bound=exact_bin(d,u,q);lp=merit(d,u,q);assert abs(lp-exact_lp(d,u,q))<1e-5
        # Independent exhaustive check, including the generation of combinations.
        start=time.perf_counter();bits=((np.arange(1<<18,dtype=np.uint32)[:,None]>>np.arange(18,dtype=np.uint32))&1);energy=bits@u;cost=CONVENTIONAL*d+bits@(np.array(u)*DELTA);valid=(energy>=q*d)&(energy<=d);enum=float(cost[valid].min());enum_time=time.perf_counter()-start;assert abs(enum-z)<1e-5
        records=[]
        for kind in ('AG','ABC'):
            for seed in range(9000+(kind=='ABC')*1000,9030+(kind=='ABC')*1000):
                config=read(f'cal_{kind}_True')['selected'];r=run(kind,d,u,seed,config,z,True,q);r.update(kind=kind,month=0,label='annual',scenario='S1',model='BIN',reference=z,config=config);records.append(r)
        save(stage,dict(z=z,lp=lp,seconds=seconds,solver_gap=gap,bound=bound,enumeration=enum,enumeration_seconds=enum_time,records=records));print(z,lp,seconds,enum_time,flush=True)
