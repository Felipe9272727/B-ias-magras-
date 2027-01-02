# rascunho.py: enquadramento em segundos, sem Blender e leve (celular): desenha bicho, trouxa e chão por pontos, com a mesma conta de lente do render,
# e confere se olhos, trouxa, pinças e buraco ficam DENTRO do quadro do começo ao fim de cada plano, e quanto da trouxa aparece.
#   python3 rascunho.py <mov.npz> <krav_esqueleto.json> <pasta do chao.py> <cameras.py> <saida.jpg> [quadros a 30 por segundo, com vírgula] [colunas]
import importlib.util, json, math, sys
import numpy as np
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contas
mov, esq, pasta, cams, saida = sys.argv[1:6]; pedidos = [int(v) for v in (sys.argv[6] if len(sys.argv) > 6 else '8,60,118,121,195,268,272,361,448,452,530,598').split(',')]; colunas = int(sys.argv[7]) if len(sys.argv) > 7 else 3
W, H = 640, 360; sys.path.insert(0, pasta); import chao; chao.usa('A')
s = importlib.util.spec_from_file_location('cams', cams); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
z = np.load(mov, allow_pickle=False); d = dict(qps=float(z['qps']), pecas=[str(p) for p in z['pecas']], mundo=z['mundo'].astype(float)); corpo = contas.caminho(d); E = json.load(open(esq))['pecas']; azs = math.radians(C.LUZ['azimute']); SOL = np.array([math.cos(azs) * .874, math.sin(azs) * .874, .485])
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def tubo(c, r, lados=9, parte=3):
    c, r = np.asarray(c, float), np.asarray(r, float); u = np.linspace(0, len(c) - 1, (len(c) - 1) * parte + 1); i = np.arange(len(c)); c = np.stack([np.interp(u, i, c[:, k]) for k in range(3)], 1); r = np.interp(u, i, r); t = unit(np.gradient(c, axis=0)); a = unit(np.cross(t, [.31, .77, .55])); b = np.cross(t, a); w = np.linspace(0, 2 * np.pi, lados, False)
    n = (a[:, None] * np.cos(w)[:, None] + b[:, None] * np.sin(w)[:, None]); return (c[:, None] + n * r[:, None, None]).reshape(-1, 3), n.reshape(-1, 3)


def bola(r, n=900):
    k = np.arange(n) + .5; f = np.arccos(1 - 2 * k / n); a = np.pi * (1 + 5 ** .5) * k; p = np.stack([np.cos(a) * np.sin(f), np.sin(a) * np.sin(f), np.cos(f)], 1); r = np.asarray(r, float); return p * r, unit(p / r)


COR = dict(corpo=(70, 52, 44), pata=(132, 122, 108), pinca=(232, 222, 206), olho=(255, 40, 160), trouxa=(140, 150, 30), boca=(110, 90, 70)); V, N, I, K = [], [], [], []
for n, p in E.items():
    if n not in d['pecas']: continue
    piv, fim = np.array(p['pivo'], float), np.array(p.get('fim', p['pivo']), float); i = d['pecas'].index(n); t = n.split('_')[0]
    if n == 'corpo': v, m = bola((.040, .031, 1), 5000); q = v[:, 2].copy(); v[:, 2] = np.where(q > 0, q * .0125, q * .0235); v[:, 2] = np.where(q > 0, .0125 * q ** .5 if False else v[:, 2], v[:, 2]); c = COR['corpo']
    elif p.get('perfil'): q = np.array(p['perfil'], float); v, m = tubo(q[:, :3] - piv, q[:, 3]); c = COR['pata']
    elif n.endswith('palma'): u = unit(np.array(p.get('pega', fim), float) - piv); w = unit(np.cross(u, [0, .2, 1.])); h = np.cross(u, w); v, m = bola((.021, .009, .014), 1200); B = np.stack([u, w, h]); v = v @ B + u * .019; m = m @ B; v2, m2 = tubo([u * .036, np.array(p.get('pega', fim), float) - piv], [.006, .001]); v, m = np.r_[v, v2], np.r_[m, m2]; c = COR['pinca']
    else:
        v, m = tubo([np.zeros(3), fim - piv + 1e-5], [p.get('raio', .004)] * 2, 9, 5); c = COR['pinca'] if t == 'pinca' else COR['pata'] if t == 'pata' else COR['boca']
        if t == 'olho': b, mb = bola((.0032,) * 3, 200); v, m = np.r_[v, b + fim - piv], np.r_[m, mb]; c = COR['olho']
    V.append(v); N.append(m); I.append(np.full(len(v), i)); K.append(np.tile(c, (len(v), 1)))
