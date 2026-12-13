from motor import *
def met(y=2016):
    a=pd.read_csv(f'out/meteo{y}.csv',index_col=0,parse_dates=True)
    return a.index,a[['t','rh']].values
def profiles(index,x,mode=1,dt=0):
    b=basis(index,x,temperature_delta=dt)
    if mode:
        t=x[:,0]+dt
        rh=x[:,1]
        for k,a in [('frio',t+.035*np.maximum(rh-70,0)>30),('calor',t<18),('ventilador',t>26)]:
            # Oportunidad de uso durante horas habilitadas. Hasta 1/12 por hora.
            for j in np.where(np.tile(KINDS,2)==k)[0]:
                b[:,j]=(b[:,j]>0)*a/12
    return b
def check():
    df=pd.read_csv('out/clima.csv')
    assert df[df.ruido==3].pasa.sum()==42
    validate_inputs()
    np.testing.assert_array_equal(COUNTS,[int(r[2]) for r in json.load(open('data/73.json'))[1:-1]])
    np.testing.assert_allclose(pd.read_csv('data/edesa_tabla_publicada.csv').values[:,1:],np.array(json.load(open('data/74.json'))[1:])[:,1:].astype(float))
if __name__=='__main__':
    check()
    idx,x=met()
    rows=[]
    for rho in [0,.35,.7]:
        for c in range(5):
            h=draw_homes(c,50000,np.random.default_rng(350+c),rho).reshape(-1,62)
            for mode in [0,1]:
                m=h@month_basis(idx,profiles(idx,x,mode))
                peak=m[:,[0,5]].max(1)
                valid=(peak>LOWER[c])&(peak<=UPPER[c])
                rows.append([rho,c+1,mode,valid.sum(),peak.max(),m[valid].sum()/max(1,valid.sum()),m.sum()/len(h)])
    df=pd.DataFrame(rows,columns=['rho','R','termico','aceptadas_50000','maximo','kwh_aceptadas','kwh_todas'])
    df.to_csv('out/piloto.csv',index=False)
    print(df[df.termico==1].round(2))
