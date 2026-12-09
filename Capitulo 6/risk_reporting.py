"""Recompute all recorded solutions and export final comparison table/figure."""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from risk_contract import CASES, OUT, TARGET, build
 
 
def check_record(problem, record, reference):
    scenarios, n, allowed, _ = problem
    bits = np.asarray(record['bits'])
    assert bits.shape == (n,) and np.all((bits==0)|(bits==1))
    costs, violations = [], 0
    max_balance = 0.
    for (d,a,p,c), stored in zip(scenarios, record['scenarios']):
        offered = a*bits[None,:]
        renewable = offered.sum(axis=1)
        use = np.minimum(renewable,d)
        allocation = offered*np.divide(use,renewable,
            out=np.zeros_like(use),where=renewable>0)[:,None]
        residual = np.maximum(d-renewable,0.)
        surplus = renewable-use
        max_balance = max(max_balance,float(np.max(abs(allocation.sum(axis=1)+residual-d))))
        assert np.all(allocation>=-1e-8) and np.all(allocation<=a+1e-8)
        assert np.all(surplus>=-1e-8) and np.all(residual>=0)
        assert np.allclose(renewable,use+surplus,atol=1e-8,rtol=0)
        value = float(p@bits+c*residual.sum()); costs.append(value)
        share = float(use.sum()/d.sum()); violations += share<TARGET-1e-10
        for name,v in [('cost',value),('share',share),('demand',d.sum()),
                       ('used',use.sum()),('conventional',residual.sum()),
                       ('surplus',surplus.sum()),('contracted',renewable.sum())]:
            assert abs(stored[name]-v)<1e-4,(name,stored[name],v)
    assert max_balance<1e-7 and violations<=allowed
    assert abs(np.mean(costs)-record['cost'])<1e-4
    assert record['cost']>=reference-.1
    return max_balance
 
 
def main():
    count=0; maximum=0.; rows=[]
    cases=[('january','january'),('annual','annual'),('quarterly','quarterly'),
           ('compact','quarterly'),('compact_exact','quarterly')]
    for name,case in cases:
        problem=build(case)
        data=json.loads((OUT/(name+'.json')).read_text())
        bound=data['reference']['bound']; opt=data['reference']['cost']
        records=list(data['runs'])
        for key in ('exact','greedy','reference'):
            value=data.get(key,[])
            records.extend(value if isinstance(value,list) else [value])
        for r in records:
            maximum=max(maximum,check_record(problem,r,bound));count+=1
            rows.append(dict(experiment=name,method=r['method'],seed=r.get('seed',''),
                cost=r['cost'],gap_pct=100*(r['cost']/opt-1),
                seconds=r['seconds'],bound=r.get('bound',''),calls=r.get('calls','')))
    problem=build('quarterly')
    for r in json.loads((OUT/'policy.json').read_text()):
        p=(problem[0],problem[1],r['allowed'],problem[3])
        maximum=max(maximum,check_record(p,r,r['bound']));count+=1
        rows.append(dict(experiment='policy_'+str(r['allowed']),method=r['method'],
            seed='',cost=r['cost'],gap_pct=0,seconds=r['seconds'],
            bound=r['bound'],calls=''))
    with (OUT/'comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    fig,ax=plt.subplots(figsize=(7,3.8))
    data=[r for r in rows if r['experiment']=='compact_exact']
    for method,marker in [('MILP compact cuts','s'),('Greedy 1-flip','D'),('AG','o'),('ABC','^')]:
        rs=[r for r in data if r['method']==method]
        ax.scatter([1000*r['seconds'] for r in rs],
                   [max(0,r['gap_pct']) for r in rs],label=method,marker=marker)
    ax.axvline(500,linestyle='--',color='gray',linewidth=1,label='Objetivo temporal')
    ax.set_xlabel('Tiempo total de resolución (ms)');ax.set_ylabel('Brecha frente al óptimo (%)')
    ax.grid(alpha=.2);ax.legend(fontsize=8);fig.tight_layout()
    fig.savefig(OUT/'comparison.png',dpi=220);plt.close(fig)
    audit=dict(records=count,max_balance=maximum,certification_tolerance_usd=.1)
    (OUT/'audit.json').write_text(json.dumps(audit,indent=2));print(audit)
 
 
if __name__=='__main__':
    main()
