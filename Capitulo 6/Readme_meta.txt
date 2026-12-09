Reproducción de la calibración S1
Requisitos: Python, NumPy, SciPy y Matplotlib. Los valores de entrada están incorporados en los listados.
Ejecutar secuencialmente, en el directorio del paquete, con OPENBLAS_NUM_THREADS=1 y OMP_NUM_THREADS=1:
python meta_experiments.py reference
python meta_experiments.py pilot_AG
python meta_experiments.py pilot_ABC
python meta_experiments.py diagnosis
python meta_experiments.py cal_ABC_LP
python meta_experiments.py cal_AG_LP
python meta_experiments.py eval_AG_LP
python meta_experiments.py eval_ABC_LP
python meta_experiments.py binary_reference
python meta_experiments.py cal_ABC_BIN
python meta_experiments.py cal_AG_BIN
python meta_experiments.py eval_AG_BIN
python meta_experiments.py eval_ABC_BIN
python meta_experiments.py annual
python meta_statistics.py
