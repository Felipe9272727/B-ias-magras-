# distância do apoio ao centro do casco, no plano do chão, só com a pata apoiada; faixas do CORPO v1
import sys,numpy as np
z=np.load(sys.argv[1]); P=z['ponta'].astype(float); a=z['apoio']; c=z['corpo'].astype(float); q=float(z['qps'])
L=dict(E1=(45,120),E2=(70,999),E3=(57,999),E4=(0,80),D1=(45,120),D2=(70,999),D3=(57,999),D4=(0,90))
for i,p in enumerate(L):
    d=1000*np.linalg.norm(P[:,i,:2]-c[:,:2],axis=1); m=a[:,i]; x=d[m]; f=(x<L[p][0])|(x>L[p][1]); t=np.flatnonzero(m)[f]/q
    print(p,'apoio de %.0f a %.0f mm (pede %s), fora %.0f%%'%(x.min(),x.max(),L[p],100*f.mean()),('de %.1f a %.1f s'%(t.min(),t.max()) if len(t) else ''))
