"""Esboço rápido do movimento, sem Blender: desenha o boneco em cinza (peças como cápsulas) e monta folha de quadros seguidos e vídeo.
    python3 esboco.py <andar.npz> <esqueleto.json> <pasta do chao.py> <vista lado|frente|cima|tres> <saida> [folha t0 passo n] [video]"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import passos, mede, planos

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
TOM = dict(pata=(168, 160, 150), pinca=(214, 206, 196), corpo=(118, 112, 106), olho=(20, 20, 20))


def camera(vista, cam, w, h, tr=(0., 0.)):
    """devolve (olho, eixos x y z da câmera, foco em pontos)"""
    a, b, larg = cam[vista][:3]
    d = larg * 1.95
    if vista == 'lado':
        y = cam[vista][3]
        alvo, olho = np.array([a, y, b]), np.array([a, y - d, b + d * .16])
    elif vista == 'frente':
        alvo, olho = np.array([0., a, b]), np.array([-d, a - d * .10, b + d * .16])
    else:
        alvo, olho = np.array([a, b, 0.]), np.array([a, b - d * .02, d])
    anda = np.array([tr[0], 0., tr[1] if vista != 'cima' else 0.])
    alvo, olho = alvo + anda, olho + anda
    z = passos.unit(olho - alvo)
    x = passos.unit(np.cross([0, 0, 1.] if vista != 'cima' else [0, 1., 0], z))
    return olho, np.stack([x, np.cross(z, x), z]), 2 * w * 1.95


def projeta(p, cam, w, h):
    o, E, f = cam
    q = (np.asarray(p, float) - o) @ E.T
    return np.stack([w / 2 + f * q[..., 0] / -q[..., 2], h / 2 - f * q[..., 1] / -q[..., 2]], -1), -q[..., 2]


def cena(z, esq, chao, vista, w=960, h=540, t0=0., t1=99.):
    O, inf = mede.ossos(z, esq), json.loads(str(z['info']))
    pl, nomes, M, t = planos.plano(inf['plano']), [str(n) for n in z['pecas']], z['mundo'].astype(float), np.arange(len(z['mundo'])) / float(z['qps'])
    tr = planos.trilho(pl, z['corpo'].astype(float), t, t0, t1)
    # o chão quadriculado de 1 cm fica fixo no mundo; quem anda é a câmera
    lo, hi = tr[:, 0].min() - .45, tr[:, 0].max() + .45
    riscos = [(v, np.linspace(-.30, .45, 90), 0) for v in np.arange(np.floor(lo * 100), np.ceil(hi * 100) + 1) / 100]
    riscos += [(v, np.linspace(lo, hi, 160), 1) for v in np.arange(-30, 46) / 100]
    linhas = []
    for v, q, eixo in riscos:
        x, y = (np.full_like(q, v), q) if eixo == 0 else (q, np.full_like(q, v))
        linhas.append((round(v * 100) % 5 == 0, np.stack([x, y, chao.altura(x, y)], -1)))

    def chao_desenho(cam):
        im = Image.new('RGB', (w * 2, h * 2), (186, 188, 190))
        d = ImageDraw.Draw(im)
        for forte, L in linhas:
            p, prof = projeta(L, cam, w * 2, h * 2)
            if prof.max() < .05 or p[:, 0].max() < 0 or p[:, 0].min() > w * 2:
                continue
            d.line([tuple(c) for c in p[prof > .05]], fill=(150, 152, 155) if forte else (172, 174, 177), width=2 if forte else 1)
        return im
    parada = None if tr.any() else chao_desenho(camera(vista, pl['camera'], w, h))
    Mc = M[:, nomes.index('corpo')]
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 22, False), np.linspace(-.5 * np.pi, .5 * np.pi, 9))
    pot = lambda c, e: np.sign(c) * np.abs(c) ** e
    casco = np.stack([.040 * pot(np.cos(v), .5) * pot(np.cos(u), .8), .031 * pot(np.cos(v), .5) * pot(np.sin(u), .8) + .002, np.where(v > 0, .012, .0235) * pot(np.sin(v), .8)], -1)
    casco[..., 0] *= 1 - .20 * np.clip(casco[..., 1] / .033, 0, 1)
    def quadro(k):
        cam = camera(vista, pl['camera'], w, h, tr[k])
        im = parada.copy() if parada is not None else chao_desenho(cam)
        d = ImageDraw.Draw(im)
        lista = []
        for a, (p0, p1, r) in O.items():
            q, prof = projeta(np.stack([p0[k], p1[k]]), cam, w * 2, h * 2)
            lista.append((prof.mean(), 'osso', a, q, r * cam[2] / prof))
        pc = casco.reshape(-1, 3) @ Mc[k, :3, :3].T + Mc[k, :3, 3]
        q, prof = projeta(pc, cam, w * 2, h * 2)
        lista.append((prof.mean() - .004, 'casco', None, (q.reshape(casco.shape[:2] + (2,)), prof.reshape(casco.shape[:2]), pc.reshape(casco.shape)), None))
        for l in 'ED':
            n = f'olho_{l}'
            W = M[k, nomes.index(n)]
            pt = W[:3, :3] @ (np.array(esq.p[n].get('ponta', esq.p[n].get('fim'))) - np.array(esq.p[n]['pivo'])) + W[:3, 3]
            q, prof = projeta(np.stack([W[:3, 3], pt]), cam, w * 2, h * 2)
            lista.append((prof.mean() - .02, 'olho', n, q, np.array([.0016, .0032]) * cam[2] / prof))
        for o, e in inf['objetos'].items():
            W = M[k, nomes.index(o)]
            q, prof = projeta(np.array(e['bolas']) @ W[:3, :3].T + W[:3, 3], cam, w * 2, h * 2)
            lista += [(c, 'bola', o, b[None], np.array([e['grosso'] * cam[2] / c])) for b, c in zip(q, prof)]
        for prof, tipo, a, q, r in sorted(lista, key=lambda x: -x[0]):
            if tipo in ('osso', 'olho'):
                tom = TOM[a.split('_')[0]]
                sombra = 1 - .25 * np.clip((prof - min(x[0] for x in lista)) / .25, 0, 1)
                tom = tuple(int(c * sombra) for c in tom)
                (x0, y0), (x1, y1) = q
                e = passos.unit(np.array([y0 - y1, x1 - x0]) + 1e-9)
                for cor, m in (((40, 38, 36), 1.5), (tom, 0)):
                    r0, r1 = r[0] + m, r[1] + m
                    d.polygon([(x0 + e[0] * r0, y0 + e[1] * r0), (x1 + e[0] * r1, y1 + e[1] * r1), (x1 - e[0] * r1, y1 - e[1] * r1), (x0 - e[0] * r0, y0 - e[1] * r0)], fill=cor)
                    d.ellipse([x0 - r0, y0 - r0, x0 + r0, y0 + r0], fill=cor)
                    d.ellipse([x1 - r1, y1 - r1, x1 + r1, y1 + r1], fill=cor)
                if tipo == 'olho':
                    d.ellipse([x1 - r[1], y1 - r[1], x1 + r[1], y1 + r[1]], fill=(15, 15, 15))
            elif tipo == 'bola':
                x, y = q[0]
                d.ellipse([x - r[0], y - r[0], x + r[0], y + r[0]], fill=(84, 92, 60), outline=(40, 44, 28), width=3)
            else:
                Q, D, V = q
                faces = []
                for i in range(Q.shape[0] - 1):
                    for j in range(Q.shape[1]):
                        ix = [(i, j), (i, (j + 1) % Q.shape[1]), (i + 1, (j + 1) % Q.shape[1]), (i + 1, j)]
                        n = np.cross(V[ix[1]] - V[ix[0]], V[ix[3]] - V[ix[0]]) + np.cross(V[ix[2]] - V[ix[1]], V[ix[3]] - V[ix[2]])
                        nn = np.linalg.norm(n)
                        lz = .55 + .45 * abs(n[2]) / nn if nn > 1e-12 else .7
                        faces.append((np.mean([D[x] for x in ix]), [tuple(Q[x]) for x in ix], lz))
                for _, pol, lz in sorted(faces, key=lambda x: -x[0]):
                    d.polygon(pol, fill=tuple(int(c * lz) for c in (176, 168, 158)))
        return im.resize((w, h), Image.LANCZOS)
    return quadro


if __name__ == '__main__':
    arq, esqj, chao_dir, vista, saida = sys.argv[1:6]
    sys.path.insert(0, chao_dir)
    import chao
    z, esq = np.load(arq, allow_pickle=False), passos.Esqueleto(esqj)
    chao.usa(json.loads(str(z['info']))['chao'] or 'plano')
    qps, n, resto = float(z['qps']), len(z['mundo']), sys.argv[6:]
    vistas = ('lado', 'frente', 'cima') if vista == 'tres' else (vista,)
    Q = [cena(z, esq, chao, v, t0=.3, t1=n / qps - .2) for v in vistas]
    if resto and resto[0] == 'folha':
        t0, passo, m = float(resto[1]), float(resto[2]), int(resto[3])
        cel, col = (500, 281), 4
        f = Image.new('RGB', (cel[0] * col, cel[1] * (-(-m // col))), (20, 20, 20))
        for j in range(m):
            k = min(n - 1, int(round((t0 + j * passo) * qps)))
            im = Q[0](k).resize(cel, Image.LANCZOS)
            ImageDraw.Draw(im).text((6, 4), '%.3f' % (k / qps), fill=(200, 30, 0), font=F)
            f.paste(im, (j % col * cel[0], j // col * cel[1]))
        f.save(saida + '.jpg', quality=86)
    if 'video' in resto:
        W, H = (960, 540) if len(Q) == 1 else (960, 810)
        p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(int(qps)), '-i', '-', '-c:v', 'libx264', '-crf', '23', '-pix_fmt', 'yuv420p', saida + '.mp4'], stdin=subprocess.PIPE)
        for k in range(n):
            if len(Q) == 1:
                im = Q[0](k)
            else:
                im = Image.new('RGB', (W, H))
                im.paste(Q[0](k), (0, 0))
                im.paste(Q[1](k).resize((480, 270)), (0, 540))
                im.paste(Q[2](k).resize((480, 270)), (480, 540))
            p.stdin.write(im.tobytes())
        p.stdin.close()
        p.wait()
