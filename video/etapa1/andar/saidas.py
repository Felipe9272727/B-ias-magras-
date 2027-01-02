"""python3 saidas.py <npz>: quando cada pata sai e pisa até parar, se 1 e 3 (e 2 e 4) do mesmo lado voam juntas, e o pico da ponta por quadro de 25"""
import sys
import numpy as np
z = np.load(sys.argv[1])
P, a, q = z['ponta'].astype(float), z['apoio'], float(z['qps'])
V = {}
for i, p in enumerate([l + n for l in 'ED' for n in '1234']):
    b = np.flatnonzero(np.diff(np.r_[1, a[:, i].astype(int), 1]))
    V[p] = [(x / q, y / q, 100 * (np.linalg.norm(np.diff(P[max(x - 1, 0):y + 1, i], axis=0), axis=1).max() * q / 25 / .08)) for x, y in zip(b[::2], b[1::2])]
for l in 'ED':
    print(l, ' '.join('%s:%.2f' % (n, x) for x, n in sorted((v[0], n) for n in '1234' for v in V[l + n] if v[0] < 8.7)))
    for x, y in ('13', '24'):
        d = [min((w[0] - v[0] for w in V[l + y]), key=abs) for v in V[l + x] if .1 < v[0] < 6.4]
        print('  %s e %s, diferença de saída em s:' % (x, y), np.round(d, 2))
for n, x, y in (('andar', 0, 5.3), ('freada', 5.3, 6.5), ('chegada', 7, 8.7)):
    d = [(v[1] - v[0], v[2]) for p in V for v in V[p] if x <= v[0] < y]
    print(n, 'voos %d, duração %.2f a %.2f s (mediana %.2f), pico da ponta em %% do casco por quadro de 25: mediana %.0f, de %.0f a %.0f' % (len(d), min(k[0] for k in d), max(k[0] for k in d), np.median([k[0] for k in d]), np.median([k[1] for k in d]), min(k[1] for k in d), max(k[1] for k in d)))
