"""Recompute statistical summaries, verify saved runs, and plot the S1 experiments."""
from meta_experiments import *
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
LABELS=('original600','original3000','calibrated3000')
MODELS=('LP','BIN'); KINDS=('AG','ABC')

def holm(pvalues):
    adjusted=[0.]*len(pvalues); previous=0.
    for rank,index in enumerate(sorted(range(len(pvalues)),key=pvalues.__getitem__)):
        previous=max(previous,min(1.,(len(pvalues)-rank)*pvalues[index]));adjusted[index]=previous
    return adjusted

def all_records():
    records=[]
    for name in ('pilot_AG','pilot_ABC','diagnosis'):
        records.extend(dict(r,stage=name) for r in read(name))
    for model in MODELS:
        for kind in KINDS:
            name=f'cal_{kind}_{model=="BIN"}';records.extend(dict(r,stage=name) for r in read(name)['records'])
            name=f'eval_{kind}_{model}';records.extend(dict(r,stage=name) for r in read(name))
    records.extend(dict(r,stage='annual') for r in read('annual')['records'])
    return records

def export():
    records=all_records();evals=[r for r in records if r['stage'].startswith('eval_')]; assert len(evals)==4320
    monthly=[]; comparisons=[]; exact=read('reference');bin_exact=read('binary_reference');annual=read('annual');max_error=0.
    for r in records:
        if r['month']:
            d,u=instance(r['month']-1,r['scenario']);q=0
            ref=merit(d,u) if r['model']=='LP' else bin_exact[r['month']-1]['z']
        else:
            d=sum(DEMAND);u=[p*sum(HOURS)*.25 for p in POWER];q=.35;ref=annual['z']
            for m in range(12):
                md,mu=instance(m);assert sum(x*mu[i]/u[i] for i,x in enumerate(r['x']))<=md+1e-6
        share=audit(r['x'],d,u,r['cost'],q,r['model']=='BIN');assert abs(share-r['share'])<1e-12
        assert r['evaluations']==r['config']['budget'] and abs(ref-r['reference'])<1e-5
        cost=sum(x*c for x,c in zip(r['x'],PRICE))+(d-sum(r['x']))*CONVENTIONAL;max_error=max(max_error,abs(cost-r['cost']))
        assert abs(max(0.,100*(cost-ref)/ref)-r['gap'])<1e-9
        assert r['history'][-1][0]==r['evaluations'] and all(b[1]<=a[1]+1e-9 for a,b in zip(r['history'],r['history'][1:]))
    rng=np.random.default_rng(84163)
    for model in MODELS:
        for month in range(1,13):
            for kind in KINDS:
                for label in LABELS:
                    group=[r for r in evals if r['model']==model and r['month']==month and r['kind']==kind and r['label']==label]
                    assert len(group)==30 and len({r['seed'] for r in group})==30
                    g=np.array([r['gap'] for r in group]); means=g[rng.integers(0,len(g),size=(2000,len(g)))].mean(axis=1);s=summary(group)
                    monthly.append(dict(model=model,month=month,kind=kind,label=label,**s,bootstrap_low=float(np.quantile(means,.025)),bootstrap_high=float(np.quantile(means,.975)),q1=float(np.quantile(g,.25)),q3=float(np.quantile(g,.75))))
        for name,ak,al,bk,bl in [('AG vs ABC calibrated','AG','calibrated3000','ABC','calibrated3000'),('AG calibrated vs original','AG','calibrated3000','AG','original3000'),('ABC calibrated vs original','ABC','calibrated3000','ABC','original3000')]:
            family=[]
            for m in TEST:
                a=[r for r in evals if r['model']==model and r['month']==m+1 and r['kind']==ak and r['label']==al];b=[r for r in evals if r['model']==model and r['month']==m+1 and r['kind']==bk and r['label']==bl];assert not ({r['seed'] for r in a}&{r['seed'] for r in b})
                u,p=mannwhitneyu([r['gap'] for r in a],[r['gap'] for r in b],alternative='two-sided',method='asymptotic');family.append(dict(model=model,comparison=name,month=m+1,U=float(u),p=float(p),probability_a_lower=1-float(u)/(len(a)*len(b))))
            for r,p in zip(family,holm([r['p'] for r in family])):r['holm']=p
            comparisons.extend(family)
    save('statistical_summary',dict(monthly=monthly,comparisons=comparisons,audit=dict(total=len(records),monthly_evaluations=len(evals),total_evaluations=sum(r['evaluations'] for r in records),maximum_cost_error=max_error)))
    for name,data in [('monthly_summary',monthly),('tests',comparisons)]:
        with (OUT/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    with (OUT/'all_runs.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['stage','scenario','month','model','kind','label','seed','gap','cost','seconds','evaluations','scouts','max_fail','repair_count','diversity','share','feasible','reference','config']+[f'F{i}' for i in range(1,20)];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in records:
            d=sum(DEMAND) if r['month']==0 else instance(r['month']-1,r['scenario'])[0];x=r['x']+[d-sum(r['x'])];w.writerow({**{k:r[k] for k in fields[:19]},**{f'F{i+1}':v for i,v in enumerate(x)}})
    for model in MODELS:
        reserve=[r for r in evals if r['model']==model and r['month'] not in (1,7)]
        fig,ax=plt.subplots(figsize=(7.0,3.8));groups=[[max(r['gap'],1e-8) for r in reserve if r['kind']==kind and r['label']==label] for kind in KINDS for label in LABELS];ax.boxplot(groups,tick_labels=['AG 600','AG 3000','AG ajust.','ABC 600','ABC 3000','ABC ajust.'],showfliers=True);ax.set_yscale('log');ax.set_ylabel('Brecha de optimalidad (%)');ax.grid(axis='y',alpha=.25);ax.tick_params(axis='x',labelsize=9);fig.tight_layout();fig.savefig(OUT/f'box_{model}.png',dpi=180);plt.close(fig)
        fig,ax=plt.subplots(figsize=(7,3.8))
        for kind,style in [('AG','-'),('ABC','--')]:
            for label,color in [('original3000','#9A6B35'),('calibrated3000','#286C9B')]:
                group=[r for r in reserve if r['kind']==kind and r['label']==label];steps=list(range(100,3001,100));means=[max(1e-8,st.mean(dict(r['history'])[step] for r in group)) for step in steps];ax.plot(steps,means,style,color=color,label=f'{kind} '+('original' if label=='original3000' else 'calibrado'))
        ax.set_yscale('log');ax.set_ylabel('Brecha media (%)');ax.set_xlabel('Evaluaciones acumuladas');ax.legend(fontsize=8);ax.grid(alpha=.25);fig.tight_layout();fig.savefig(OUT/f'convergence_{model}.png',dpi=180);plt.close(fig)
    print('Audited',len(records),'runs;',sum(r['evaluations'] for r in records),'evaluations; maximum cost discrepancy',max_error)
if __name__=='__main__':export()
