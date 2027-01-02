"""Olhada rápida com as peças de verdade, sem Blender: pontos da casca com profundidade, sombra e chão quadriculado de 1 cm.
    python3 olhada.py <andar.npz> <formas.npz> <esqueleto.json> <pasta do chao.py> <saida> <folha|video> <vistas lado,frente,cima,tres4> <t0> <passo ou t1> <n> [largura da cela] [colunas]"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import passos

_f = glob.glob('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') + glob.glob(os.environ.get('PREFIX', '') + '/share/fonts/**/*.ttf', recursive=True) + glob.glob('/system/fonts/Roboto-Regular.ttf')
TOM = dict(pata=(.63, .60, .56), pinca=(.86, .82, .76), corpo=(.47, .44, .41), abdome=(.5, .47, .44), olho=(.06, .06, .06), trouxa=(.34, .38, .20))
SOL = passos.unit(np.array([-.45, -.55, .80]))
CAM = dict(lado=((0, .0, .028), (0., -1., .16), .30), frente=((0, 0., .028), (-1., -.10, .16), .25), cima=((0, .0, 0.), (0, -.05, 1.), .32), tres4=((0, -.02, .020), (-.55, -1., .55), .27))


class Visor:
    def __init__(s, arq, formas, esq, chao, w=480, h=300):
        z, f = np.load(arq, allow_pickle=False), np.load(formas)
        s.w, s.h, s.qps, s.chao, s.M, s.corpo = w, h, float(z['qps']), chao, z['mundo'].astype(float), z['corpo'].astype(float)
        nomes, inf, s.pc = [str(n) for n in z['pecas']], json.loads(str(z['info'])), []
        for n in [str(x) for x in f['nomes']]:
            if n in nomes:
                s.pc.append((nomes.index(n), (f['P_' + n] - np.array(esq.p[n]['pivo'])).astype(float), f['N_' + n].astype(float), np.array(TOM[n.split('_')[0]])))
        g = np.random.default_rng(1)
        for o, e in inf['objetos'].items():
            B, r, d = np.array(e['bolas']), e['grosso'], passos.unit(g.normal(size=(1400, 3)))
            s.pc.append((nomes.index(o), B[g.integers(0, len(B), 1400)] + d * r, d, np.array(TOM['trouxa'])))
        s.fixo, m = None, int(2 * s.qps)
        s.solo = passos.Solo(chao.altura, s.corpo[:, :2].min(0) - .32, s.corpo[:, :2].max(0) + .32)
        k = np.exp(-.5 * (np.arange(-m, m + 1) / (.5 * s.qps)) ** 2)
        s.trilho = np.stack([np.convolve(np.pad(c, m, 'edge'), k / k.sum(), 'valid') for c in s.corpo[:, :2].T], 1)

    def quadro(s, k, vista):
        alvo, de, larg = CAM[vista]
        c = s.trilho[k] if s.fixo is None else np.array(s.fixo)
        alvo = np.array(alvo) + [*c, 0]
        zc = passos.unit(np.array(de))
        xc = passos.unit(np.cross([0, 0, 1.] if vista != 'cima' else [0, 1., 0], zc))
        E, d, foco = np.stack([xc, np.cross(zc, xc), zc]), larg * 2.2, 2.2 * s.w
        olho = alvo + zc * d

        def proj(X):
            q = (X - olho) @ E.T
            return np.stack([s.w / 2 + foco * q[:, 0] / -q[:, 2], s.h / 2 - foco * q[:, 1] / -q[:, 2]], 1), -q[:, 2]
        W, N, C = [], [], []
        for i, P, n, tom in s.pc:
            R = s.M[k, i]
            W.append(P @ R[:3, :3].T + R[:3, 3]), N.append(n @ R[:3, :3].T), C.append(np.broadcast_to(tom, P.shape))
        W, N, C = np.vstack(W), np.vstack(N), np.vstack(C)
        a = np.asarray(s.fundo(proj, c), np.float32) / 255
        a = a.copy()
        S = W - SOL * (W[:, 2] / SOL[2])[:, None]                            # sombra no chão
        q, _ = proj(np.c_[S[:, :2], s.solo(S)])
        M = np.zeros((s.h, s.w), np.float32)
        i, j = np.round(q[:, 1]).astype(int), np.round(q[:, 0]).astype(int)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                m = (i + di >= 0) & (i + di < s.h) & (j + dj >= 0) & (j + dj < s.w)
                M[i[m] + di, j[m] + dj] = 1
        a *= (1 - .42 * M)[..., None]
        q, prof = proj(W)
        frente = (N * passos.unit(olho - W)).sum(1) > -.05
        luz = .34 + .66 * np.clip(N @ SOL, 0, 1) + .12 * np.clip(-N[:, 2], 0, 1)
        cor = np.clip(C * luz[:, None], 0, 1)
        q, prof, cor = q[frente], prof[frente], cor[frente]
        o = np.argsort(-prof)
        i, j, cor, p = np.round(q[o, 1]).astype(int), np.round(q[o, 0]).astype(int), cor[o], prof[o].astype(np.float32)
        r, D, idx = 1 if s.w < 700 else 2, np.full((s.h, s.w), 9., np.float32), np.full((s.h, s.w), -1)
        for di in range(-r, r + 1):
            for dj in range(-r, r + 1):
                m = np.flatnonzero((i + di >= 0) & (i + di < s.h) & (j + dj >= 0) & (j + dj < s.w))
                x = np.full((s.h, s.w), -1)
                x[i[m] + di, j[m] + dj] = m
                pz = np.where(x >= 0, p[x] + .0004 * (abs(di) + abs(dj)), 9.)
                t = pz < D - .0004
                D, idx = np.where(t, pz, D), np.where(t, x, idx)
        m = idx >= 0
        a[m] = cor[idx[m]]
        return Image.fromarray((np.clip(a, 0, 1) ** .9 * 255).astype(np.uint8))

    def fundo(s, proj, c):
        im = Image.new('RGB', (s.w, s.h), (176, 176, 178))
        d, u = ImageDraw.Draw(im), np.linspace(-.28, .28, 45)
        for eixo in (0, 1):
            for v in np.floor(c[eixo] * 100) / 100 + np.arange(-28, 29) / 100:
                L = np.c_[np.full(45, v), c[1] + u] if eixo == 0 else np.c_[c[0] + u, np.full(45, v)]
                q, p = proj(np.c_[L, s.solo(L)])
                d.line([tuple(x) for x in q[p > .03]], fill=(128, 130, 134) if round(v * 100) % 5 == 0 else (160, 161, 164))
        return im


if __name__ == '__main__':
    arq, formas, esqj, chao_dir, saida, modo, vistas, t0, p, n = sys.argv[1:11]
    cel, col = int(sys.argv[11]) if len(sys.argv) > 11 else 480, int(sys.argv[12]) if len(sys.argv) > 12 else 4
    sys.path.insert(0, chao_dir)
    import chao
    chao.usa(json.loads(str(np.load(arq)['info']))['chao'] or 'plano')
    V, vistas, t0, p, n = Visor(arq, formas, passos.Esqueleto(esqj), chao, cel, cel * 5 // 8), vistas.split(','), float(t0), float(p), int(n)
    F, nq = ImageFont.truetype(_f[0], 14) if _f else ImageFont.load_default(), len(V.M)
    if modo == 'folha':
        im = Image.new('RGB', (col * cel, -(-n // col) * V.h * len(vistas)))
        for a in range(n):
            k = min(nq - 1, int(round((t0 + a * p) * V.qps)))
            for b, v in enumerate(vistas):
                q = V.quadro(k, v)
                ImageDraw.Draw(q).text((5, 3), '%.2f' % (k / V.qps), fill=(190, 20, 0), font=F)
                im.paste(q, (a % col * cel, (a // col * len(vistas) + b) * V.h))
        im.save(saida, quality=85)
    else:
        W = cel * len(vistas)
        pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{V.h}', '-r', str(int(V.qps)), '-i', '-', '-c:v', 'libx264', '-crf', '24', '-pix_fmt', 'yuv420p', saida], stdin=subprocess.PIPE)
        for k in range(int(t0 * V.qps), min(nq, int(p * V.qps))):
            im = Image.new('RGB', (W, V.h))
            for b, v in enumerate(vistas):
                im.paste(V.quadro(k, v), (b * cel, 0))
            pr.stdin.write(im.tobytes())
        pr.stdin.close(), pr.wait()
