from pathlib import Path
import sys,json,numpy as np,pandas as pd,time
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'codigo'))
import hourly as hr,close_calc as cc,meta_experiments as me,scalability as sc,contract_hourly as ch,risk_contract as rc,risk_compact as compact,risk_compact_exact as rce
D=pd.read_csv(P/'escenario_mensual.csv').sum_raw.to_numpy(); a=pd.read_csv(P/'escenario_cuartohorario_2025.csv');a['hour']=a.slot//4
hr.PROFILES=a.groupby(['month','hour']).predicted.mean().unstack().values.tolist();hr.DEMAND=D;hr.POWER=cc.power.copy();hr.COST=cc.cost.copy();me.DEMAND=D.tolist();sc.DEMAND=D.tolist();me.S2=[r['demand'] for r in json.loads((P.parents[1]/'actualizacion_cap6_2025/resultados/S2_exacto_sensibilidad.json').read_text()) if r['q']==0]
R=P/'resultados';sc.OUT=R/'scale_2025';sc.OUT.mkdir(exist_ok=True);me.OUT=R/'meta_2025';me.OUT.mkdir(exist_ok=True)
write=lambda n,v:(R/(n+'.json')).write_text(json.dumps(v,indent=2,default=lambda v:v.tolist() if hasattr(v,'tolist') else float(v)))
def calibration():
 # Diagnostic and sweep only, holding the preselected operating settings fixed in the independent evaluation.
 for k in ('AG','ABC'):me.save('pilot_'+k,me.batch(k,[0],range(5) if k=='AG' else range(1000,1005),me.BASE,label='pilot'))
 cases=[('base',{}),('budget1200',{'budget':1200}),('limit10',{'limit':10}),('pressure4',{'pressure':4}),('components3',{'components':3}),('normalized',{'normalized':True}),('diverse',{'diverse':True}),('random_repair',{'repair_mode':'random'})];records=[]
 for scenario in ('S1','S2'):
  for label,change in cases:records+=me.batch('ABC',[0],range(1000,1005),{**me.BASE,**change},scenario=scenario,label=label)
 me.save('diagnosis',records)
 for k in ('AG','ABC'):
  for binary in (False,True):me.calibration(k,binary)
 # S1 annual contract with fixed selected parameters, enumeration and MILP.
 d=D.sum();u=(cc.power*cc.hours.sum()*.25).tolist();q=.35;assert all(cc.base.sum(axis=1)<D)
 z,seconds,gap,bound=me.exact_bin(d,u,q);lp=me.exact_lp(d,u,q);start=time.perf_counter();bits=((np.arange(1<<18,dtype=np.uint32)[:,None]>>np.arange(18,dtype=np.uint32))&1);energy=bits@u;cost=me.CONVENTIONAL*d+bits@(np.array(u)*me.DELTA);valid=(energy>=q*d)&(energy<=d);enum=float(cost[valid].min());et=time.perf_counter()-start;assert abs(enum-z)<1e-5
 rows=[]
 for kind in ('AG','ABC'):
  for seed in range(9000+(kind=='ABC')*1000,9030+(kind=='ABC')*1000):
   r=me.run(kind,d,u,seed,sc.CONFIG[kind],z,True,q);r.update(kind=kind);rows.append(r)
 write('annual_s1_2025',dict(z=z,lp=lp,seconds=seconds,bound=bound,enum=enum,enum_seconds=et,records=rows))
def scaling():
 for size,q,uncertain,n in [(36,.35,False,5),(72,.35,False,30),(144,.30,False,5),(144,.35,False,5),(144,.40,False,5),(144,.50,False,5),(144,.35,True,5),(288,.35,False,5),(576,.35,False,5),(1152,.35,False,30)]:
  try:sc.execute(size,q,uncertain,n)
  except AssertionError as e:print('NO EJECUTADO',size,q,uncertain,repr(e),flush=True)
def hourly():
 reports=[]
 for name,months in [('Enero',[0]),('Anual',range(12))]:
  p=ch.build(months);ext=ch.solve_milp(p,15);cut=ch.solve_cuts(p,15);monthly=ch.solve_cuts(ch.build(months,monthly=True),15);transfer=ch.audit(p,np.array(monthly['bits']),require_quota=False);runs=[]
  for k in ('AG','ABC'):
   for seed in ch.SEEDS:r=ch.search(p,k,seed);r.update(kind=k,seed=seed);runs.append(r)
  reports.append(dict(name=name,extensive=ext,cuts=cut,monthly=monthly,transfer=transfer,runs=runs));write('hourly_contract_s1_2025',reports);print(name,ext['cost'],cut['cost'],flush=True)
def risk():
 reports=[]
 for case in ('january','annual','quarterly'):
  start=time.perf_counter();p=rc.build(case);basis=compact.compact_profiles(p);prep=time.perf_counter()-start
  # If full contracted energy cannot meet the quota, the scenario is infeasible; report rather than relabel.
  if not rc.evaluate(p,np.ones(p[1],int))[1]:reports.append(dict(case=case,infeasible=True));write('risk_s1_2025',reports);continue
  exact=rc.solve_cuts(p,.5);ref=rce.solve_compact(p,basis,15.);runs=[]
  for k in ('AG','ABC'):
   for seed in range(81000,81000+p[3]):r=rc.search(p,k,seed);runs.append(r)
  reports.append(dict(case=case,exact=exact,reference=ref,runs=runs,prep=prep));write('risk_s1_2025',reports);print(case,ref['cost'],ref['bound'],flush=True)
  if case=='quarterly':
   original=rc.evaluate;rc.evaluate=rce.make_evaluator(p,basis);runs=[];exactruns=[];greedy=[]
   for phase,first,n in [('Piloto',82000,5),('Final',83000,10)]:
    for k in ('AG','ABC'):
     for seed in range(first,first+n):r=rc.search(p,k,seed);r.update(phase=phase);runs.append(r)
   for _ in range(5):exactruns.append(rce.solve_compact(p,basis,.5));greedy.append(rce.greedy(p,.5))
   rc.evaluate=original;write('compact_risk_s1_2025',dict(runs=runs,exact=exactruns,greedy=greedy,reference=ref));print('compacto listo',flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):globals()[sys.argv[1]]()
