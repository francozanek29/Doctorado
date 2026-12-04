"""Independently verify stored S5 outputs and export presentation tables.
Run after s5_capital and s5_contracts. Requires numpy, no external datasets.
"""
import json, csv
from pathlib import Path
import numpy as np
from s5_capital import ANCHOR, S1, DEMAND, FACTOR, cases, OUT, read_json, write_csv
from close_calc import cost, base, hours, power, eligible
 
 
def main():
    monthly=read_json('monthly');hourly=read_json('hourly')
    fuel=read_json('fuel');alg=read_json('algorithms');contracts=read_json('contracts')
    assert abs(DEMAND.sum()-ANCHOR)<1e-7
    assert np.max(abs(DEMAND/ANCHOR-S1/S1.sum()))<1e-15
    rows=[];max_balance=0.;max_cost_error=0.;max_capacity=0.
    for name,(u,c) in cases().items():
        r=monthly[name];x=np.array(r['x']);v=np.array(r['u'])
        assert np.allclose(u,v,rtol=0,atol=1e-8)
        assert np.array_equal(c,np.array(r['prices']))
        max_balance=max(max_balance,float(np.max(abs(x.sum(axis=1)-DEMAND))))
        max_capacity=max(max_capacity,float(np.max(x[:,:18]-u)))
        assert np.min(x)>=-1e-8 and np.all(x[:,:18]<=u+1e-7)
        z=float(np.sum(x*c));max_cost_error=max(max_cost_error,abs(z-r['cost']),abs(z-r['lp_cost']))
        assert abs(z-r['cost'])<1e-6 and abs(z-r['lp_cost'])<1e-5
        for resolution,entry in [('monthly',r),('hourly',hourly[name])]:
            assert abs(entry['demand']-ANCHOR)<1e-6
            assert abs(entry['renewable']+entry['conventional']-ANCHOR)<1e-6
            assert abs(entry['share']-100*entry['renewable']/ANCHOR)<1e-9
            assert abs(entry['unused']-(entry['available']-entry['renewable']))<1e-6
            assert abs(entry['savings']-(c[-1]*ANCHOR-entry['cost']))<1e-5
            assert abs(entry['average_cost']-entry['cost']/ANCHOR)<1e-10
            xagg=np.array(entry['x']);assert np.max(abs(xagg.sum(axis=1)-DEMAND))<1e-7
            assert np.all(xagg[:,:18]<=u+1e-6)
            assert abs(float((xagg*c).sum())-entry['cost'])<1e-5
            assert abs(entry['available']-u.sum())<1e-6
            for m,v in enumerate(entry['months']):
                assert abs(v['demand']-DEMAND[m])<1e-7
                assert abs(v['available']-u[m].sum())<1e-6
                assert abs(v['renewable']+v['conventional']-v['demand'])<1e-7
                assert abs(v['cost']-xagg[m]@c)<1e-6
            for tech,pci,ef in [('gas',48,56.1),('diesel',43,74.1)]:
                for fr in fuel[resolution+'_'+name][tech]:
                    assert abs(fr['tonnes']-3.6*entry['renewable']/(fr['efficiency']*pci))<1e-7
                    assert abs(fr['co2_tonnes']-3.6*entry['renewable']*ef/(fr['efficiency']*1000))<1e-7
            assert abs(fuel[resolution+'_'+name]['grid_comparison']-.29*(entry['solar']+entry['wind']))<1e-7
            rows.append({'scenario':name,'resolution':resolution,**{k:entry[k] for k in ['demand','available','renewable','conventional','unused','surplus','share','cost','average_cost','savings']},'gas_t':fuel[resolution+'_'+name]['gas'][1]['tonnes'],'co2_gas_t':fuel[resolution+'_'+name]['gas'][1]['co2_tonnes'],'diesel_t':fuel[resolution+'_'+name]['diesel'][1]['tonnes'],'co2_diesel_t':fuel[resolution+'_'+name]['diesel'][1]['co2_tonnes']})
        assert hourly[name]['cost']>=r['cost']-1e-5
    # Full independent audit of the four principal hourly files.
    count=0
    for name in ('A','B','C','D'):
        u,c=cases()[name];cap=power if name in ('A','C') else eligible
        records=list(csv.DictReader((OUT/f'hourly_{name}.csv').open()))
        assert len(records)==8760;count+=len(records)
        d=np.array([float(r['demand_mwh']) for r in records]);m=np.array([int(r['month']) for r in records]);light=np.array([int(r['daylight']) for r in records]);av=np.array([[float(r[f'U_F{i}']) for i in range(1,19)] for r in records]);x=np.array([[float(r[f'x_F{i}']) for i in range(1,20)] for r in records]);z=np.array([float(r['cost_usd']) for r in records])
        assert np.all(av>=0) and np.all(av<=cap+1e-8) and np.all(av[light==0,:15]==0)
        assert np.all(x>=-1e-8) and np.all(x[:,:18]<=av+1e-8)
        max_balance=max(max_balance,float(np.max(abs(x.sum(axis=1)-d))))
        max_capacity=max(max_capacity,float(np.max(x[:,:18]-av)))
        assert np.max(abs(x.sum(axis=1)-d))<1e-7 and np.max(abs(x@c-z))<1e-7
        assert abs(z.sum()-hourly[name]['cost'])<1e-6
        for j in range(12):
            mask=m==j+1;assert mask.sum()==hours[j]
            assert abs(d[mask].sum()-DEMAND[j])<1e-7
            assert np.allclose(av[mask].sum(axis=0),u[j],rtol=0,atol=1e-6)
    for record in alg['records']:
        j=record['month']-1;renew=np.array(record['x']);residual=DEMAND[j]-renew.sum()
        assert np.all(renew>=-1e-7) and np.all(renew<=base[j]+1e-7) and residual>=-1e-6
        z=renew@cost[:18]+residual*cost[-1];assert abs(z-record['cost'])<1e-5
        if record['model']=='BIN':assert np.all(np.minimum(abs(renew),abs(renew-base[j]))<1e-6)
        ref=alg['references'][j]['milp' if record['model']=='BIN' else 'lp'];assert abs(record['reference']-ref)<1e-7
        assert abs(record['gap']-max(0,100*(z-ref)/ref))<1e-8 and record['evaluations']==3000
        assert all(y[1]<=x[1]+1e-9 for x,y in zip(record['history'],record['history'][1:]))
    for r in contracts['blocks']:
        assert r['status']==0 and r['feasible'] and abs(r['cost']-r['bound'])<.05
        assert min(r['shares'])>=100*r['quota']-1e-7
    for r in contracts['prepaid']:
        for key in ('monthly','hourly'):
            q=r[key];assert q['status']=='certified' and abs(q['cost']-q['bound'])<.02
            assert q['share']>=35-1e-7
    for r in contracts['risk']:
        assert r['feasible'] and r['bound']<=r['cost']+.1
        assert sum(v['share']<.40-1e-10 for v in r['scenarios'])<=r['failures']
        assert abs(np.mean([v['cost'] for v in r['scenarios']])-r['cost'])<1e-5
    write_csv('annual_summary',rows)
    write_csv('normalization',[{'month':j+1,'original_mwh':float(S1[j]),'share':float(S1[j]/S1.sum()),'factor':float(FACTOR),'normalized_mwh':float(DEMAND[j])} for j in range(12)])
    report=dict(monthly_instances=12*len(monthly),hourly_intervals_audited_in_run=8760*len(hourly),independent_hourly_rows=count,stochastic_runs=len(alg['records']),evaluations=sum(r['evaluations'] for r in alg['records']),monthly_milp=len(alg['references']),contract_milp=len(contracts['blocks']),prepaid_certified=2*len(contracts['prepaid']),risk_cases=len(contracts['risk']),risk_certified=sum(r['certified'] for r in contracts['risk']),max_balance_residual=max_balance,max_capacity_violation=max_capacity,max_cost_discrepancy=max_cost_error)
    (OUT/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
 
if __name__=='__main__':main()
