# limiar.py <pasta com nativo/ e cam*.json> <contornos.npz> <saida.json> nome=pasta ...      ate que salto na tela (pixels entre dois quadros renderizados) o quadro inventado ainda presta? Mede peca por peca do bicho: erro dentro da peca contra o nativo, separado pelo salto dela
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
D, arq, sai = sys.argv[1:4]; B = M.Bicho(arq); N = C.pasta(D + '/nativo'); F = (0, 4, 8, 16, 24, 32, 48, 64, 96, 128, 999); R = {}
def cam(k): d = json.load(open(f'{D}/cam{k:05d}.json')); return M.Camera(d['pos'], d['giro'], d['mm'], d['sensor'], d['janela'])
for par in sys.argv[4:]:
    nome, d = par.split('=', 1); P = C.pasta(d); inv = [k for k in json.load(open(d + '/tempo.json')).get('inventados', []) if k in P and k in N]; L = []
    for m in inv:
        a, b = m - 1, m + 1
        if a not in B.q or b not in B.q or not os.path.exists(f'{D}/cam{a:05d}.json') or not os.path.exists(f'{D}/cam{b:05d}.json'): continue
        n, s = C.le(N[m]), C.le(P[m]); H, W = n.shape[:2]; e = ((n - s) ** 2).mean(-1); gn, gs = C.fino(C.cinza(n)), C.fino(C.cinza(s)); ca, cm, cb = cam(a), cam(m), cam(b)
        for j, (pa, pm, pb) in enumerate(zip(B.pontos(a), B.pontos(m), B.pontos(b))):
            xa, ya, _ = ca.tela(pa); xm, ym, _ = cm.tela(pm); xb, yb, _ = cb.tela(pb); im = Image.new('1', (W, H)); h = M.casca(np.clip(xm, -2000, 4000), np.clip(ym, -2000, 4000))
            if len(h) < 3: continue
            ImageDraw.Draw(im).polygon(h, fill=1); q = C.engorda(np.asarray(im), 3)
            if q.sum() < 250: continue
            salto = float(np.hypot(xb - xa, yb - ya).max()); curva = float(np.hypot(xm - (xa + xb) / 2, ym - (ya + yb) / 2).max()); L.append((m, B.nome[j], salto, curva, float(np.sqrt(e[q].mean()) * 255), float(np.sqrt((gs[q] ** 2).mean() / max((gn[q] ** 2).mean(), 1e-9)))))
    S = np.array([x[2] for x in L]); E = np.array([x[4] for x in L]); T = np.array([x[5] for x in L]); R[nome] = dict(linhas=L); print(f'LIMIAR {nome}: {len(L)} pecas x quadros')
    for u, v in zip(F, F[1:]):
        i = (S >= u) & (S < v)
        if i.sum() >= 5: print('  salto de %3d a %3d px: %4d medidas  erro mediano %5.1f de 255, 9 em 10 abaixo de %5.1f, detalhe fino %.2f' % (u, v, i.sum(), np.median(E[i]), np.percentile(E[i], 90), np.median(T[i])), flush=True)
json.dump(R, open(sai, 'w'))
