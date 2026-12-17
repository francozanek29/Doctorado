from ensayo import *
from itertools import product
# Potencias efectivas por unidad, kW. Refrigeración incluye ciclo.
def ratio(high):
    ref=KW.copy()
    ref[22:26]*=CONFIG.parametro.values[22:26]
    w=np.array([36,60,20,22,5,222,40,20,155,110,90,100,1800,640,1125,2000,1500,1613,1500,1500,1500,90,35,75,90,113,175,80,900,950,380],float)
    if high:w[[0,1,3,8,9,10,17,26]]=[58,100,55,175,155,180,2153,875]
    return w/1000/ref
def loadmat(idx,x,heat=.4,cool=1,high=True,season=.5,gradient=.025):
    b=basis(idx,x).reshape(len(x),2,31).sum(1)
    t,rh=x.T
    b[:,KINDS=='refrigerador']=np.clip(1+gradient*(t[:,None]-20),.45,1.5)
    b[:,KINDS=='calor']=heat*np.clip((18-t[:,None])/12,0,1)/12
    b[:,KINDS=='frio']=cool*np.clip((t[:,None]+.035*np.maximum(0,rh[:,None]-70)-23)/5,0,1)/12
    b[:,KINDS=='ventilador']=np.clip((t[:,None]-23)/5,0,1)/12
    winter=.5+.5*season*np.cos(2*np.pi*(idx.dayofyear.values-182)/365)
    return np.hstack([b*(1-winter[:,None]),b*winter[:,None]])*np.tile(ratio(high),2)
