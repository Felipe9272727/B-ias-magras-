"""python3 criterios.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py>: os critérios para a cena virar filme.
Mão parada, carregando ou à espera: nenhum quadro a mais de 3 mm da linha lisa, nem ida e volta em menos de 0,2 s. Mão em golpe: arranque, um pico só e freada. Alcance: até 10 mm na espera, 5 mm trabalhando."""
import json, sys
import numpy as np
z = np.load(sys.argv[1]); N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
ev = json.loads(str(z['info']))['eventos']
pux = [(e['quem'][-1], e['o'], e['t'], e['crava'], e['larga'], e['fim']) for e in ev if 'quem' in e]
C = M[:, N.index('corpo'), :3, 3]


def liso(x, s):
    r = int(4 * s * q) + 1
    g = np.exp(-.5 * (np.arange(-r, r + 1) / (s * q)) ** 2); g /= g.sum()
    return np.stack([np.convolve(np.pad(c, r, 'reflect', reflect_type='odd'), g, 'valid') for c in x.T], 1)


for l in 'ED':
    G = [x for p, o, a, c, g, f in pux if p == l for x in ((o + ' ida', c - .34, c), (o, c, g), (o + ' volta', g, f + .22))]
    fora = np.array([any(a - .05 <= n / q <= b + .05 for _, a, b in G) for n in range(len(M))])
    if l == 'E':
        desce = [(7.1, 8.95), (9.2, 9.85)]
        fora |= np.array([any(a <= n / q <= b for a, b in desce) for n in range(len(M))])
    else:                                                                   # a mão D abre na freada: também é golpe pedido
        fora |= np.array([5.3 <= n / q <= 6.5 or 6.8 <= n / q <= 7.6 for n in range(len(M))])
    W = 1000 * M[:, N.index(f'pinca_{l}_palma'), :3, 3]
    X = W - 1000 * C                                                        # vale o menor dos dois: em relação ao casco (o bicho anda) e ao chão (a mão pesada se atrasa quando o casco dá tranco)
    d = np.minimum(*[np.linalg.norm(x - liso(x, .10), axis=1) for x in (X, W)])
    ruim = [(round(n / q, 2), round(float(d[n]), 1)) for n in range(len(d)) if d[n] > 3 and not fora[n]]
    print(f'1a. mao {l}, esperando ou carregando: pior {d[~fora].max():.1f} mm da linha lisa em {np.where(fora, 0, d).argmax() / q:.2f}; acima de 3 mm:', ruim or 'nenhum')
    V, r = np.diff(X, axis=0), []
    for n in range(1, len(X) - 6):                                         # ida e volta: saiu mais de 3 mm e voltou a menos da metade em até 0,2 s
        for w in range(2, 7):
            ms = [np.linalg.norm(x[n + 1:n + w] - .5 * (x[n] + x[n + w]), axis=1).max() for x in (X, W)]
            m = min(ms)
            if not fora[n:n + w + 1].any() and m > 3 and all(np.linalg.norm(x[n + w] - x[n]) < .5 * y for x, y in zip((X, W), ms)):
                r.append((round(n / q, 2), round(float(m), 1))); break
    print(f'1b. mao {l}, ida e volta em menos de 0,2 s:', r or 'nenhuma')
    for o, a, b in G:
        n0, n1 = int(round(a * q)), int(round(b * q))
        v = np.linalg.norm(np.diff(1000 * M[n0:n1 + 1, N.index(f'pinca_{l}_palma'), :3, 3], axis=0), axis=1)
        pico = [i for i in range(1, len(v) - 1) if v[i] >= v[i - 1] and v[i] > v[i + 1] and v[i] > .45 * v.max() and min(v[i] - v[:i].min(), v[i] - v[i + 1:].min()) > .35 * v.max()]
        print(f'1c. mao {l} {o} {a:.2f}-{b:.2f}: pico {v.max():.0f} mm/quadro, {max(1, len(pico))} pico(s)', '' if len(pico) < 2 else v.round(0).tolist())
    e = z['serie_pinca'][:, 'ED'.index(l), 0]; tr = np.array([any(c <= n / q <= g for p, o, a, c, g, f in pux if p == l) or (l == 'E' and n / q <= 9.2) for n in range(len(e))])
    for nome, m, lim in (('trabalhando', tr, 5), ('na espera', ~tr, 10)):
        k = np.flatnonzero(m & (e > lim))
        print(f'2. mao {l} {nome}: pior {np.where(m, e, 0).max():.1f} mm em {np.where(m, e, 0).argmax() / q:.2f}; acima de {lim} mm em {len(k)} quadros', sorted({round(float(n / q), 1) for n in k}))
