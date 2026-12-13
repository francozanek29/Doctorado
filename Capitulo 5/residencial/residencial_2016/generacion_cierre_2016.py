"""Entrada compatible con la edición previa, ahora con cuatro procesos por defecto.
Uso anterior: python residencial_2016/generacion_cierre_2016.py . /ruta/salidas 1951
Uso recomendado: python residencial_2016/paralelo_2016.py --workers 4 --repeats 1 --out /ruta/salidas
"""
import argparse,sys,subprocess
from pathlib import Path
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('raiz',type=Path);p.add_argument('salida',type=Path);p.add_argument('semilla',type=int,nargs='?',default=1951);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
 root=Path(__file__).resolve().parents[1]
 if a.raiz.resolve()!=root:p.error('La raíz debe ser la carpeta de este paquete')
 if a.semilla!=1951:p.error('Esta edición reproduce la semilla archivada 1951')
 subprocess.run([sys.executable,str(Path(__file__).with_name('paralelo_2016.py')),'--workers',str(a.workers),'--repeats','1','--out',str(a.salida.resolve())],check=True)
