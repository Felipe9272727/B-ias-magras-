# rascunho.py: enquadramento em segundos, sem Blender e leve (celular). Desenha bicho (formas cinza do ANDAR), trouxa e chão por pontos, com a mesma
# conta de lente do render, e mede o que cada plano é obrigado a mostrar: dois olhos com folga, buraco inteiro, trouxa, dedos, rosto, monte de areia.
#   ANDAR=<pasta do bloco andar> python3 rascunho.py <mov.npz> <krav_esqueleto.json> <pasta do chao.py> <cameras.py> <saida.jpg> [quadros a 30 por segundo] [colunas]
import importlib.util, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import contas
SENSOR_ = contas.SENSOR
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
COR = dict(corpo=(70, 52, 44), pata=(132, 122, 108), pinca=(232, 222, 206), olho=(255, 40, 160), haste=(255, 150, 210), trouxa=(150, 160, 40), boca=(60, 200, 220), marca=(250, 120, 30))


def semeia(P, F, n):
    """n pontos espalhados pela malha (faces de 3 ou 4 lados), com a normal"""
    T = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; w = np.cross(b - a, c - a); ar = np.linalg.norm(w, axis=1); rg = np.random.default_rng(1); i = np.searchsorted(np.cumsum(ar), (np.arange(n) + .5) / n * ar.sum()).clip(0, len(T) - 1); u, v = np.sqrt(rg.random(n))[:, None], rg.random(n)[:, None]
    return a[i] * (1 - u) + b[i] * u * (1 - v) + c[i] * u * v, unit(w[i])


