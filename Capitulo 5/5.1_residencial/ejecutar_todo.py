"""Campaña de A3 a partir de los datos de entrada. No depende de resultados previos."""
import argparse,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--pares',type=int,default=3);p.add_argument('--semillas',type=int,default=10);p.add_argument('--workers',type=int,default=4);a=p.parse_args();out=a.out.resolve()
 if out.exists() and any(out.iterdir()):p.error('Seleccione una carpeta de salida nueva o vacía')
 if a.pares<2 or a.semillas<2 or a.workers!=4:p.error('El protocolo publicado usa 4 procesos, al menos 2 pares y 2 semillas')
 out.mkdir(parents=True,exist_ok=True);r=ROOT/'residencial_2016';met=out/'meteo'/'meteo_2016_reconstruida.csv'
 def run(script,*args,log):
  with (out/log).open('w',encoding='utf-8') as fh:subprocess.run([sys.executable,str(r/script),*map(str,args)],cwd=ROOT,stdout=fh,stderr=subprocess.STDOUT,check=True)
 run('reconstruir_meteorologia.py',ROOT,out/'meteo',log='meteo.log')
 run('paralelo_2016.py','--workers',4,'--repeats',a.pares,'--benchmark','--seed',1951,'--meteo',met,'--out',out/'benchmark',log='benchmark.log')
 run('paralelo_2016.py','--workers',4,'--repeats',a.semillas-1,'--vary-seed','--seed',1952,'--meteo',met,'--out',out/'semillas',log='semillas.log')
 run('analizar.py','--meteo',met,'--benchmark',out/'benchmark','--semillas',out/'semillas','--out',out/'analisis',log='analisis.log')
 run('diagnosticos.py','--meteo',met,'--benchmark',out/'benchmark','--semillas',out/'semillas','--analisis',out/'analisis',log='diagnosticos.log')
 run('paralelo_2016.py','--workers',4,'--repeats',1,'--seed',1951,'--guardar-individuales','--meteo',met,'--out',out/'individual',log='individual.log')
 run('individuales.py','--individual',out/'individual/consumos_individuales_kWh.npz','--benchmark',out/'benchmark','--out',out/'analisis',log='controles_individuales.log')
 print('Campaña completada:',out)
if __name__=='__main__':main()
