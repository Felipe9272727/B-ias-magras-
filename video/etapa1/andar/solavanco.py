# giro por quadro de cada peça em relação ao corpo: onde alguma dá um tranco
import sys,numpy as np
z=np.load(sys.argv[1]); N=[str(n) for n in z['pecas']]; M=z['mundo'].astype(float)[...,:3,:3]; q=float(z['qps']); B=M[:,N.index('corpo')]
for n in N:
    if n=='corpo' or n=='provisao' or 'pinca' not in n: continue
    R=np.einsum('nji,njk->nik',B,M[:,N.index(n)]); D=np.einsum('nji,njk->nik',R[:-1],R[1:]); a=np.degrees(np.arccos(np.clip((np.trace(D,axis1=1,axis2=2)-1)/2,-1,1)))
    k=np.argsort(-a)[:4]; print(n,'maior giro por quadro',[(round(float(a[i]),1),round(i/q,2)) for i in k])
c=z['corpo'].astype(float); v=np.diff(c,axis=0)*q; j=np.abs(np.diff(c,2,axis=0))
print('corpo: maior 2a diferença mm',(1000*j[:,:3].max(0)).round(2),'graus',j[:,3:].max(0).round(2),'em',(j.argmax(0)/q).round(2))
s=slice(int(7.1*q),int(17.4*q)); print('gestos: curso do casco mm',(1000*np.ptp(c[s,:3],0)).round(1),'graus',np.ptp(c[s,3:],0).round(1))
s=slice(int(18.65*q),None); print('parado 18,65-19: curso mm',(1000*np.ptp(c[s,:3],0)).round(2),'graus',np.ptp(c[s,3:],0).round(2)); s=slice(int(6.75*q),int(6.95*q)); print('congela 6,5-7,1: curso mm',(1000*np.ptp(c[s,:3],0)).round(2),'graus',np.ptp(c[s,3:],0).round(2))
