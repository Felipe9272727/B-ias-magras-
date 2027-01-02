# alcance.py <esqueleto.json> <movimento.npz>: ate que altura o casco pode subir com os pes onde estao, sem sair da faixa de giro provada nem do limite do esqueleto. So numpy
import sys, os, json, copy
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import krav
esq = krav.le_esqueleto(sys.argv[1]); d = np.load(sys.argv[2], allow_pickle=False); pec = [str(x) for x in d['pecas']]; q = float(d['qps']); W = d['mundo'].astype(float); PT = d['ponta'].astype(float); AP = d['apoio']; FX = json.load(open(A + '/faixa_andar.json'))['faixa']
print('ponta', PT.shape, 'apoio', AP.shape, AP.dtype); AP = AP.astype(float) > .5; C = W[:, pec.index('corpo')]; v = np.linalg.norm(np.gradient(C[:, :2, 3], axis=0), axis=1) * q; anda = np.convolve(v, np.ones(int(q * .3)) / int(q * .3), 'same') > .01; fr = np.flatnonzero(anda)[::max(1, int(q * .12))]; base = C[fr, 2, 3] - np.median(PT[fr][AP[fr]][:, 2]); print('quadros', len(fr), 'de', fr[0] / q, 'a', fr[-1] / q, 's; altura do centro do casco mm', (base * 1e3).round(1).min(), 'media %.1f' % (base.mean() * 1e3), (base * 1e3).round(1).max())
provado = copy.deepcopy(esq)
for n in FX:
    if n.startswith('pata'): provado['pecas'][n]['limites'] = [[max(a, x), min(b, y)] for (a, b), (x, y) in zip(esq['pecas'][n]['limites'], FX[n])]
for nome, E in (('faixa provada em foto', provado), ('limite do esqueleto', esq)):
    for puxa in (0., .1):
        print('==', nome, '| pes', 'onde estao' if not puxa else '10% mais perto do corpo')
        ant = {}
        for sobe in (1., 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.4, 1.5, 1.6):
            pior = {}; fora = {}; tot = {}
            for i, h in zip(fr, base):
                M = C[i].copy(); M[2, 3] += h * (sobe - 1)
                for k, p in enumerate(krav.PATAS):
                    if not AP[i, k]: continue
                    al = PT[i, k].copy(); al[:2] += (C[i, :2, 3] - al[:2]) * puxa; er = 9.
                    for ini in ([ant[p, i]] if (p, i) in ant else []) + [None, 'alerta']:
                        g, e = krav.ik_pata(E, p, M, al, inicio=ini if not isinstance(ini, str) else E['poses'][ini])
                        if e < er: er = e; ant[p, i] = g
                        if er < 3e-4: break
                    pior[p] = max(pior.get(p, 0), er); fora[p] = fora.get(p, 0) + (er > 5e-4); tot[p] = tot.get(p, 0) + 1
            print('casco x%.2f (media %.1f mm)' % (sobe, base.mean() * 1e3 * sobe), ' '.join('%s %d%%/%.1f' % (p, round(100 * fora[p] / tot[p]), pior[p] * 1e3) for p in sorted(tot)), '| TODAS alcancam' if not sum(fora.values()) else '', flush=True)
print('leitura: pata, parte dos apoios em que o pe nao chega (erro acima de 0,5 mm), pior erro em mm')