if 'provisao' in d['pecas']: v, m = bola((.0135, .0125, .0115), 1500); V.append(v); N.append(m); I.append(np.full(len(v), d['pecas'].index('provisao'))); K.append(np.tile(COR['trouxa'], (len(v), 1)))
V, N, I, K = (np.concatenate(x) for x in (V, N, I, K)); TR = d['pecas'].index('provisao') if 'provisao' in d['pecas'] else -1


def malha(x0, x1, y0, y1, p): X, Y = np.meshgrid(np.arange(x0, x1, p), np.arange(y0, y1, p)); return X.ravel(), Y.ravel(), np.full(X.size, p)


G = [malha(-.13, .14, -.13, .16, .002), malha(-.5, .6, -.30, 1.0, .006), malha(-4, 4, -.4, 8, .04)]; G = [np.concatenate(v) for v in zip(*G)]; GC = {}


def solo(t):
    k = round(t * 2) / 2
    if k not in GC:
        x, y, p = G; h = lambda a, b: np.asarray(chao.altura(a, b, k), float); q = h(x, y); e = .002; n = unit(np.stack([(q - h(x + e, y)) / e, (q - h(x, y + e)) / e, np.ones_like(q)], 1)); GC.clear(); GC[k] = (np.stack([x, y, q], 1), n, p)
    return GC[k]


def planta(f): t = f / 30; return next((n for n, a, b in C.PLANOS if a <= t + 1e-6 < b), C.PLANOS[-1][0])


def quadro(f):
    t = f / 30; nome = planta(f); c = C.camera(nome, t, corpo); o = contas.Olho(c, W, H); M = d['mundo'][min(int(round(t * d['qps'])), len(d['mundo']) - 1)]; P = np.einsum('kij,kj->ki', M[I, :3, :3], V) + M[I, :3, 3]; n = np.einsum('kij,kj->ki', M[I, :3, :3], N); gp, gn, pp = solo(t)
    Q = np.r_[P, gp]; nn = np.r_[n, gn]; cor = np.r_[K, np.tile((104, 99, 96), (len(gp), 1))].astype(float); tam = np.r_[np.full(len(P), .0017), pp]; luz_ = np.clip(nn @ SOL, 0, 1); cor = np.clip(cor * (.30 + .95 * luz_)[:, None], 0, 255); frente = (nn * (o.pos - Q)).sum(1) > 0; x, y, prof = o.tela(Q); L = np.clip(np.ceil(tam * o.F / np.maximum(prof, 1e-3) * 1.25), 1, 9).astype(int); ok = (prof > .01) & frente & (x > -9) & (x < W + 9) & (y > -9) & (y < H + 9); idx, dep, quem = [], [], []
    for l in np.unique(L[ok]):
        k = np.nonzero(ok & (L == l))[0]; xx, yy = np.round(x[k]).astype(int), np.round(y[k]).astype(int)
        for a in range(l):
            for b in range(l): u, v = xx + a - l // 2, yy + b - l // 2; g = (u >= 0) & (u < W) & (v >= 0) & (v < H); idx.append((v * W + u)[g]); dep.append(prof[k][g]); quem.append(k[g])
    idx, dep, quem = (np.concatenate(v) for v in (idx, dep, quem)); s = np.argsort(-dep, kind='stable'); buf = np.full(W * H, -1); buf[idx[s]] = quem[s]; im = np.zeros((W * H, 3)); hz = o.tela(o.pos + np.array([o.f[0], o.f[1], 0]) * 1e5)[1]; im[:] = (150, 185, 225); im[np.arange(W * H) // W > hz] = (88, 84, 84); im[buf >= 0] = cor[buf[buf >= 0]]; im = Image.fromarray(im.reshape(H, W, 3).astype(np.uint8)); g = ImageDraw.Draw(im)
    for a, h in ((69, 7.7), (55, 2.5), (83, 2.5)): q = o.tela(o.pos + 1e5 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), math.tan(math.radians(h))])); g.line([(float(q[0]), float(hz)), (float(q[0]), float(q[1]))], fill=(70, 80, 130), width=3)
    vis = ''
    if TR >= 0:
        k = np.nonzero((I == TR))[0]; fr = k[frente[k]]; ve = np.unique(buf[buf >= 0]); ve = ve[np.isin(ve, k)]; zb = P[k][:, 2].min()
        if len(ve): vis = 'trouxa: aparece %.0f%%, até %.1f mm do fundo dela' % (100 * min(1, len(ve) / max(len(fr), 1) * 1.0), 1000 * (P[ve][:, 2].min() - zb))
        else: vis = 'trouxa escondida'
    olh = [M[d['pecas'].index(q)][:3, :3] @ (np.array(E[q]['fim']) - np.array(E[q]['pivo'])) + M[d['pecas'].index(q)][:3, 3] for q in ('olho_E', 'olho_D')]; de = o.tela(np.mean(olh, 0))[2]; dt = o.tela(M[TR][:3, 3])[2]
    g.text((6, 4), '%s quadro %d  %g mm f/%g  largura no foco %.0f cm  altura %.1f cm' % (nome, f, c['mm'], c['abertura'], 100 * o.foco * o.W / o.F, 100 * (o.pos[2] - float(chao.altura(*o.pos[:2], t)))), fill=(255, 255, 0)); g.text((6, 16), 'borrão px em 1080: olhos %.1f trouxa %.1f buraco %.1f horizonte %.1f | %s' % tuple([3 * o.borra(v) for v in (de, dt, o.tela(np.zeros(3))[2], 1e4)] + [vis]), fill=(255, 255, 0)); print('%s %d  olhos %.1f trouxa %.1f buraco %.1f horizonte %.1f px | %s' % ((nome, f) + tuple(3 * o.borra(v) for v in (de, dt, o.tela(np.zeros(3))[2], 1e4)) + (vis,))); return im


