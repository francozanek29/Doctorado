"""Acceso a las funciones y parámetros del motor A3."""
from motor import *
def met(y=2016):
    if y != 2016: raise ValueError("A3 se limita a 2016")
    a=pd.read_csv(ROOT.parents[1]/"residencial_2016"/"resultados"/"meteo_2016_reconstruida.csv",index_col=0,parse_dates=True)
    return a.index,a[["t","rh"]].values
def check():
    validate_inputs()
if __name__=="__main__": check()
