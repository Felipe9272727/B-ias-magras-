import sys,numpy as np
z=np.load(sys.argv[1]); s=z['serie_pinca']; q=float(z['qps']); Q=['olhoE','olhoD','mero','canela','dedo','mero2','canela2','dedo2','casco','teto','chao']
for l in (0,1):
    print('ED'[l]); ruim=(s[:,l,0]>1.)|(s[:,l,1]>.8)
    b=np.flatnonzero(np.diff(np.r_[0,ruim.astype(int),0]))
    for a,c in zip(b[::2],b[1::2]):
        x=s[a:c,l]; n=x[:,1].argmax(); w={Q[int(v)]:round(float(x[x[:,2]==v,1].max()),1) for v in set(x[:,2]) if v>=0}
        print('  %.2f-%.2f erro %.1f (em %.2f) entra %s torto %s'%(a/q,(c-1)/q,x[:,0].max(),(a+x[:,0].argmax())/q,w,x[:,3:].max(0).round()))
