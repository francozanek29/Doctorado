from piloto3 import *
def matrix(idx,x,heat=.6,summer=1.,gradient=.025,blend=.1,high=False,dt=0):
    z=x.copy();z[:,0]+=dt
    b=loadmat(idx,z,heat,summer,high,0,gradient)
    winter=np.cos(2*np.pi*(idx.dayofyear.values-182)/365)
    b=b.reshape(-1,2,31)
    seasonal=np.where(np.isin(KINDS,['calor','frio','ventilador']),1.,blend)
    b*=1+winter[:,None,None]*np.array([-1.,1.])[None,:,None]*seasonal[None,None,:]
    return b.reshape(-1,62)
def prob(v,i,exponent):
    peak=v[:,[0,5]].max(1)
    ok=(peak>max(0,LOWER[i]))&(peak<=UPPER[i])
    if i==4:return ok.astype(float)
    # La media de enero y junio evita favorecer configuraciones con un único mes extremo.
    return ok*np.minimum(v[:,[0,5]].mean(1)/UPPER[i],1)**exponent
