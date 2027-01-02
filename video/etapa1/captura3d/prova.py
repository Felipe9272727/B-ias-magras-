"""Compara o ajuste com a verdade do dado inventado.   python3 prova.py <ajuste.npz> <verdade.npz> <trecho.json> [folha.jpg]"""
import sys
import numpy as np
import bicho as B

a, v = np.load(sys.argv[1]), np.load(sys.argv[2])
D = B.le(sys.argv[3])
L, N = float(v['L']), len(v['X'])
Xe, Xv, ve, ap = a['X'], v['X'] / L, v['ve'], v['apoio']


def casa(X):
    """referencial dos quatro cantos do casco: (N, 3, 3) colunas x y z, e o meio"""
    c = X[:, :4].mean(1)
    u = lambda q: q / np.linalg.norm(q, axis=-1, keepdims=True)
    x = u(X[:, 0] - X[:, 1] + X[:, 2] - X[:, 3])
    y = X[:, 2] + X[:, 3] - X[:, 0] - X[:, 1]
    y = u(y - (y * x).sum(-1, keepdims=True) * x)
    return np.stack([x, y, np.cross(x, y)], -1), c


Re, ce = casa(Xe)
Rv, cv = casa(Xv)
le, lv = np.einsum('nji,npj->npi', Re, Xe - ce[:, None]), np.einsum('nji,npj->npi', Rv, Xv - cv[:, None])
e_corpo = 100 * np.linalg.norm(le - lv, axis=-1)
# o mundo: encosta um no outro com um giro em pé e um passo no chão, um só para o trecho
p, q = np.concatenate([Xe[:, 13:49:5].reshape(-1, 3), ce])[:, :2], np.concatenate([Xv[:, 13:49:5].reshape(-1, 3), cv])[:, :2]
pm, qm = p.mean(0), q.mean(0)
U, _, Vt = np.linalg.svd((p - pm).T @ (q - qm))
G = Vt.T @ np.diag([1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
Xa = Xe.copy()
Xa[..., :2] = (Xe[..., :2] - pm) @ G.T + qm
e_mundo = 100 * np.linalg.norm(Xa - Xv, axis=-1)
f = lambda x: '%5.1f  (90%%: %5.1f)' % (np.median(x), np.percentile(x, 90)) if x.size else 'sem dado'
pat, pin = np.zeros(B.NP, bool), np.zeros(B.NP, bool)
pat[9:49], pin[49:] = True, True
solta = pat & np.array(['anca' not in n for n in B.NOMES])
print('ERRO EM 3D, % da largura do casco (meio do erro; 90% dos pontos abaixo de)')
for nome, E in (('visto do corpo', e_corpo), ('no mundo', e_mundo)):
    print('  %-15s casco %s | patas à vista %s | patas escondidas %s | pinças %s' % (nome, f(E[:, :5]), f(E[:, solta][ve[:, solta]]), f(E[:, solta][~ve[:, solta]]), f(E[:, pin])))
print('  cada pata à vista, no mundo: ' + ' | '.join('%s %s' % (p, f(e_mundo[:, 10 + 5 * l:14 + 5 * l][ve[:, 10 + 5 * l:14 + 5 * l]])) for l, p in enumerate(B.PATAS)))
for k, n in enumerate(B.JUNTAS):
    print('  junta %-10s %s' % (n, f(e_corpo[:, 9 + k:49:5])))
im = 100 * np.linalg.norm(a['uv'] - v['uv'], axis=-1) / float(a['L_px'])
print('ERRO NA IMAGEM contra o lugar certo (sem o erro da marcação): à vista %s | escondido %s' % (f(im[ve]), f(im[~ve])))
u = lambda q: q / np.linalg.norm(q, axis=-1, keepdims=True)
Pe, Pv = le[:, 9:49].reshape(N, 8, 5, 3), lv[:, 9:49].reshape(N, 8, 5, 3)
de, dv = u(np.diff(Pe, axis=2)), u(np.diff(Pv, axis=2))
g = np.degrees(np.arccos(np.clip((de * dv).sum(-1), -1, 1)))
print('DIREÇÃO DO OSSO, graus: ' + ' | '.join('%s %s' % (n, f(g[:, :, k])) for k, n in enumerate(('mero', 'carpo', 'própodo', 'dáctilo'))))
Lo, Lv = np.linalg.norm(np.diff(Pe, axis=2), axis=-1).mean(0), np.linalg.norm(np.diff(Pv, axis=2), axis=-1).mean(0)
print('TAMANHO DO OSSO achado / certo:', ' '.join('%s %s' % (p, (Lo / Lv)[l].round(2).tolist()) for l, p in enumerate(B.PATAS)))
esc = []
for l in range(8):
    b = np.flatnonzero(np.diff(np.r_[0, ap[:, l].astype(int), 0]))
    for i, j in zip(b[::2], b[1::2]):
        if j - i >= 5:
            T = Xe[i + 1:j - 1, 13 + 5 * l, :2]
            esc.append(1000 * L * np.linalg.norm(T - np.median(T, 0), axis=1).max())
print('ESCORREGÃO da ponta apoiada, mm (casco de 80 mm): meio %.2f, pior %.2f em %d apoios' % (np.median(esc), max(esc), len(esc)))
ve_, vv = np.linalg.norm(np.diff(ce[:, :2], axis=0), axis=1) * 25, np.linalg.norm(np.diff(cv[:, :2], axis=0), axis=1) * 25
print('CORPO: andou %.2f L (certo %.2f); altura %.3f (certa %.3f); frente erguida %.1f graus (certa %.1f)' % (ve_.sum() / 25, vv.sum() / 25, ce[:, 2].mean(), cv[:, 2].mean(), *[np.degrees(np.arcsin(np.clip(-R[:, 2, 1], -1, 1))).mean() for R in (Re, Rv)]))
print('CÂMERA: elevação %.1f (certa %.1f), foco %.0f (certo %.0f)' % (np.degrees(a['g'][0]), float(v['elev']), np.exp(a['g'][2]), float(v['foco'])))
if len(sys.argv) > 4:
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    FOL = Image.new('RGB', (960 * 2, 540 * 4))
    for i, t in enumerate(np.linspace(0, N - 1, 8).astype(int)):
        I = Image.new('RGB', (1920, 1080), (232, 228, 220))
        d = ImageDraw.Draw(I)
        for uv, cor, w in ((v['uv'][t], (40, 120, 60), 9), (a['uv'][t], (220, 40, 30), 4)):
            for l in range(8):
                d.line([tuple(x) for x in uv[9 + 5 * l:14 + 5 * l]], fill=cor, width=w)
            for c in range(2):
                x = uv[49 + 5 * c:54 + 5 * c]
                d.line([tuple(x[k]) for k in (0, 1, 2, 4)], fill=cor, width=w)
                d.line([tuple(x[k]) for k in (1, 3)], fill=cor, width=w)
                d.line([tuple(y) for y in uv[5 + 2 * c:7 + 2 * c]], fill=cor, width=w)
            d.line([tuple(uv[k]) for k in (0, 4, 1, 3, 2, 0)], fill=cor, width=w)
        for j in range(B.NP):
            if D['w'][t, j] > 0:
                x, y = D['uv'][t, j]
                d.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(30, 30, 200), width=2)
        d.text((10, 10), 'quadro %d: verde = certo, vermelho = ajuste, azul = marcado à vista' % t, font=F, fill=(0, 0, 0))
        FOL.paste(I.resize((960, 540), Image.LANCZOS), (960 * (i % 2), 540 * (i // 2)))
    FOL.save(sys.argv[4], quality=85)
