"""Capital planning scenario; run sequentially: monthly, hourly, fuel, algorithms, figures.
Dependencies: numpy, scipy, matplotlib; original annex modules close_calc,
hourly, temporal_inputs and meta_experiments. Inputs are in these listings.
No external datasets. Outputs: JSON, CSV and PNG in s5_results.
"""
import sys, json, csv, time
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
import close_calc as cc
import hourly as hr
import meta_experiments as me
 
OUT=Path(__file__).resolve().parent/'s5_results'
OUT.mkdir(exist_ok=True)
ANCHOR=849422.332
S1=cc.demand.copy()
FACTOR=ANCHOR/S1.sum()
DEMAND=S1*FACTOR
assert np.all(DEMAND>0) and abs(DEMAND.sum()-ANCHOR)<1e-7
assert np.allclose(DEMAND/ANCHOR,S1/S1.sum(),rtol=0,atol=1e-15)
WEIGHTED_WIND=(99.8*67.19+95*56.67+100*46.67)/294.8
NOMINAL_AWARDS=cc.awards.copy(); NOMINAL_AWARDS[15]=WEIGHTED_WIND
CORRECTED=cc.cost.copy(); CORRECTED[10]=60+8.82; CORRECTED[15]=WEIGHTED_WIND+8.82
 
# A–D reproduce the documented A2.34 definitions with the new demand.
# A and B retain the original experimental coefficients; C/D use award proxies.
def cases():
    result={'A':(cc.base,cc.cost),'B':(cc.season,cc.cost),
            'C':(cc.base,NOMINAL_AWARDS),'D':(cc.season,cc.awards),
            'E':(cc.potential,CORRECTED)}
    for name,indices in [('B11',[10]),('B16',[15]),('B11+16',[10,15])]:
        prices=cc.cost.copy(); prices[indices]=CORRECTED[indices]
        result[name]=(cc.base,prices)
    for price in [40,50,60,70,100,155.98]:
        prices=cc.awards.copy();prices[-1]=price
        result[f'F19={price}']=(cc.season,prices)
    for delta in [-.01,.01]:
        u=cc.season.copy();u[:,:15]=cc.hours[:,None]*(cc.solar[:,None]+delta)*cc.eligible[None,:15]
        result[f'PV{delta:+.2f}']=(u,cc.awards)
    for f in [.174,.2506,.39]:
        u=cc.season.copy();u[:,15]=cc.hours*cc.eligible[15]*f
        result[f'Wind{f}']=(u,cc.awards)
    return result
 
def write_json(name,data):
    (OUT/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf-8')
 
def read_json(name):
    return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))
 
