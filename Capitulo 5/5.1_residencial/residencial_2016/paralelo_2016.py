"""Reconstrucción horaria A3: generación y simulación separadas.
python residencial_2016/paralelo_2016.py --workers 4 --repeats 1 --out /ruta/salidas
--benchmark compara 1 y 4 procesos, en orden alternado. Semilla fija 1951.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import argparse,json,platform,sys,tempfile,time,multiprocessing as mp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1]; REF=ROOT/'residencial_2016'/'resultados'; MODEL=ROOT/'Capitulo 5'/'residencial'; ORDER=(1,0,3,2,4)
def init(b,m,months,folder,seed):
 global B,M,MONTHS,DIR,SEED,draw_homes,prob,COUNTS,LOWER,UPPER
 B,M,MONTHS,DIR,SEED=b,m,months,Path(folder),seed
 sys.path.insert(0,str(MODEL));os.chdir(MODEL)
 from artefactos import draw_homes,prob,COUNTS,LOWER,UPPER

def generate(i):
 start=time.perf_counter();n=int(COUNTS[i]);rng=np.random.default_rng([SEED,i]);left=n;proposed=0
 out=np.lib.format.open_memmap(DIR/f'R{i+1}.npy',mode='w+',dtype=np.float64,shape=(n,62));draw=screen=select=0.
 while left:
  size=min(40000,max(5000,left*10));a=time.perf_counter();h=draw_homes(i,size,rng,.35).reshape(size,-1);b=time.perf_counter();v=h@M;p=prob(v,i,6);c=time.perf_counter();pick=h[rng.random(size)<p][:left];out[n-left:n-left+len(pick)]=pick;left-=len(pick);proposed+=size;d=time.perf_counter();draw+=b-a;screen+=c-b;select+=d-c
  if proposed>20000000:raise RuntimeError('insuficientes configuraciones')
 del out
 return dict(R=i+1,casos=n,candidatos=proposed,generacion_bruta_s=draw,cribado_energetico_s=screen,aceptacion_s=select,generacion_total_s=time.perf_counter()-start,pid_generacion=os.getpid())
def simulate(i):
 start=time.perf_counter();h=np.load(DIR/f'R{i+1}.npy',mmap_mode='r');monthly=h@M;pk=monthly[:,[0,5]].max(1);assert len(h)==COUNTS[i] and (pk>LOWER[i]).all() and (pk<=UPPER[i]).all() and monthly.min()>=0
 sums=monthly.sum(0);coef=h.sum(0);mid=time.perf_counter();hourly=B@coef;by_month=np.array([hourly[MONTHS==j].sum() for j in range(1,13)]);np.testing.assert_allclose(coef@M,sums,rtol=1e-10);np.testing.assert_allclose(by_month,sums,rtol=1e-10);end=time.perf_counter()
 return i,sums,coef,hourly,dict(R=i+1,simulacion_mensual_s=mid-start,simulacion_horaria_y_control_s=end-mid,simulacion_total_s=end-start,pid_simulacion=os.getpid())
def run(workers,rep,seed=1951,individual_out=None,meteo=None):
 t=time.perf_counter();sys.path.insert(0,str(MODEL));os.chdir(MODEL)
 from artefactos import matrix,month_basis
 cl=pd.read_csv(meteo if meteo is not None else REF/'meteo_2016_reconstruida.csv',index_col=0,parse_dates=True);idx=cl.index;assert len(idx)==8784 and all(idx.year==2016)
 b=matrix(idx,cl[['t','rh']].values,heat=.6,summer=1.,gradient=.012,blend=0,high=False);m=month_basis(idx,b);months=idx.month.to_numpy();prep=time.perf_counter()-t
 with tempfile.TemporaryDirectory(prefix='salta2016_') as folder:
  args=(b,m,months,folder,seed)
  if workers==1:
   a=time.perf_counter();init(*args);startup=time.perf_counter()-a;a=time.perf_counter();g=[generate(i) for i in ORDER];gen=time.perf_counter()-a;a=time.perf_counter();s=[simulate(i) for i in ORDER];sim=time.perf_counter()-a;shutdown=0.
  else:
   method='fork' if 'fork' in mp.get_all_start_methods() else 'spawn';a=time.perf_counter();pool=ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context(method),initializer=init,initargs=args);startup=time.perf_counter()-a
   try:
    a=time.perf_counter();g=list(pool.map(generate,ORDER));gen=time.perf_counter()-a;a=time.perf_counter();s=list(pool.map(simulate,ORDER));sim=time.perf_counter()-a
   finally:
    a=time.perf_counter();pool.shutdown();shutdown=time.perf_counter()-a
  a=time.perf_counter();s.sort(key=lambda r:r[0]);g.sort(key=lambda r:r['R']);sums=np.array([r[1] for r in s]);coef=np.array([r[2] for r in s]);hour=np.stack([r[3] for r in s],axis=1);np.testing.assert_allclose(coef@m,sums,rtol=1e-10);np.testing.assert_allclose(np.stack([hour[months==j].sum(0) for j in range(1,13)],1),sums,rtol=1e-10)
  v=sums.sum(0)/1e6;diff=float(np.max(np.abs(np.stack([hour[months==j].sum(0) for j in range(1,13)],1)-sums)));closure=time.perf_counter()-a
  if individual_out is not None:
   arrays={f'R{i+1}':np.load(Path(folder)/f'R{i+1}.npy',mmap_mode='r')@m for i in range(5)}
   for i,values in enumerate(arrays.values()):np.testing.assert_allclose(values.sum(0),sums[i],rtol=1e-10,atol=1e-8)
   np.savez_compressed(individual_out,**arrays)
   del arrays
 elapsed=time.perf_counter()-t;row=dict(repeticion=rep,procesos=workers,semilla=seed,preparacion_s=prep,inicio_pool_s=startup,generacion_poblacion_s=gen,simulacion_poblacion_s=sim,cierre_s=closure,fin_pool_s=shutdown,total_s=elapsed,max_error_balance_kWh=diff);cats=[dict(repeticion=rep,procesos=workers,semilla=seed,**x,**{k:v for k,v in y[4].items() if k!='R'}) for x,y in zip(g,s)];print(json.dumps(row),flush=True);return row,cats,v,sums,hour,coef
def main():
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=4);p.add_argument('--repeats',type=int,default=5);p.add_argument('--seed',type=int,default=1951);p.add_argument('--vary-seed',action='store_true');p.add_argument('--benchmark',action='store_true');p.add_argument('--meteo',type=Path,default=REF/'meteo_2016_reconstruida.csv');p.add_argument('--guardar-individuales',action='store_true',help='Exportación individual de diagnóstico, fuera de la campaña de tiempos');p.add_argument('--out',type=Path,required=True);args=p.parse_args();out=args.out.resolve();meteo=args.meteo.resolve();out.mkdir(parents=True,exist_ok=True);assert 1<=args.workers<=5 and args.repeats>=1
 if args.guardar_individuales and (args.benchmark or args.repeats!=1):p.error('Exportación individual requiere una sola realización sin benchmark')
 rows=[];cats=[];meta=dict(cpu=platform.processor(),platform=platform.platform(),python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,logical=os.cpu_count(),blas_threads=1)
 for key,fn in [('cpu_model','/proc/cpuinfo'),('cpu_quota','/sys/fs/cgroup/cpu.max'),('memory_limit_bytes','/sys/fs/cgroup/memory.max')]:
  if Path(fn).exists():
   v=Path(fn).read_text();meta[key]=next((x.split(':',1)[1].strip() for x in v.splitlines() if x.startswith('model name')),v.strip()) if key=='cpu_model' else v.strip()
 (out/'entorno.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
 for rep in range(1,args.repeats+1):
  counts=([1,args.workers] if rep%2 else [args.workers,1]) if args.benchmark else [args.workers]
  for w in counts:
   r,c,v,sums,hour,coef=run(w,rep,args.seed+rep-1 if args.vary_seed else args.seed,out/'consumos_individuales_kWh.npz' if args.guardar_individuales else None,meteo);rows.append(r);cats.extend(c);pd.DataFrame(rows).to_csv(out/'tiempos_corridas.csv',index=False);pd.DataFrame(cats).to_csv(out/'tiempos_estratos.csv',index=False);pd.DataFrame(dict(mes=range(1,13),A3_GWh=v)).to_csv(out/f'meses_{rep}_{w}.csv',index=False);pd.DataFrame(sums/1e6,index=range(1,6),columns=range(1,13)).to_csv(out/f'estratos_{rep}_{w}.csv');np.savez_compressed(out/f'horas_{rep}_{w}.npz',hour=hour,coef=coef);pd.DataFrame(dict(mes=range(1,13),A3_GWh=v)).to_csv(out/'serie_reproducida.csv',index=False)
 print('FIN: A3; balances internos verificados.',flush=True)
if __name__=='__main__':main()