class Cena:
    def __init__(s, mov, esq, pasta, cams, andar=None):
        for p in (pasta, andar or os.environ['ANDAR']): sys.path.insert(0, p)
        import chao, passos; chao.usa('A'); s.chao = chao; k = importlib.util.spec_from_file_location('cams', cams); s.C = importlib.util.module_from_spec(k); k.loader.exec_module(s.C)
        z = np.load(mov, allow_pickle=False); s.qps, s.nomes, s.mundo = float(z['qps']), [str(p) for p in z['pecas']], z['mundo'].astype(float); s.corpo = contas.caminho(dict(qps=s.qps, pecas=s.nomes, mundo=s.mundo), esq); s.E = json.load(open(esq))['pecas']
        a = math.radians(s.C.LUZ['azimute']); s.sol = np.array([math.cos(a) * .874, math.sin(a) * .874, .485]); f = open((andar or os.environ['ANDAR']) + '/cinza.py').read(); n = dict(np=np, passos=passos, esq=passos.Esqueleto(esq)); exec(f[f.index('def tubo('):f.index('\nobj = {}')], n); V, N, I, K = [], [], [], []
        real = (andar or os.environ['ANDAR']) + '/formas.npz'; real = np.load(real) if os.path.exists(real) else {}                     # pontos da casca do corpo de verdade, quando o ANDAR os publica
        for q, p in s.E.items():
            if q not in s.nomes: continue
            if 'P_' + q in real: v = real['P_' + q].astype(float); V.append(v - np.array(p['pivo'], float)); N.append(unit(real['N_' + q].astype(float))); I.append(np.full(len(v), s.nomes.index(q))); K.append(np.tile(COR['olho' if q.startswith('olho') else 'corpo' if q == 'corpo' else 'pinca' if q.endswith(('palma', 'dedo')) else 'pata'], (len(v), 1))); continue
            piv, i, r = np.array(p['pivo'], float), s.nomes.index(q), n['peca'](q)
            for (P_, F_), tom in [(r[0], r[1])] + ([(r[2], 'olho')] if len(r) > 2 else []):
                P_ = np.asarray(P_, float); m0 = P_.mean(0); v, m = semeia(P_, F_, 9000 if q == 'corpo' else 4500 if q.endswith('palma') else 1800 if q.startswith('pinca') else 700 if q.startswith('pata') else 300); m = np.where(((v - m0) * m).sum(1, keepdims=True) < 0, -m, m); cor = np.tile(COR.get(tom, COR['pata']), (len(v), 1))
                V.append(v - piv); N.append(m); I.append(np.full(len(v), i)); K.append(cor)
        if 'provisao' in s.nomes: k = np.arange(1800) + .5; f = np.arccos(1 - 2 * k / 1800); a = np.pi * (1 + 5 ** .5) * k; p = np.stack([np.cos(a) * np.sin(f), np.sin(a) * np.sin(f), np.cos(f)], 1); r = np.array((.0135, .0125, .0100)); V.append(p * r); N.append(unit(p / r)); I.append(np.full(1800, s.nomes.index('provisao'))); K.append(np.tile(COR['trouxa'], (1800, 1)))
        s.V, s.N, s.I, s.K = (np.concatenate(x) for x in (V, N, I, K)); s.gc = {}; s.perto = False

    def m(s, t): return s.mundo[min(int(round(t * s.qps)), len(s.mundo) - 1)]
    def no_mundo(s, t):
        if t >= 20 - 1e-6: return s.V * 0 - [0, 0, 50.], s.N                       # depois da Cena A a praia fica vazia
        M = s.m(t); return np.einsum('kij,kj->ki', M[s.I, :3, :3], s.V) + M[s.I, :3, 3], np.einsum('kij,kj->ki', M[s.I, :3, :3], s.N)
    def ponto(s, q, chave, t): M = s.m(t)[s.nomes.index(q)]; return M[:3, :3] @ (np.array(s.E[q].get(chave, s.E[q]['pivo']), float) - np.array(s.E[q]['pivo'], float)) + M[:3, 3]

    def solo(s, t):
        k = round(t * 2) / 2
        if (k, s.perto) not in s.gc:
            def malha(x0, x1, y0, y1, p): X, Y = np.meshgrid(np.arange(x0, x1, p), np.arange(y0, y1, p)); return X.ravel(), Y.ravel(), np.full(X.size, p)
            G = [malha(-.13, .14, -.13, .16, .002)] + ([] if s.perto else [malha(-.5, .6, -.30, 1.0, .006), malha(-4, 4, -.4, 8, .04)]); x, y, p = (np.concatenate(v) for v in zip(*G)); h = lambda a, b: np.asarray(s.chao.altura(a, b, k), float); q = h(x, y); e = .002
            s.gc = {(k, s.perto): (np.stack([x, y, q], 1), unit(np.stack([(q - h(x + e, y)) / e, (q - h(x, y + e)) / e, np.ones_like(q)], 1)), p)}
        return s.gc[k, s.perto]

    def ao_sol(s, t, Q, tam, n):
        """quem recebe sol: mapa de profundidade visto de cima do sol (0,45 mm por ponto), no palco de 60 cm"""
        o = contas.Olho(dict(pos=tuple(np.array((.03, .03, 0)) + s.sol * 6), alvo=(.03, .03, 0), mm=SENSOR_ * 6 / .6, foco=(0, 0, 0), abertura=16), 1300, 1300); x, y, z = o.tela(Q); xx, yy = np.round(x).astype(int), np.round(y).astype(int); dentro = (xx > 4) & (xx < 1295) & (yy > 4) & (yy < 1295); mapa = np.full((1300, 1300), 1e9); L = np.clip(np.ceil(tam * o.F / 6 * 1.3), 1, 9).astype(int)
        for l in np.unique(L[dentro]):
            k = np.nonzero(dentro & (L == l))[0]
            for a in range(l):
                for b in range(l): np.minimum.at(mapa, (np.clip(yy[k] + b - l // 2, 0, 1299), np.clip(xx[k] + a - l // 2, 0, 1299)), z[k])
        sol = (n @ s.sol) > .02; sol[dentro] &= z[dentro] < mapa[yy[dentro], xx[dentro]] + .0035; return sol

    def grupos(s, t, P, g):
        """índices dos pontos de cada coisa que interessa"""
        no = lambda f: np.nonzero(np.isin(s.I, [i for i, q in enumerate(s.nomes) if f(q)]))[0]; r = np.hypot(g[:, 0], g[:, 1]); n = len(P); an = np.degrees(np.arctan2(g[:, 1], g[:, 0])) % 360; lugar = lambda p, raio, k: k[np.linalg.norm(P[k] - p, axis=1) < raio]; d = {}
        for l in 'ED': d['olho ' + l] = no(lambda q: q == 'olho_' + l)
        d['boca'] = no(lambda q: q.startswith('boca')); c = no(lambda q: q == 'corpo'); d['rosto'] = c[(s.V[c, 1] < -.022) & (np.abs(s.V[c, 0]) < .028)]
        for l in 'ED': d['dedos ' + l] = np.r_[no(lambda q: q == f'pinca_{l}_dedo'), lugar(s.ponto(f'pinca_{l}_palma', 'ponta' if 'ponta' in s.E[f'pinca_{l}_palma'] else 'fim', t), .022, no(lambda q: q == f'pinca_{l}_palma'))]
        d['trouxa'] = no(lambda q: q == 'provisao'); d['fundo'] = n + np.nonzero(r < .018)[0]; d['cova'] = n + np.nonzero(r < .036)[0]; d['monte'] = n + np.nonzero((np.abs(an - 168) < 50) & (r > .042) & (r < .066))[0]; d['chão mexido'] = n + np.nonzero(r < .05)[0]; return d

    def pinta(s, c, t, W=640, H=360, mede=True):
        """devolve (quem aparece em cada ponto da tela, pontos, normais, cores, lente, {coisa: % da área que aparece})"""
        o = contas.Olho(c, W, H); P, n = s.no_mundo(t); gp, gn, pp = s.solo(t); Q = np.r_[P, gp]; nn = np.r_[n, gn]; tam = np.r_[np.full(len(P), .0015), pp]; frente = (nn * (o.pos - Q)).sum(1) > 0; x, y, prof = o.tela(Q); L = np.clip(np.ceil(tam * o.F / np.maximum(prof, 1e-3) * 1.25), 1, 9).astype(int); ok = (prof > .01) & frente & (x > -9) & (x < W + 9) & (y > -9) & (y < H + 9)

        def borrifa(sel, recorta=True):
            idx, dep, quem = [], [], []; sel = sel[ok[sel]] if recorta else sel[(prof[sel] > .01) & frente[sel]]; fora = 0
            for l in np.unique(L[sel]):
                k = sel[L[sel] == l]; xx, yy = np.round(x[k]).astype(int), np.round(y[k]).astype(int)
                for a in range(l):
                    for b in range(l):
                        u, v = xx + a - l // 2, yy + b - l // 2; g = (u >= 0) & (u < W) & (v >= 0) & (v < H)
                        if not recorta: g[:] = True; u = u + 20000; v = v + 20000; idx.append(v.astype(np.int64) * 60000 + u); continue
                        idx.append((v * W + u)[g]); dep.append(prof[k][g]); quem.append(k[g])
            if not recorta: return len(np.unique(np.concatenate(idx))) if idx else 0
            buf = np.full(W * H, -1)
            if idx: idx, dep, quem = (np.concatenate(v) for v in (idx, dep, quem)); z = np.argsort(-dep, kind='stable'); buf[idx[z]] = quem[z]
            return buf
        buf = borrifa(np.arange(len(Q))); ve = {}
        if mede:
            for nome, k in s.grupos(t, P, gp).items():
                if len(k): so = borrifa(k, False); ve[nome] = 100. * np.isin(buf, k).sum() / max(so, 1)
        s.sol_em = s.ao_sol(t, Q, tam, nn); s.claro = {nome: 100. * s.sol_em[buf[np.isin(buf, k)]].mean() for nome, k in (s.grupos(t, P, gp) if mede else {}).items() if len(k) and np.isin(buf, k).any()}
        return buf, Q, nn, np.r_[s.K, np.tile((104, 99, 96), (len(gp), 1))].astype(float), o, ve

    def desenha(s, c, t, titulo, W=640, H=360):
        buf, Q, nn, cor, o, ve = s.pinta(c, t, W, H); cor = np.clip(cor * (.24 + 1.01 * np.clip(nn @ s.sol, 0, 1) * s.sol_em)[:, None], 0, 255); hz = o.tela(o.pos + np.array([o.f[0], o.f[1], 0]) * 1e5)[1]; im = np.zeros((W * H, 3)); im[:] = (150, 185, 225); im[np.arange(W * H) // W > hz] = (88, 84, 84); im[buf >= 0] = cor[buf[buf >= 0]]; im = Image.fromarray(im.reshape(H, W, 3).astype(np.uint8)); g = ImageDraw.Draw(im)
        for a, h in ((69, 7.7), (55, 2.5), (83, 2.5)):
            q = o.tela(o.pos + 1e5 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), math.tan(math.radians(h))]))
            if q[2] > 0: g.line([(float(q[0]), float(hz)), (float(q[0]), float(q[1]))], fill=(70, 80, 130), width=3)
        bor = lambda p: 3 * 640 / W * o.borra(o.tela(np.asarray(p, float))[2]); ol = np.mean([s.ponto('olho_' + l, 'fim', t) for l in 'ED'], 0); tr = s.m(t)[s.nomes.index('provisao')][:3, 3] if 'provisao' in s.nomes else np.zeros(3); l1 = '%s  %g mm f/%g  largura no foco %.0f cm  altura %.1f cm  borrão px: olhos %.1f trouxa %.1f buraco %.1f fundo %.0f' % (titulo, c['mm'], c['abertura'], 100 * o.foco * o.W / o.F, 100 * (o.pos[2] - float(s.chao.altura(*o.pos[:2], t))), bor(ol), bor(tr), bor((0, 0, -.01)), bor(o.pos + o.f * 1e4)); l2 = 'à vista: ' + ' '.join('%s %.0f%%' % (q, v) for q, v in ve.items()); g.text((6, 4), l1, fill=(255, 255, 0)); l3 = 'ao sol: ' + ' '.join('%s %.0f%%' % (q, v) for q, v in s.claro.items()); g.text((6, 16), l2, fill=(255, 255, 0)); g.text((6, 28), l3, fill=(255, 255, 0)); print(l1); print('   ', l2); print('   ', l3); return im


def folgas(s):
    """do começo ao fim de cada plano: menor folga até a beira do quadro (px de 1920x1080, negativo = fora) e % do tempo dentro"""
    for nome, a, b in s.C.PLANOS:
        r = {}
        for t in np.arange(a, b - 1e-6, .1):
            o = contas.Olho(s.C.camera(nome, t, s.corpo), 1920, 1080); pts = {'olho ' + l: s.ponto('olho_' + l, 'fim', t) for l in 'ED'} | {'trouxa': s.m(t)[s.nomes.index('provisao')][:3, 3]} | {'dedo ' + l: s.ponto(f'pinca_{l}_dedo', 'ponta', t) for l in 'ED'} | {'ponta ' + n: s.ponto(f'pata_{n}_dactilo', 'ponta', t) for n in ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')} | {'cova ' + n: np.array(p) for n, p in (('frente', (0, -.034, 0)), ('esquerda', (-.034, 0, 0)), ('direita', (.034, 0, 0)), ('trás', (0, .034, 0)))} | {'monte': np.array((-.066, .012, .010))}
            for q, p in pts.items(): x, y, pr = o.tela(p); r.setdefault(q, []).append(min(x, 1920 - x, y, 1080 - y) if pr > 0 else -999)
        print(nome, '| folga mínima em px e % do tempo dentro:', ', '.join('%s %.0f (%.0f%%)' % (q, min(v), 100 * np.mean(np.array(v) > 0)) for q, v in r.items()))


def confere_camera(s, q=60):
    """a câmera tem que andar sem degrau: compara a velocidade de um quadro com a do seguinte (60 por segundo) e quanto a imagem corre na tela"""
    for nome, a, b in s.C.PLANOS:
        c = [s.C.camera(nome, t, s.corpo) for t in np.arange(a, b - 1e-6, 1 / q)]; P = np.array([v['pos'] for v in c]); F = np.array([contas.Olho(v).foco for v in c]); v = np.diff(P, axis=0) * q; tela = []
        for k in range(1, len(c)):
            o0, o1 = contas.Olho(c[k - 1]), contas.Olho(c[k]); alvo = o1.pos + o1.f * o1.foco; x0, y0, _ = o0.tela(alvo); x1, y1, _ = o1.tela(alvo); tela.append((x1 - x0, y1 - y0))
        tela = np.array(tela); print('%s câmera: até %.1f cm/s; a imagem corre até %.1f px por quadro (a 60) e isso muda no máximo %.2f px de um quadro para o outro; foco de %.1f a %.1f cm' % (nome, 100 * np.linalg.norm(v, axis=1).max(), np.linalg.norm(tela, axis=1).max(), np.linalg.norm(np.diff(tela, axis=0), axis=1).max(), 100 * F.min(), 100 * F.max()))


def encaixa(pontos, az, el, mm, foco, abertura, folga=(110, 90, 90, 70), prende=None):
    """câmera na direção (az, el) graus a partir do assunto que enquadra todos os `pontos` com folga (esquerda, direita, cima, baixo) em px de 1080, o mais perto possível. prende = altura fixa"""
    pontos = np.asarray(pontos, float); d = np.array([math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))]); centro = pontos.mean(0); dist = .2; E_, D_, C_, B_ = folga
    for _ in range(60):
        pos = centro + d * dist; o = contas.Olho(dict(pos=tuple(pos), alvo=tuple(centro), mm=mm, foco=foco, abertura=abertura), 1920, 1080); x, y, pr = o.tela(pontos); lx, ly = (x.max() - x.min()) / (1920 - E_ - D_), (y.max() - y.min()) / (1080 - C_ - B_); cx, cy = (x.max() + x.min()) / 2 - (960 + (E_ - D_) / 2), (y.max() + y.min()) / 2 - (540 + (C_ - B_) / 2); r, u = o.R[:, 0], o.R[:, 1]; centro = centro + (r * cx - u * cy) * dist / o.F * .9; dist *= 1 + .7 * (max(lx, ly) - 1)
    return dict(pos=tuple(pos.round(4)), alvo=tuple(centro.round(4)), mm=mm, foco=tuple(foco), abertura=abertura), (lx, ly)


if __name__ == '__main__':
    mov, esq, pasta, cams, saida = sys.argv[1:6]; s = Cena(mov, esq, pasta, cams); pedidos = [int(v) for v in (sys.argv[6] if len(sys.argv) > 6 else '8,45,118,125,160,250,262,319,370,385,480,598').split(',')]; colunas = int(sys.argv[7]) if len(sys.argv) > 7 else 3; planta = lambda t: next((n for n, a, b in s.C.PLANOS if a <= t + 1e-6 < b), s.C.PLANOS[-1][0])
    folgas(s); confere_camera(s); im = [s.desenha(s.C.camera(planta((f - 1) / 30), (f - 1) / 30, s.corpo), (f - 1) / 30, f'{planta((f - 1) / 30)} q{f}') for f in pedidos]; F = Image.new('RGB', (colunas * 640, -(-len(im) // colunas) * 360))
    for i, q in enumerate(im): F.paste(q, (i % colunas * 640, i // colunas * 360))
    F.save(saida, quality=88)