def write_csv(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf-8') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 
def check(d,u,x,c):
    assert np.all(x>=-1e-7) and np.all(x[:,:18]<=u+1e-7)
    assert np.max(abs(x.sum(axis=1)-d))<1e-7
    assert np.all(u>=0)
    assert np.all(np.isfinite(x@c))
 
def monthly():
    reports={};rows=[]
    for name,(u,c) in cases().items():
        start=time.perf_counter();x=hr.dispatch(DEMAND,u,c);merit_seconds=time.perf_counter()-start
        check(DEMAND,u,x,c)
        start=time.perf_counter();lp_values=[]
        for m in range(12):
            lp=linprog(c,A_eq=np.ones((1,19)),b_eq=[DEMAND[m]],
                bounds=[(0,v) for v in u[m]]+[(0,DEMAND[m])],method='highs')
            assert lp.success
            check(DEMAND[m:m+1],u[m:m+1],lp.x[None,:],c)
            assert abs(lp.fun-x[m]@c)<1e-5
            lp_values.append(float(lp.fun))
        lp_seconds=time.perf_counter()-start
        report=hr.metrics(DEMAND,u,x,c)
        report.update(merit_seconds=merit_seconds,lp_seconds=lp_seconds,
                      lp_cost=sum(lp_values),prices=c.tolist(),u=u.tolist(),x=x.tolist())
        report['months']=[hr.metrics(DEMAND[m:m+1],u[m:m+1],x[m:m+1],c) for m in range(12)]
        reports[name]=report
        for m in range(12):
            row={'scenario':name,'month':m+1,**report['months'][m]}
            row.update({f'U_F{i+1}':float(v) for i,v in enumerate(u[m])})
            row.update({f'x_F{i+1}':float(v) for i,v in enumerate(x[m])})
            rows.append(row)
        # Uniform transport cancels in the relative savings at fixed demand.
        tx=hr.dispatch(DEMAND,u,c+8.82)
        assert np.allclose(tx,x,rtol=0,atol=1e-7)
        assert abs((tx@(c+8.82)).sum()-(x@c).sum()-8.82*ANCHOR)<1e-6
    write_json('monthly',reports);write_csv('monthly',rows)
    print('MONTHLY',len(reports),'scenarios',len(rows),'LP instances',flush=True)
 
def hourly():
    reports={};monthly_reports=read_json('monthly')
    hr.DEMAND=DEMAND
    for name,(u,c) in cases().items():
        power=cc.eligible if np.all(u[:,16:]==0) else cc.power
        hr.POWER=power;hr.COST=c.copy()
        records=[];allocations=[];data=[];availability_all=[];demand_all=[]
        for m,h in enumerate(cc.hours):
            # All sources of a technology use the common synthetic shape.
            factors=np.divide(u[m],power*h,out=np.zeros(18),where=power>0)
            solar_fc=factors[np.flatnonzero(power[:15]>0)[0]]
            assert np.allclose(factors[:15][power[:15]>0],solar_fc)
            config={'solar':float(solar_fc),'wind':float(factors[15]),'biomass':float(factors[16])}
            d,a,price,daylight=hr.profiles(m,config)
            assert np.allclose(a.sum(axis=0),u[m],rtol=0,atol=1e-6)
            assert np.all(a[~daylight,:15]==0) and np.all(a<=power+1e-7)
            x=hr.dispatch(d,a,price);check(d,a,x,c)
            record=hr.metrics(d,a,x,c)
            record.update(night_conventional=float(x[~daylight,18].sum()),
                          night_demand=float(d[~daylight].sum()))
            records.append(record);allocations.append(x.sum(axis=0).tolist())
            data.extend([[m+1,t//24+1,t%24,int(daylight[t]),float(d[t]),*a[t],*x[t],float(x[t]@c)] for t in range(len(d))])
            availability_all.append(a);demand_all.append(d)
        assert len(data)==8760
        d=np.concatenate(demand_all);a=np.concatenate(availability_all)
        x=hr.dispatch(d,a,c);check(d,a,x,c)
        total=hr.metrics(d,a,x,c)
        assert abs(total['demand']-ANCHOR)<1e-6
        assert total['cost']>=monthly_reports[name]['cost']-1e-5
        total.update(night_conventional=sum(r['night_conventional'] for r in records),
                     night_demand=sum(r['night_demand'] for r in records),months=records,x=allocations)
        reports[name]=total
        if name in ('A','B','C','D'):
            header=['month','day','hour','daylight','demand_mwh']+[f'U_F{i}' for i in range(1,19)]+[f'x_F{i}' for i in range(1,20)]+['cost_usd']
            with (OUT/f'hourly_{name}.csv').open('w',newline='') as file:
                writer=csv.writer(file);writer.writerow(header);writer.writerows(data)
    write_json('hourly',reports)
    print('HOURLY',len(reports),'scenarios',8760*len(reports),'intervals',flush=True)
 
def fuel():
    reports={};rows=[]
    for resolution in ('monthly','hourly'):
        for name,r in read_json(resolution).items():
            values=hr.fuel(r['renewable']);values['grid_comparison']=.29*(r['solar']+r['wind'])
            reports[resolution+'_'+name]=values
            for technology in ('gas','diesel'):
                for v in values[technology]:rows.append({'resolution':resolution,'scenario':name,'fuel':technology,'displaced_mwh':r['renewable'],**v})
    write_json('fuel',reports);write_csv('fuel',rows)
    print('FUEL',len(rows),'equivalences',flush=True)
 
def algorithms():
    # Reuse calibrated settings exactly, with original prices and 25% availability.
    # One continuous and one binary reference per month; stochastic checks January/July.
    settings={('LP','AG'):{'population':10,'budget':3000,'mutation':.05},
              ('LP','ABC'):{'population':10,'budget':3000,'limit':20,'pressure':4,'components':3},
              ('BIN','AG'):{'population':10,'budget':3000,'mutation':.05,'tournament':2},
              ('BIN','ABC'):{'population':10,'budget':3000,'limit':10}}
    refs=[];records=[]
    for m in range(12):
        d=float(DEMAND[m]);u=cc.base[m].tolist()
        start=time.perf_counter();lp=me.merit(d,u);merit_time=time.perf_counter()-start
        start=time.perf_counter();lp2=me.exact_lp(d,u);lp_time=time.perf_counter()-start
        assert abs(lp-lp2)<1e-5
        z,seconds,gap,bound=me.exact_bin(d,u)
        assert z>=lp-1e-5 and gap<=1e-9 and abs(z-bound)<1e-4
        refs.append(dict(month=m+1,lp=lp,merit_seconds=merit_time,lp_seconds=lp_time,
                         milp=z,milp_seconds=seconds,mip_gap=gap,bound=bound,
                         indivisibility=100*(z-lp)/lp))
    for model in ('LP','BIN'):
        for kind in ('AG','ABC'):
            config={**me.BASE,**settings[model,kind]}
            for m in (0,6):
                d=float(DEMAND[m]);u=cc.base[m].tolist();reference=refs[m]['milp' if model=='BIN' else 'lp']
                for seed in range(81000,81005):
                    r=me.run(kind,d,u,seed,config,reference,model=='BIN')
                    r.update(model=model,kind=kind,month=m+1,reference=reference,config=config)
                    records.append(r)
    write_json('algorithms',dict(references=refs,records=records))
    rows=[]
    for model in ('LP','BIN'):
        for kind in ('AG','ABC'):
            for m in (1,7):
                subset=[r for r in records if r['model']==model and r['kind']==kind and r['month']==m]
                rows.append({'model':model,'kind':kind,'month':m,**me.summary(subset)})
    write_json('algorithm_summary',rows);write_csv('algorithm_summary',rows)
    print('ALGORITHMS',len(refs),'MILP refs;',len(records),'runs',flush=True)
 
def figures():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    m=read_json('monthly');h=read_json('hourly');a=read_json('algorithms')
    months=np.arange(1,13)
    fig,ax=plt.subplots(figsize=(8,4.1))
    ax.plot(months,S1/1000,'o--',label='S1 (original)')
    ax.plot(months,DEMAND/1000,'o-',label='S5-Capital (calibrada)')
    ax.set(xlabel='Mes',ylabel='Demanda (GWh)',xticks=months);ax.legend();ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(OUT/'demand.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.1));labels=['A','B','C','D'];x=np.arange(4)
    ax.bar(x-.18,[m[k]['share'] for k in labels],.36,label='Mensual')
    ax.bar(x+.18,[h[k]['share'] for k in labels],.36,label='Horaria')
    ax.set(xticks=x,xticklabels=labels,ylabel='Participación renovable (%)',ylim=(0,105));ax.legend();ax.grid(axis='y',alpha=.2)
    fig.tight_layout();fig.savefig(OUT/'share.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.1));prices=[40,50,60,70,100,155.98]
    ax.plot(prices,[m[f'F19={p}']['savings']/1e6 for p in prices],'o-',label='Mensual')
    ax.plot(prices,[h[f'F19={p}']['savings']/1e6 for p in prices],'s-',label='Horaria')
    ax.set(xlabel='F19 (USD/MWh)',ylabel='Ahorro potencial (M USD)');ax.legend();ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(OUT/'price.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.1))
    for kind in ('AG','ABC'):
        rows=[r for r in a['records'] if r['model']=='BIN' and r['kind']==kind and r['month']==1]
        grid=np.array([v[0] for v in rows[0]['history']]);gaps=np.array([[v[1] for v in r['history']] for r in rows]);ax.plot(grid,np.median(gaps,axis=0),label=kind)
    ax.set(xlabel='Evaluaciones',ylabel='Brecha mediana (%)');ax.legend();ax.grid(alpha=.2)
    fig.tight_layout();fig.savefig(OUT/'convergence.png',dpi=180);plt.close(fig)
 
if __name__=='__main__':
    {'monthly':monthly,'hourly':hourly,'fuel':fuel,'algorithms':algorithms,'figures':figures}[sys.argv[1]]()
