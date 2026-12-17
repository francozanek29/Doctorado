"""Recalcula métricas y verifica la inferencia directamente con los pesos archivados."""
from pathlib import Path
import csv,json,sys,numpy as np
import entrenar as e
P=e.O

def met(y,z):return e.metric(np.asarray(y,float),np.asarray(z,float))
def inference(a,model):
 p=np.array(model['scaler']);w=[np.array(v) for v in model['weights']];b=[np.array(v) for v in model['biases']];return ((np.tanh(e.transform(a,p)@w[0]+b[0])@w[1]+b[1]).ravel()*p[5]+p[4])
def run(path):
 a,quality=e.read_book(path);metrics=[];pred=[];scen=[];trials=[];refines=[];verify=[];monthly=[];scenario=[]
 for m in range(1,13):
  d=P/f'{m:02}'
  for fname,dest in [('metricas',metrics),('predicciones',pred),('escenario_2018',scen),('ensayos_semillas',trials)]:dest.extend(list(csv.DictReader(open(d/(fname+'.csv'),encoding='utf-8-sig'))))
  info=json.loads((d/'refinamiento.json').read_text());refines.append(info);model=json.loads((d/'modelo_evaluacion.json').read_text());final=json.loads((d/'modelo_final.json').read_text());am=a[a[:,1]==m];data=am[am[:,0]<2020];mapping={(int(v[0]),int(v[7])):v for v in data};q=[r for r in pred if int(r['month'])==m];b=np.array([mapping[int(r['year']),int(r['row'])] for r in q]);actual=np.array([float(r['predicted']) for r in q]);err=float(np.max(abs(inference(b,model)-actual)));s=[r for r in scen if int(r['month'])==m];bs=am[am[:,0]==2018];err2=float(np.max(abs(inference(bs,final)-np.array([float(r['predicted']) for r in s]))));assert err<1e-10 and err2<1e-10;verify.append(dict(month=m,max_error_inference=err,max_error_scenario=err2,parameters=sum(np.array(v).size for v in model['weights']+model['biases']),converged_evaluation=model['converged'],converged_final=final['converged']))
  q=[r for r in q if r['split']=='test_2019'];monthly.append({'month':m,'n':len(q),**{k:sum(float(r[k]) for r in q) for k in ['observed','predicted','slot_mean','ridge','mean']}});scenario.append(dict(month=m,n=len(s),sum_raw=sum(float(r['predicted']) for r in s)))
 for fname,rows in [('metricas_completas',metrics),('predicciones_completas',pred),('escenario_2018',scen),('ensayos_semillas',trials),('refinamiento',refines),('balance_2019',monthly),('escenario_mensual',scenario)]:e.save_csv(P/(fname+'.csv'),rows)
 summary={}
 for sp in ['train','validation','test_2019']:
  q=[r for r in pred if r['split']==sp];summary[sp]={k:met([r['observed'] for r in q],[r[k] for r in q]) for k in ['predicted','slot_mean','ridge','mean']}
 summary['monthly_test_2019']={k:met([r['observed'] for r in monthly],[r[k] for r in monthly]) for k in ['predicted','slot_mean','ridge','mean']};summary['annual_test_2019']={k:sum(r[k] for r in monthly) for k in ['observed','predicted','slot_mean','ridge','mean']};summary['scenario_2018_sum_raw']=sum(r['sum_raw'] for r in scenario);summary['n_trials']=len(trials)+len(refines);summary['trials_converged']=sum(r['converged']=='True' for r in trials)+sum(r['converged_1500'] for r in refines);summary['selected_1500']=[r['month'] for r in refines if r['selected_budget']==1500];summary['max_error_inference']=max(r['max_error_inference'] for r in verify);summary['max_error_scenario']=max(r['max_error_scenario'] for r in verify);(P/'resumen.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':
 from threadpoolctl import threadpool_limits
 with threadpool_limits(limits=1):run(Path(sys.argv[1]))