def confere():
    pts = {q: (q, np.array(E[q]['fim']) - np.array(E[q]['pivo'])) for q in ('olho_E', 'olho_D')}; pts |= {'trouxa': ('provisao', np.zeros(3))} | {f'dedo_{l}': (f'pinca_{l}_dedo', np.array(E[f'pinca_{l}_dedo']['ponta']) - np.array(E[f'pinca_{l}_dedo']['pivo'])) for l in 'ED'} | {f'ponta_{n}': (f'pata_{n}_dactilo', np.array(E[f'pata_{n}_dactilo']['ponta']) - np.array(E[f'pata_{n}_dactilo']['pivo'])) for n in ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')} | {f'joelho_{n}': (f'pata_{n}_carpo', np.zeros(3)) for n in ('E1', 'E2', 'E3', 'D1', 'D2', 'D3')}
    for nome, a, b in C.PLANOS:
        tt = np.arange(a, b - 1e-6, .1); pior = {}
        for t in tt:
            o = contas.Olho(C.camera(nome, t, corpo), 1920, 1080); M = d['mundo'][min(int(round(t * d['qps'])), len(d['mundo']) - 1)]
            for q, (pc, v) in pts.items():
                i = d['pecas'].index(pc); x, y, pr = o.tela(M[i, :3, :3] @ v + M[i, :3, 3]); pior.setdefault(q, []).append(min(x, 1920 - x, y, 1080 - y) if pr > 0 else -999)
            for q, p in (('beira da frente', (0, -.036, 0)), ('beira esquerda', (-.036, 0, 0)), ('beira direita', (.036, 0, 0))): x, y, pr = o.tela(np.array(p)); pior.setdefault(q, []).append(min(x, 1920 - x, y, 1080 - y))
        print(nome, '| margem mínima em px de 1080 (negativo = fora) e % do tempo dentro:', ', '.join('%s %.0f (%.0f%%)' % (q, min(v), 100 * np.mean(np.array(v) > 0)) for q, v in pior.items()))


def confere_camera(q=60):
    """a câmera tem que andar sem degrau: compara a velocidade de um quadro com a do seguinte (60 por segundo) e quanto o chão corre na tela"""
    for nome, a, b in C.PLANOS:
        tt = np.arange(a, b - 1e-6, 1 / q); c = [C.camera(nome, t, corpo) for t in tt]; P = np.array([v['pos'] for v in c]); A = np.array([v['alvo'] for v in c]); F = np.array([contas.Olho(v).foco for v in c]); v = np.diff(P, axis=0) * q; tela = []
        for k in range(1, len(c)):
            o0, o1 = contas.Olho(c[k - 1]), contas.Olho(c[k]); alvo = o1.pos + o1.f * o1.foco; x0, y0, _ = o0.tela(alvo); x1, y1, _ = o1.tela(alvo); tela.append((x1 - x0, y1 - y0))
        tela = np.array(tela); salto = np.linalg.norm(np.diff(tela, axis=0), axis=1).max(); print('%s câmera: velocidade máxima %.1f cm/s; o ponto de foco corre até %.1f px por quadro (60 por segundo) e essa corrida muda no máximo %.2f px de um quadro para o outro; foco de %.1f a %.1f cm' % (nome, 100 * np.linalg.norm(v, axis=1).max(), np.linalg.norm(tela, axis=1).max(), salto, 100 * F.min(), 100 * F.max()))


confere(); confere_camera(); im = [quadro(f) for f in pedidos]; n = -(-len(im) // colunas); F = Image.new('RGB', (colunas * W, n * H))
for i, q in enumerate(im): F.paste(q, (i % colunas * W, i // colunas * H))
F.save(saida, quality=88)
