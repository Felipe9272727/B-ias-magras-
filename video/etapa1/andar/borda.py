"""python3 borda.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py>: quanto cada peça das pinças entra na areia (cova, montes e areia que se mexe), em mm"""
import json
import sys
import numpy as np
sys.path.insert(0, sys.argv[4])
import chao, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gesto as puxa
z, F, pivo = np.load(sys.argv[1]), np.load(sys.argv[2]), json.load(open(sys.argv[3]))['pecas']
chao.usa('A')
N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
areia = puxa.puxadas()
for l in 'ED':
    for p in ('mero', 'carpo', 'palma', 'dedo'):
        n = f'pinca_{l}_{p}'
        Q, W, r = F['Q_' + n].astype(float) - np.array(pivo[n]['pivo']), M[:, N.index(n)], []
        for k in range(0, len(W), 2):
            X = Q @ W[k, :3, :3].T + W[k, :3, 3]
            d = 1000 * (np.asarray(chao.altura(X[:, 0], X[:, 1], k / q)) - X[:, 2])
            r.append((k / q, d.max(), any(w.endswith(l) and a + .28 * (b - a) < k / q < a + .93 * (b - a) for w, a, b, *_ in areia)))
        fora = [(round(float(d), 1), round(t, 2)) for t, d, g in r if not g and d > 2]
        cava = [(round(float(d), 1), round(t, 2)) for t, d, g in r if g and d > 2]
        print(n, 'fora das puxadas passa de 2 mm em %d%% da cena, pior %s' % (100 * len(fora) / len(r), max(fora, default='-')), '| cavando, pior', max(cava, default='-'), '| horas', ' '.join('%.1f' % t for d, t in fora[::max(1, len(fora) // 8)]))
