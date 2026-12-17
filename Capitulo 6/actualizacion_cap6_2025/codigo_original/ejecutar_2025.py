"""Ejecuta los módulos de optimización suministrados con un escenario neuronal distinto de la prueba 2019.
No altera el código original. S1 utiliza la hipótesis dimensional MWh/intervalo; S5 conserva su ancla documental.
Uso: python recalcular_con_RNA.py ../RNA_5.2_5.3/resultados
"""
from pathlib import Path
import csv,json,sys,numpy as np
import close_calc as cc, basic, hourly as hr, s5_capital as s5, meta_experiments as me
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent;out=P.parent/'resultados';out.mkdir(exist_ok=True)
def write(name,v):(out/(name+'.json')).write_text(json.dumps(v,indent=2,default=lambda v:v.tolist() if hasattr(v,'tolist') else float(v)))
def main():
 src=Path(sys.argv[1]);rows=list(csv.DictReader(open(src/'escenario_mensual.csv',encoding='utf-8-sig')));d=np.array([float(r['sum_raw']) for r in rows]);assert len(d)==12 and np.all(d>0)
 sc=list(csv.DictReader(open(src/'escenario_cuartohorario_2025.csv',encoding='utf-8-sig')));profiles=np.array([[np.mean([float(r['predicted']) for r in sc if int(r['month'])==m and int(r['slot'])//4==h]) for h in range(24)] for m in range(1,13)])
 assert np.isfinite(profiles).all(); original=cc.demand.copy();cc.demand=d.copy();basic.DEMAND=d.tolist();hr.DEMAND=d.copy();hr.PROFILES=profiles.tolist()
 s5.S1=d.copy();s5.FACTOR=s5.ANCHOR/d.sum();s5.DEMAND=d*s5.FACTOR;s5.OUT=out
 with (out/'entrada_mensual.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Mes','Intervalos','S1 hipotético MWh (si dato es MWh/intervalo)','S1 alternativo MWh (si dato es MW medio)','Fracción anual','S5 con ancla departamental MWh','S1 anterior MWh']);w.writerows([[i+1,rows[i]['n'],d[i],d[i]/4,d[i]/d.sum(),s5.DEMAND[i],original[i]] for i in range(12)])
 # Core S1 and exact sensitivity, original modules and independent LP check.
 m,a=basic.solve();write('S1_base',{'months':m,'annual':a});write('S1_sensibilidad',{'demanda':basic.demand_cases(),'precios':basic.price_cases(),'disponibilidad':basic.availability_cases(),'combustible':basic.fuel_cases()});write('S1_carteras',{k:cc.solve(u,c) for k,(u,c) in {'A':(cc.base,cc.cost),'B':(cc.season,cc.cost),'C':(cc.base,s5.NOMINAL_AWARDS),'D':(cc.season,cc.awards)}.items()});
 for i,mm in enumerate(m):assert abs(me.exact_lp(float(d[i]),cc.base[i].tolist())-mm['cost'])<1e-5
 # S2 preserves the documented scale but uses new temporal fractions (not new measurement).
 old_s2=np.array([105413.77,92339.23,99747.95,89508.02,99274.09,102835.84,99110.69,94721.86,90413.86,94795.28,92503.71,97736.75]);s2=old_s2.sum()*d/d.sum();res=[]
 for month,dm in enumerate(s2):
  u=cc.base[month];v=(cc.cost[:18]-cc.cost[-1])*u
  for q in np.arange(11)/10:
   z=milp(v,integrality=np.ones(18),bounds=Bounds(0,1),constraints=LinearConstraint(u,q*dm,dm),options={'mip_rel_gap':0});l=linprog(v,A_ub=[u,-u],b_ub=[dm,-q*dm],bounds=(0,1),method='highs');res.append(dict(month=month+1,q=q,demand=dm,lp_status=l.status,milp_status=z.status,lp_cost=float(l.fun+cc.cost[-1]*dm) if l.success else None,milp_cost=float(z.fun+cc.cost[-1]*dm) if z.success else None,mip_gap=float(z.mip_gap) if z.success else None))
 write('S2_exacto_sensibilidad',res);print('S1 y S2',a,len(res),flush=True)
 # S4 normalized independent from A3; anchors documented in manuscript.
 s4=440710.117*d/d.sum();hr.DEMAND=s4;rr=[]
 for i in range(12):r,_=hr.evaluate(i,'base');rr.append(r)
 write('S4_2017',{'monthly':hr.annual(rr,'monthly'),'hourly':hr.annual(rr,'hourly'),'months':rr});print('S4 listo',flush=True)
 s5.monthly();s5.hourly();s5.fuel()
 refs=[]
 for i,dm in enumerate(s5.DEMAND):
  u=cc.base[i].tolist();lp=me.exact_lp(float(dm),u);z,seconds,gap,bound=me.exact_bin(float(dm),u);assert abs(lp-me.merit(float(dm),u))<1e-5 and z>=lp-1e-5 and gap<=1e-9;refs.append(dict(month=i+1,lp=lp,milp=z,mip_gap=gap,bound=bound,indivisibility=100*(z-lp)/lp))
 write('S5_referencias_exactas',refs)
 print('S5 listo',flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):main()
