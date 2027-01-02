"""python3 criterios.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py>: os critérios do coordenador para virar filme (saltos da mão, alcance, escorregão)"""
import json, sys
import numpy as np
sys.path.insert(0, sys.argv[4])
import puxa
z = np.load(sys.argv[1]); N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
ev = json.loads(str(z['info']))['eventos']
pux = [(e['quem'][-1], e['t'], e['crava'], e['larga'], e['fim']) for e in ev if 'quem' in e]
# golpes que o relógio pede: a mão vazia indo para a areia e voltando dela, e o assentar da última pata
golpe = {l: [x for p, a, c, g, f in pux if p == l for x in ((c - .34, c + .04), (f - .08, f + .22))] + ([(18.5, 19.2)] if l == 'D' else []) for l in 'ED'}
ocupa = {l: [(c, g) for p, a, c, g, f in pux if p == l] + ([(0., 10.6)] if l == 'E' else []) for l in 'ED'}
den = lambda t, J: any(a <= t <= b for a, b in J)
for l in 'ED':
    r = []
    for p in ('palma', 'carpo'):
        d = 1000 * np.linalg.norm(np.diff(M[:, N.index(f'pinca_{l}_{p}'), :3, 3], axis=0), axis=1)
        for n in range(1, len(d) - 1):
            if d[n] > 3 and d[n] > 2 * (d[n - 1] + d[n + 1]) / 2:
                r.append((round((n + 1) / q, 2), p, round(float(d[n]), 1), round(float((d[n - 1] + d[n + 1]) / 2), 1), 'golpe' if den(n / q, golpe[l]) else 'SALTO'))
        k = d[1:-1] - (d[:-2] + d[2:]) / 2
        dd = np.linalg.norm(np.diff(M[:, N.index(f'pinca_{l}_{p}'), :3, 3], 2, axis=0), axis=1) * 1000
        print(f'mao {l} {p}: maiores trancos fora dos golpes (mm/quadro2)', [(round((i + 1) / q, 2), round(float(dd[i]), 1)) for i in np.argsort(-dd) if not den((i + 1) / q, golpe[l])][:6])
    print(f'1. mao {l}: quadro com mais de 2x a media dos vizinhos (e mais de 3 mm)', r or 'nenhum')
    e = z['serie_pinca'][:, 'ED'.index(l), 0]
    f = np.flatnonzero(e > 5)
    print(f'2. mao {l}: fora do alcance mais de 5 mm em {len(f)} quadros, pior {e.max():.1f} em {e.argmax() / q:.2f}; destes, carregando ou puxando:', [(round(n / q, 2), round(float(e[n]), 1)) for n in f if den(n / q, ocupa[l])][::3] or 'nenhum', '| horas', sorted({round(n / q, 1) for n in f}))
