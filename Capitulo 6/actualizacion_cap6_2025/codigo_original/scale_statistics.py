"""Audit saved runs and produce descriptive and inferential statistics."""
import csv,json,platform,statistics as st
from pathlib import Path
import numpy as np
import scipy
from scipy.stats import mannwhitneyu
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scalability import OUT,build,audit,CONFIG,DEMAND,HOURS,POWER,PRICE,CONVENTIONAL
 
def write_csv(path,records):
    with path.open('w',newline='',encoding='utf8') as file:
        writer=csv.DictWriter(file,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
 
def main():
    records=[]; summaries=[]; tests=[]; exacts=[]; rng=np.random.default_rng(79113)
    cases=sorted([json.loads(f.read_text()) for f in OUT.glob('*_*.json')],key=lambda a:(a['size'],a['uncertain'],a['q']))
    for case in cases:
        p=build(case['size'],case['q'],case['uncertain']); lower=case['lower']; upper=case['upper']; assert lower<=upper+.01
        for key in ('reference','timed','compact'):
            r=case[key]
            if r['x'] is not None:audit(p,np.array(r['x']),r['cost'])
            if r['bound'] is not None and r['cost'] is not None:assert r['bound']<=r['cost']+.01
            exacts.append(dict(size=case['size'],q=case['q'],scenarios=case['scenarios'],role=key,method=r['method'],status=r['status'],cost=r['cost'],bound=r['bound'],solver_gap=r['solver_gap'],seconds=r['seconds'],prep=case['prep'],certified=case['certified']))
        groups={}
        for kind in ('AG','ABC'):
            rr=[r for r in case['runs'] if r['method']==kind]; assert len(set(r['seed'] for r in rr))==len(rr)
            for r in rr:
                audit(p,np.array(r['x']),r['cost']);assert r['cost']>=lower-.01; assert abs(r['gap']-100*(r['cost']-lower)/lower)<1e-10
                assert all(a[0]<=b[0] and a[1]<b[1] and a[2]>b[2] for a,b in zip(r['history'],r['history'][1:]));assert r['evaluations']>=CONFIG[kind]['population']; assert r['history'][-1][1]<=r['evaluations']
                records.append(dict(size=case['size'],q=case['q'],scenarios=case['scenarios'],method=kind,seed=r['seed'],cost=r['cost'],gap=r['gap'],seconds=r['seconds'],evaluations=r['evaluations'],scouts=r['scouts'],repairs=r['repairs'],feasible=r['feasible'],share_min=min(r['share']),share_max=max(r['share']),optimum=case['certified'] and abs(r['cost']-upper)<=.01))
            gaps=np.array([r['gap'] for r in rr]);groups[kind]=gaps
            boot=rng.choice(gaps,size=(5000,len(gaps)),replace=True).mean(axis=1); ci=np.quantile(boot,[.025,.975]); quart=np.quantile(gaps,[.25,.75]);
            summaries.append(dict(size=case['size'],q=case['q'],scenarios=case['scenarios'],method=kind,n=len(rr),mean=float(gaps.mean()),median=float(np.median(gaps)),sd=float(gaps.std(ddof=1)),minimum=float(gaps.min()),q1=float(quart[0]),q3=float(quart[1]),maximum=float(gaps.max()),ci_low=float(ci[0]),ci_high=float(ci[1]),feasible=sum(r['feasible'] for r in rr),optimum=sum(case['certified'] and abs(r['cost']-upper)<=.01 for r in rr),seconds=st.mean(r['seconds'] for r in rr),evaluations=st.mean(r['evaluations'] for r in rr),scouts=st.mean(r['scouts'] for r in rr),repairs=st.mean(r['repairs'] for r in rr)))
        if all(len(v)>=30 for v in groups.values()):
            a,b=groups['AG'],groups['ABC'];u,pval=mannwhitneyu(a,b,alternative='two-sided',method='asymptotic');tests.append(dict(size=case['size'],q=case['q'],scenarios=case['scenarios'],u=float(u),p=float(pval),rank_biserial=float(1-2*u/(len(a)*len(b)))))
    order=sorted(range(len(tests)),key=lambda i:tests[i]['p']);previous=0
    for rank,i in enumerate(order):
        previous=max(previous,min(1,tests[i]['p']*(len(tests)-rank)));tests[i]['holm']=previous
    write_csv(OUT/'individual.csv',records);write_csv(OUT/'summary.csv',summaries);write_csv(OUT/'exact.csv',exacts);write_csv(OUT/'tests.csv',tests)
    (OUT/'statistics.json').write_text(json.dumps(dict(summary=summaries,tests=tests,count=len(records),evaluations=sum(r['evaluations'] for r in records)),indent=2))
    base=[c for c in cases if c['q']==.35 and not c['uncertain']]; sizes=[c['size'] for c in base]
    fig,ax=plt.subplots(figsize=(7,3.7));ax.plot(sizes,[1000*c['timed']['seconds'] for c in base],'o-',label='MILP expandida');ax.plot(sizes,[1000*c['compact']['seconds'] for c in base],'s-',label='MILP compacta');
    for kind,marker in [('AG','^'),('ABC','d')]:ax.plot(sizes,[1000*st.mean(r['seconds'] for r in c['runs'] if r['method']==kind) for c in base],marker+'--',label=kind)
    ax.set_xscale('log',base=2);ax.set_yscale('log');ax.set_xticks(sizes,labels=sizes);ax.set_xlabel('Variables binarias de la representación expandida');ax.set_ylabel('Tiempo de resolución y auditoría (ms)');ax.legend(fontsize=8);ax.grid(alpha=.25);fig.tight_layout();fig.savefig(OUT/'times.png',dpi=200);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,3.7));positions=np.arange(len(base));
    for kind,offset in [('AG',-.17),('ABC',.17)]:
        ax.boxplot([[r['gap'] for r in c['runs'] if r['method']==kind] for c in base],positions=positions+offset,widths=.27,patch_artist=True,boxprops={'facecolor':'#94b8c6' if kind=='AG' else '#d6b293'},medianprops={'color':'black'})
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor='#94b8c6',label='AG'),Patch(facecolor='#d6b293',label='ABC')]);ax.set_xticks(positions,labels=sizes);ax.set_ylabel('Brecha respecto de óptimo (%)');ax.set_xlabel('Variables binarias');ax.grid(axis='y',alpha=.25);fig.tight_layout();fig.savefig(OUT/'gaps.png',dpi=200);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,3.7));case=next(c for c in base if c['size']==1152);times=np.linspace(.002,.15,75)
    for kind in ('AG','ABC'):
        all_values=[]
        for r in case['runs']:
            history=np.array(r['history']);idx=np.searchsorted(history[:,0],times,side='right')-1;values=np.full(len(times),np.nan);valid=idx>=0;values[valid]=100*(history[idx[valid],2]-case['lower'])/case['lower'];all_values.append(values)
        values=np.array(all_values);med=np.nanmedian(values,axis=0);ax.plot(times*1000,med,label=kind)
    ax.set_xlabel('Tiempo transcurrido (ms)');ax.set_ylabel('Mediana de la brecha (%)');ax.legend();ax.grid(alpha=.25);fig.tight_layout();fig.savefig(OUT/'convergence.png',dpi=200);plt.close(fig)
    (OUT/'environment.json').write_text(json.dumps({'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'platform':platform.platform(),'cpu':next((s.split(':',1)[1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines() if s.startswith('model name')),'unknown'),'threads_requested':1,'config':CONFIG,'demand':DEMAND,'hours':HOURS,'power':POWER,'price':PRICE,'conventional':CONVENTIONAL},indent=2))
    print('Audited',len(records),'runs,',sum(r['evaluations'] for r in records),'evaluations; tests',tests)
if __name__=='__main__':main()
