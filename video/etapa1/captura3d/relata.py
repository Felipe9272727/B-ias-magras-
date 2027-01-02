"""Trecho real: aqui não há verdade para comparar, só o que dá para conferir.   python3 relata.py <trecho.json> <ajuste.npz>"""
import sys
import numpy as np
import bicho as B
D, a = B.le(sys.argv[1]), np.load(sys.argv[2])
L, g, X = float(a['L_px']), a['g'], a['X']
e = 100 * np.linalg.norm(a['uv'] - D['uv'], axis=-1) / L
v = D["w"] > .12
f = lambda m: 'meio %.1f, 90%% abaixo de %.1f' % (np.median(e[m]), np.percentile(e[m], 90)) if m.any() else 'nada à vista'
print('ERRO NA IMAGEM, % da largura do casco, só ponto marcado como visto')
for n, s in [('casco', slice(0, 5)), ('olhos', slice(5, 9))] + [(p, slice(10 + 5 * l, 14 + 5 * l)) for l, p in enumerate(B.PATAS)] + [('pinça E', slice(49, 54)), ('pinça D', slice(54, 59))]:
    m = np.zeros_like(v)
    m[:, s] = v[:, s]
    print('  %-8s %s | à vista em %.0f%%' % (n, f(m), 100 * v[:, s].mean()))
print('GOLPE: maior passo da garra num quadro, % do casco (marcado / ajuste), e o meio dos cinco maiores')
for l, p in enumerate(B.PATAS):
    j = 12 + 5 * l
    b = v[1:, j] & v[:-1, j]
    if b.sum() > 5:
        m_, a_ = [100 * np.linalg.norm(np.diff(x[:, j] - x[:, 0], axis=0), axis=-1)[b] / L for x in (D['uv'], a['uv'])]
        i = np.argsort(-m_)[:5]
        print('  %s no quadro %d: %.0f / %.0f | cinco maiores: %.0f / %.0f' % (p, np.flatnonzero(b)[i[0]] + 1, m_[i[0]], a_[i[0]], m_[i].mean(), a_[i].mean()))
c = X[:, :4].mean(1)
d = np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1)
print('CORPO: andou %.2f L em %.2f s (%.2f L/s no meio); altura %.2f L; câmera elev %.1f graus, foco %.0f' % (d.sum(), len(d) / D['fps'], np.median(d) * D['fps'], c[:, 2].mean(), np.degrees(g[0]), np.exp(g[2])))
print('OSSOS achados (L):', {p: np.exp(g[24 + 4 * l:28 + 4 * l]).round(2).tolist() for l, p in enumerate(B.PATAS)})
print('SERVE? por pata, quadro a quadro: + quase toda à vista e batendo na imagem, o = metade à vista, . = quase tudo é estimativa')
for l, p in enumerate(B.PATAS):
    m = v[:, 10 + 5 * l:14 + 5 * l]
    ruim = (e[:, 10 + 5 * l:14 + 5 * l] * m).max(1) > 4
    print('  %s %s' % (p, ''.join('+' if k >= 3 and not r_ else 'o' if k >= 2 else '.' for k, r_ in zip(m.sum(1), ruim))))
print('CASCO por quadro: altura (L)', c[::4, 2].round(2).tolist(), '| frente erguida', np.degrees(a['q'][::4, 10]).round(0).tolist(), '| rola', np.degrees(a['q'][::4, 9]).round(0).tolist(), '| gira', np.degrees(a['q'][::4, 11]).round(0).tolist())
print('FORMA do casco', g[4:8].round(2).tolist(), 'ancas', g[12:24].reshape(4, 3).round(2).tolist())
r = []
for l, i, j in a['trechos']:
    if j - i >= 5:
        T = X[i + 1:j - 1, 13 + 5 * l, :2]
        r.append((80 * np.linalg.norm(T - np.median(T, 0), axis=1).max(), B.PATAS[l], int(i), int(j)))
if r:
    print('ESCORREGÃO da ponta apoiada no ajuste, mm (casco de 80): meio %.2f, piores %s' % (np.median([x[0] for x in r]), [(round(float(x[0]), 2),) + x[1:] for x in sorted(r)[::-1][:5]]))
for l, p in enumerate(B.PATAS):
    print('  %s %s' % (p, ''.join({1: '#', 0: '.', -1: '?'}[int(x)] for x in D['apoio'][:, l])))
