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
def pilot():
    idx,x=met()
    obs=pd.read_csv('data/edesa_tabla_publicada.csv')['2016'].values
    hs=[draw_homes(i,40000,np.random.default_rng(910+i),.35).reshape(-1,62) for i in range(5)]
    rows=[]
    for high,heat,gradient,blend in product([False,True],[.3,.6,1],[.012,.03,.05],[0,.2]):
        m=month_basis(idx,matrix(idx,x,heat,1,gradient,blend,high))
        vs=[h@m for h in hs]
        for e in [0,1,2,3,4,6,8]:
            ps=[prob(v,i,e) for i,v in enumerate(vs)]
            if not all(p.sum() for p in ps):continue
            sim=sum((p@v)*n/p.sum() for p,v,n in zip(ps,vs,COUNTS))/1e6
            rows.append(dict(high=high,heat=heat,gradient=gradient,blend=blend,e=e,min_n=min(p.sum() for p in ps),**metrics(obs,sim),peak=1+sim.argmax(),**{f'm{i+1}':a for i,a in enumerate(sim)}))
    df=pd.DataFrame(rows)
    df.to_csv('nuevo/seleccion.csv',index=False)
    print(df.nsmallest(5,'rmse_gwh').round(2).to_string(index=False))
    print(df[df.peak==6].nsmallest(5,'rmse_gwh').round(2).to_string(index=False))
if __name__=='__main__':pilot()
