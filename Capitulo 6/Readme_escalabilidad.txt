Evaluación de la dimensión y las alternativas contractuales en S1
Se requiere Python 3, NumPy, SciPy (milp/HiGHS) y Matplotlib. Las entradas se encuentran en meta_experiments.py. Las configuraciones binarias seleccionadas se incluyen en A2.22 como meta_results/cal_AG_True.json y cal_ABC_True.json.
Para auditar los resultados ya guardados sin repetir los ensayos:
  python scale_statistics.py
Para repetir la campaña, conservar una copia de scale_results y eliminar esa carpeta antes de ejecutar. Ejecutar cada línea solo después de que termine la anterior:
  python scalability.py verify
  python scalability.py 36 .35 0 5
  python scalability.py 72 .35 0 5
  python scalability.py 144 .35 0 5
  python scalability.py 288 .35 0 5
  python scalability.py 576 .35 0 5
  python scalability.py 1152 .35 0 5
  python scalability.py 144 .35 1 5
  python scalability.py 144 .30 0 5
  python scalability.py 144 .40 0 5
  python scalability.py 144 .50 0 5
  python scalability.py 72 .35 0 10
  python scalability.py 72 .35 0 30
  python scalability.py 1152 .35 0 10
  python scalability.py 1152 .35 0 30
  python scale_statistics.py
