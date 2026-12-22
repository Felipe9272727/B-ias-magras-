# le o filme inteiro em miniatura (64x36 cinza) e procura: quadro que pisca, imagem congelada, cortes colados e salto nas emendas
import sys
import numpy as np
f = np.fromfile(sys.argv[1], np.uint8).reshape(-1, 36 * 64).astype(np.int16); P = int(sys.argv[2]); n = len(f)
d = np.abs(f[1:] - f[:-1]).mean(1); d2 = np.abs(f[2:] - f[:-2]).mean(1)          # d[i]: do quadro i para i+1
t = lambda i: '%d:%05.2f' % (i // 3600, (i % 3600) / 60)
print('quadros', n, '| diferenca mediana %.2f, p99 %.2f' % (np.median(d), np.percentile(d, 99)))
pisca = [i + 1 for i in range(n - 2) if min(d[i], d[i + 1]) > 5 and d2[i] < 0.35 * min(d[i], d[i + 1])]
print('quadro que pisca:', len(pisca), [t(i) for i in pisca][:20])
viz = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); corte = [i + 1 for i in range(len(d)) if d[i] > 9 and d[i] > 5 * max(viz[i], 0.4)]
c = np.array(corte); print('cortes', len(c)); perto = [(t(a), t(b)) for a, b in zip(c[:-1], c[1:]) if b - a < 24]; print('cortes colados (menos de 0,4 s):', len(perto), perto[:20])
par = d < 0.004; ini = None; paradas = []
for i, x in enumerate(list(par) + [False]):
    if x and ini is None: ini = i
    if not x and ini is not None:
        if i - ini >= 6: paradas.append((t(ini), i - ini))
        ini = None
print('imagem congelada (6 quadros ou mais):', len(paradas), paradas[:20])
vao = np.diff(np.concatenate([[0], c, [n]])); k = np.argsort(-vao)[:5]; print('planos mais longos:', [(t(int(np.concatenate([[0], c])[j])), '%.1fs' % (vao[j] / 60)) for j in k])
em = [e for e in range(P, n, P)]; r = [(t(e), round(float(d[e - 1] / max(viz[e - 1], 0.05)), 2), e in corte) for e in em]; ruim = [x for x in r if x[1] > 3 and not x[2]]; print('emendas', len(em), '| salto fora do normal:', ruim)
