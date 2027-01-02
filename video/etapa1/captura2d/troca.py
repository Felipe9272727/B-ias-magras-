# pe de uma pata no lugar onde a vizinha esta pisada (mesmo lado, ate 0,4 s de distancia)
import json,math,sys
sys.path.insert(0,'.')
import depois as D
for a in sys.argv[1:]:
    J=json.load(open(a));H=J['homografia'];L=J['largura_casco_px'];n=len(H);f=J['fps'];print(a)
    for q in('garra','ponta'):
        G={}
        for l in'ED':
            for i in'1234':
                p=f'pata_{l}{i}';G[p]=[None if v[0] is None else D.leva(H[k],v[:2]) for k,v in enumerate(J['pontos'][f'{p}_{q}'])]
        for p in G:
            for r in G:
                if p==r or p[5]!=r[5]: continue
                h=[]
                for k in range(n):
                    if not G[p][k] or J['apoio'][p][k]=='#': continue
                    b=[j for j in range(max(0,k-10),min(n,k+11)) if G[r][j] and J['apoio'][r][j]=='#' and math.dist(G[p][k],G[r][j])<.07*L]
                    if b: h.append(round(J['t0']+k/f,2))
                if h: print('  ',q,p[5:],'em cima do lugar da',r[5:],h)
