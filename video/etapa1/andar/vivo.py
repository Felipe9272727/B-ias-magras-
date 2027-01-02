"""python3 vivo.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py>: onde o bicho inteiro vira estátua por mais de 0,3 s, e a folga entre as mãos (e a trouxa) e o chão no andar, em mm"""
import json, sys
import numpy as np
sys.path.insert(0, sys.argv[4])
import chao
z, F, e = np.load(sys.argv[1]), np.load(sys.argv[2]), json.load(open(sys.argv[3]))['pecas']
chao.usa('A')
N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
# quanto cada peça anda por quadro, em mm: três pontos dela bastam
anda = np.zeros((len(M) - 1, len(N)))
for i, n in enumerate(N):
    if n not in e: continue
    p = np.array(e[n]['pivo'], float); P = (F['P_' + n].astype(float) if 'P_' + n in F.files else np.array([e[n].get('ponta', p)], float)) - p; P = P[:: max(1, len(P) // 40)]
    X = np.einsum('nij,kj->nki', M[:, i, :3, :3], P) + M[:, i, None, :3, 3]; anda[:, i] = 1000 * np.linalg.norm(np.diff(X, axis=0), axis=2).max(1)
m = anda.max(1); morto = m < .10; r, k = [], 0                                   # menos de 0,1 mm por quadro (3 mm/s) em tudo
while k < len(m):
    if morto[k]:
        j = k
        while j < len(m) and morto[j]: j += 1
        r.append((round(k / q, 2), round(j / q, 2))); k = j
    k += 1
print('estátua (nada anda mais de 0,1 mm por quadro):', [x for x in r if x[1] - x[0] >= .1] or 'nunca', '| acima de 0,3 s antes de 17,5:', [x for x in r if x[1] - x[0] > .3 and x[0] < 17.5] or 'nenhuma')
ws = [(a, round(float(m[int(a * q):int((a + .3) * q)].max()), 2)) for a in np.arange(6.4, 17.4, .1)]; print('os 0,3 s mais quietos antes de 17,5 (hora, mm por quadro):', sorted(ws, key=lambda x: x[1])[:5])
for l in 'ED':
    L = []
    for k in range(0, int(5.6 * q)):
        X = np.vstack([(F[f'P_pinca_{l}_{s}'].astype(float) - np.array(e[f'pinca_{l}_{s}']['pivo'])) @ M[k, N.index(f'pinca_{l}_{s}'), :3, :3].T + M[k, N.index(f'pinca_{l}_{s}'), :3, 3] for s in ('palma', 'dedo')])
        L.append((1000 * float((X[:, 2] - chao.altura(X[:, 0], X[:, 1], 0., parada=True)).min()), round(k / q, 2)))
    a = np.array([x[0] for x in L]); print(f'mão {l} acima do chão, andando: mínimo %.1f em %.2f s, mediana %.1f' % (*min(L), np.median(a)), '; abaixo de 6 em %d%% dos quadros' % (100 * (a < 6).mean()))
if 'provisao' in N:
    import trouxa
    V = trouxa.monta()[0][::7]; L = []
    for k in range(0, int(6.4 * q)):
        W = M[k, N.index('provisao')]; X = V @ W[:3, :3].T + W[:3, 3]; L.append((1000 * float((X[:, 2] - chao.altura(X[:, 0], X[:, 1], 0., parada=True)).min()), round(k / q, 2)))
    print('trouxa acima do chão, andando: mínimo %.1f em %.2f s, mediana %.1f' % (*min(L), np.median([x[0] for x in L])))
if 'mira' in z.files:
    f = z['mira'][..., 0].astype(float); d = np.abs(f[:, 0] - f[:, 1]); K = np.flatnonzero(d > 5); G = np.split(K, np.flatnonzero(np.diff(K) > 1) + 1) if len(K) else []
    print('olhos: inclinação de %.0f a %.0f graus (pode de -3 a 22); um mais de 5 graus longe do outro em' % (f.min(), f.max()), [(round(g[0] / q, 2), round(len(g) / q, 2)) for g in G], '(hora, duração)', 'REPROVADO' if any(len(g) / q > .4 for g in G) or f.min() < -3.01 or f.max() > 22.01 else 'APROVADO')
