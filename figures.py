from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
from docx import Document
import calendar,itertools
P=Path(__file__).parent
months=['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']; h=np.array([calendar.monthrange(2025,m)[1]*24 for m in range(1,13)])
a=pd.read_csv(P/'plants.csv'); d=pd.read_csv(P.parent/'reconstruccion/demanda.csv').energy.to_numpy(); st=pd.read_csv(P/'stats.csv'); pr=pd.read_csv(P/'profiles.csv'); sw=pd.read_csv(P/'sweep.csv'); su=pd.read_csv(P/'summary.csv'); r=pd.read_csv(P/'runs.csv'); cv=pd.read_csv(P/'curves.csv'); obs=pd.read_csv(P/'observed.csv'); al=pd.read_csv(P/'alloc.csv'); se=pd.read_csv(P/'sensitivity.csv'); o=pd.read_csv(P/'observed_results.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.20,'axes.axisbelow':True})
blue='#234D65'; green='#507C59'; gray='#8B9498'; orange='#AD7044'; colors=[blue,green,orange,gray]
def save(name):plt.tight_layout();plt.savefig(P/(name+'.png'),bbox_inches='tight',dpi=180,facecolor='white');plt.close()
fig,ax=plt.subplots(figsize=(7.2,3.5));ax.plot(months,d/1000,'o-',label='Tabla 37 original',color=blue);ax.plot(months,st.aggregate_energy/1000,'s--',label='Excel: si energía por intervalo',color=green);ax.plot(months,st.aggregate_power/1000,'^--',label='Excel: si potencia media',color=orange);ax.set_ylabel('Energía mensual (GWh)');ax.legend(frameon=False,fontsize=8);save('demand')
fig,ax=plt.subplots(figsize=(7.2,3.3));
for m,col in zip([1,7,10],colors):
 g=pr[pr.month==m];ax.plot(g.hour,g['mean'],marker='o',ms=3,label=months[m-1],color=col)
ax.set(xlabel='Hora civil del registro',ylabel='Consumo esperado (unidad original)',xticks=np.arange(0,24,3));ax.legend(frameon=False);save('profile')
fig,ax=plt.subplots(figsize=(7.2,4.0));gg=obs.sort_values('fc_pct');ax.barh(gg.component,gg.fc_pct,color=blue);ax.set_xlabel('Factor de carga mensual publicado (%)');ax.set_xlim(0,30);save('observed')
fig,ax=plt.subplots(figsize=(7.2,3.4));xx=a.sort_values('cost');ax.bar([f'F{i}' for i in xx.id],xx.cost,color=[blue if v<164.8 else orange for v in xx.cost]);ax.axhline(164.8,ls='--',color='black',lw=1,label='F19: 164,80 USD/MWh');ax.tick_params(axis='x',rotation=60);ax.set_ylabel('Costo de referencia (USD/MWh)');ax.legend(frameon=False,fontsize=8);save('costs')
fig,ax=plt.subplots(figsize=(7.2,3.4));mat=sw.groupby(['factor','target']).feasible.sum().unstack().to_numpy().T;im=ax.imshow(mat,cmap='YlGnBu',vmin=0,vmax=12,aspect='auto');ax.set_xticks(range(6),['0','0,10','0,25','0,50','0,75','1']);ax.set_yticks(range(4),['0%','30%','50%','70%']);ax.set(xlabel='Fracción nominal de disponibilidad (escenario)',ylabel='Meta renovable mensual');
for i,j in itertools.product(range(4),range(6)):ax.text(j,i,str(int(mat[i,j])),ha='center',va='center',color='white' if mat[i,j]>8 else 'black')
fig.colorbar(im,ax=ax,label='Meses factibles');save('feasibility')
fig,ax=plt.subplots(figsize=(7.2,3.5));base=sw[sw.target==0].groupby('factor').agg(cost=('cost','sum'),conv=('conventional','sum'));ax.plot(base.index,base.cost/1e6,'o-',color=blue);ax.set(xlabel='Fracción nominal de disponibilidad (escenario)',ylabel='Costo anual de referencia (millones USD)');save('annual_cost')
fig,ax=plt.subplots(figsize=(7.2,3.5));g=al[al.model=='S1_LP'].pivot(index='month',columns='source',values='energy');ax.stackplot(months,g.loc[:,1:15].sum(axis=1)/1000,g[16]/1000,g.loc[:,17:18].sum(axis=1)/1000,g[19]/1000,labels=['Solar','Eólica','Biomasa','Convencional'],colors=[blue,green,orange,gray]);ax.set_ylabel('Energía asignada (GWh)');ax.legend(frameon=False,loc='upper center',ncol=2,fontsize=8);save('annual_mix')
for model,fn in [('LP','gap_lp'),('BIN','gap_bin')]:
 fig,ax=plt.subplots(figsize=(7.2,3.3));dat=[r[(r.model==model)&(r.algorithm==k)].gap.to_numpy() for k in ['AG','ABC']];b=ax.boxplot(dat,labels=['AG','ABC'],patch_artist=True,showfliers=True);[patch.set_facecolor(col) for patch,col in zip(b['boxes'],[blue,green])];ax.set_ylabel('Brecha frente al óptimo (%)');save(fn)
for model,fn in [('LP','conv_lp'),('BIN','conv_bin')]:
 fig,ax=plt.subplots(figsize=(7.2,3.4));grid=np.arange(20,601,20)
 for k,col in zip(['AG','ABC'],[blue,green]):
  gg=[]
  for _,g in cv[(cv.model==model)&(cv.algorithm==k)].groupby(['month','seed']):
   g=g.sort_values('evaluations');ix=np.searchsorted(g.evaluations,grid,side='right')-1;gg.append(g.gap.to_numpy()[np.maximum(0,ix)])
  ar=np.array(gg);med=np.median(ar,axis=0);q1,q3=np.quantile(ar,[.25,.75],axis=0);ax.plot(grid,med,label=k,color=col);ax.fill_between(grid,q1,q3,color=col,alpha=.16)
 ax.set(xlabel='Evaluaciones acumuladas de la función objetivo',ylabel='Brecha respecto del óptimo (%)');ax.legend(frameon=False);save(fn)
fig,ax=plt.subplots(figsize=(7.2,3.3));g=su[su.model=='BIN'];ax.bar(months,100*(g.cost-g.relax)/g.relax,color=blue);ax.set_ylabel('Brecha de integralidad (%)');save('integrality')
fig,ax=plt.subplots(figsize=(7.2,3.5));g=o[o.feasible];ax.plot(g.target*100,g.cost/1e6,'o-',color=blue);ax.set(xlabel='Meta renovable mínima (%)',ylabel='Costo de escenario (millones USD)');ax.set_xticks([0,10,20,30,40,50,60,70]);ax.axvspan(40,70,color=gray,alpha=.17,label='Metas ensayadas infactibles');ax.legend(frameon=False,fontsize=8);save('obs_tradeoff')
fig,ax=plt.subplots(figsize=(7.2,3.5));g=al[al.model=='OBS_0.0'];ax.bar([f'F{i}' for i in g.source],g.energy/1000,color=[blue]*18+[gray]);ax.tick_params(axis='x',rotation=60);ax.set_ylabel('Energía asignada (GWh)');save('obs_mix')
# sensitivity annual table and figure
sens=se.groupby(['demand_scale','factor','cost_scale'],as_index=False).agg(cost=('cost','sum'),conventional=('conventional','sum'));sens.to_csv(P/'annual_sensitivity.csv',index=False)
fig,ax=plt.subplots(figsize=(7.2,3.5));
for ds,col in zip([.8,1,1.2],colors):
 g=sens[(sens.demand_scale==ds)&(sens.cost_scale==1)];ax.plot(g.factor,g.cost/1e6,'o-',label=f'Demanda × {ds:g}',color=col)
ax.set(xlabel='Fracción nominal de disponibilidad',ylabel='Costo anual de escenario (millones USD)');ax.legend(frameon=False,fontsize=8);save('sensitivity')
# old thesis audit; percentages are percentage points, not exact underlying vectors.
doc=Document(P.parent/'Tesis Franco Zanek-Version0.docx'); audit=[]; old=[]
for m,tab in enumerate(doc.tables[35:47],1):
 for row in tab.rows[1:]:
  v=[float(x.text.strip().replace('%','').replace(',','.')) for x in row.cells[1:]];k=row.cells[0].text.strip();energy=np.array(v[:18])*d[m-1]/100;fc=energy/(a.power.to_numpy()*h[m-1]);audit.append([m,k,sum(v),int((fc>1).sum()),fc.max(),int(fc.argmax()+1)]);old.append([m,k,*v])
pd.DataFrame(audit,columns='month algorithm sum over max_fc max_source'.split()).to_csv(P/'audit.csv',index=False);pd.DataFrame(old,columns=['month','algorithm']+[f'F{i}' for i in range(1,20)]).to_csv(P/'old_percent.csv',index=False)
# per month comparisons, multiplicity Holm, probability of AG lower gap by Mann-Whitney U.
statrows=[]
for model in ['LP','BIN']:
 tmp=[]
 for m in range(1,13):
  x=r[(r.model==model)&(r.month==m)&(r.algorithm=='AG')].gap; y=r[(r.model==model)&(r.month==m)&(r.algorithm=='ABC')].gap
  u,pv=mannwhitneyu(x,y,alternative='two-sided');tmp.append([model,m,u,pv,1-u/(len(x)*len(y))])
 pvals=np.array([t[3] for t in tmp]);order=np.argsort(pvals);adj=np.empty(12);adj[order]=np.minimum(1,np.maximum.accumulate(pvals[order]*np.arange(12,0,-1)))
 for i,t in enumerate(tmp):statrows.append(t+[adj[i]])
pd.DataFrame(statrows,columns='model month u p probability_ag_lower holm'.split()).to_csv(P/'tests.csv',index=False)
print('charts done')
