"""A prova: três quadros no mesmo instante. Esquerda: a imagem real com os ossos achados por cima. Meio: o nosso boneco pela mesma câmera. Direita: o nosso de lado.
    python3 tres_quadros.py <trecho.json> <ajuste.npz> <trecho_krav.npz> <saida sem extensão> [pasta do captura2d] [lento]
Sem a pasta do captura2d (ou no dado inventado) a esquerda fica em fundo liso. O vídeo real é baixado da origem e não entra no repositório."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import bicho as B

F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
COR = dict(E=(255, 120, 40), D=(40, 170, 255))
LK, A = .08, 960


def casco():
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 20, False), np.linspace(-.5 * np.pi, .5 * np.pi, 8))
    pot = lambda c, e: np.sign(c) * np.abs(c) ** e
    X = np.stack([.5 * pot(np.cos(v), .5) * pot(np.cos(u), .8), .39 * pot(np.cos(v), .5) * pot(np.sin(u), .8) + .02, np.where(v > 0, .15, .29) * pot(np.sin(v), .8)], -1)
    X[..., 0] *= 1 - .20 * np.clip(X[..., 1] / .41, 0, 1)
    return X


CASCO = casco()


def boneco(im, k, t, olha):
    """desenha o bicho (larguras de casco) com peças grossas, de trás para a frente. olha(X) -> pontos na tela, distância, pontos por unidade"""
    d = ImageDraw.Draw(im)
    R, c = B.corpo_R(*np.radians(k['corpo'][t, 3:6])), k['corpo'][t, :3] / LK
    lev = lambda X: np.asarray(X) @ R.T + c
    P, fila = lev(k['juntas'][t] / LK), []
    for l in range(8):
        for a, (r0, r1) in enumerate(((.050, .045), (.042, .038), (.038, .028), (.022, .007))):
            fila.append((P[l, a:a + 2], r0, r1, (150, 128, 104) if l < 4 else (128, 138, 150)))
    C = lev(k['pincas'][t] / LK)
    sem_pinca = 'NAO medidas' in str(k['info'])                                 # pinça não medida não entra no desenho, para não tapar as patas
    for s in range(2):
        for a, b, r0, r1 in () if sem_pinca else ((0, 1, .07, .08), (1, 2, .09, .10), (2, 4, .05, .015), (1, 3, .09, .02)):
            fila.append((C[s, [a, b]], r0, r1, (214, 204, 190)))
        o = np.array([[1, -1][s] * .225, -.34, .06])
        fila.append((lev(np.stack([o, o + .13 * k['olhos'][t, s]])), .022, .036, (24, 24, 24)))
    L = []
    for X, r0, r1, cor in fila:
        u, z, e = olha(X)
        L.append((z.mean(), 0, u, (r0 * e[0], r1 * e[1]), cor))
    V = lev(CASCO.reshape(-1, 3))
    u, z, _ = olha(V)
    L.append((z.mean() - .05, 1, u.reshape(CASCO.shape[:2] + (2,)), z.reshape(CASCO.shape[:2]), V.reshape(CASCO.shape)))
    for _, tipo, u, r, cor in sorted(L, key=lambda x: -x[0]):
        if tipo == 0:
            (x0, y0), (x1, y1) = u
            n = np.array([y0 - y1, x1 - x0])
            n = n / (np.linalg.norm(n) + 1e-9)
            for m, k_ in ((1.6, (36, 32, 30)), (0, cor)):
                a, b = r[0] + m, r[1] + m
                d.polygon([(x0 + n[0] * a, y0 + n[1] * a), (x1 + n[0] * b, y1 + n[1] * b), (x1 - n[0] * b, y1 - n[1] * b), (x0 - n[0] * a, y0 - n[1] * a)], fill=k_)
                d.ellipse((x0 - a, y0 - a, x0 + a, y0 + a), fill=k_)
                d.ellipse((x1 - b, y1 - b, x1 + b, y1 + b), fill=k_)
        else:
            f = []
            for i in range(u.shape[0] - 1):
                for j in range(u.shape[1]):
                    ix = [(i, j), (i, (j + 1) % u.shape[1]), (i + 1, (j + 1) % u.shape[1]), (i + 1, j)]
                    q = np.cross(cor[ix[1]] - cor[ix[0]], cor[ix[3]] - cor[ix[0]]) + np.cross(cor[ix[2]] - cor[ix[1]], cor[ix[3]] - cor[ix[2]])
                    f.append((np.mean([r[x] for x in ix]), [tuple(u[x]) for x in ix], .5 + .5 * abs(q[2]) / (np.linalg.norm(q) + 1e-9)))
            for _, pol, lz in sorted(f, key=lambda x: -x[0]):
                d.polygon(pol, fill=tuple(int(x * lz) for x in (184, 172, 158)))


def chao(im, olha, centro, passo=.25, n=14):
    """quadriculado fixo no mundo: se a pata escorregar, aparece"""
    d = ImageDraw.Draw(im)
    c = np.floor(np.asarray(centro) / passo) * passo
    for a in range(-n, n + 1):
        for e in (0, 1):
            X = np.zeros((30, 3))
            X[:, e], X[:, 1 - e] = c[e] + a * passo, c[1 - e] + np.linspace(-n, n, 30) * passo
            u, z, _ = olha(X)
            if z.min() > .3:
                d.line([tuple(x) for x in u], fill=(150, 152, 156) if round(X[0, e] / passo) % 4 == 0 else (186, 188, 190), width=2 if round(X[0, e] / passo) % 4 == 0 else 1)


def roda(js, aj, kr, saida, pasta=None, lento=2):
    D, a, k = json.load(open(js)), np.load(aj), np.load(kr)
    q, g, uv, tela, fps, qps = a['q'], a['g'], a['uv'], a['tela'], float(a['fps']), float(k['qps'])
    info, W = json.loads(str(k['info'])), int(tela[0])
    esc = A / W
    Hh = int(round(tela[1] * esc / 2)) * 2
    FR = None
    if pasta and not str(D['video']).startswith('inventado'):
        sys.path.insert(0, pasta)
        import comum
        nome = next(n for n, f in comum.FONTES.items() if n == D['video'] or f['url'] == D['video'])
        FR, _ = comum.quadros(nome, float(D['t0']), float(D['t0']) + len(q) / fps, A)
    s, cr = info['passo'], q[:, 6:9]
    lado = np.median(q[:, 11])
    frente = np.array([np.sin(lado), -np.cos(lado)])                            # para onde ele olha
    meio, T = [], len(k['corpo'])
    ck = k['corpo'][:, :3] / LK
    larg = max(3.6, np.ptp(ck[:, :2] @ [np.cos(lado), np.sin(lado)]) + 3.4)
    alvo = np.r_[.5 * (ck[:, :2].max(0) + ck[:, :2].min(0)), .30]
    olho = np.r_[alvo[:2] + frente * 9., 1.3]
    z = alvo - olho
    z /= np.linalg.norm(z)
    x = np.cross(z, [0, 0, 1.])
    x /= np.linalg.norm(x)
    E = np.stack([x, np.cross(z, x), z])

    def de_lado(X):
        Y = (X - olho) @ E.T
        f = A * 9. / larg
        return np.array([A / 2, Hh * .62]) + f * Y[..., :2] / Y[..., 2:], Y[..., 2], f / Y[..., 2]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{3 * A}x{Hh + 40}', '-r', f'{qps / 2 / lento:.4f}', '-i', '-',
                          '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida + '.mp4'], stdin=subprocess.PIPE)
    folha = []
    guarda = set(np.linspace(0, T - 2, 8).astype(int) // 2 * 2)
    for t in range(0, T, 2):                                                     # 60 por segundo, mostrado em câmera lenta
        tf = t / qps
        i = min(len(q) - 1, int(round(tf * fps)))
        I = Image.fromarray(FR[min(i, len(FR) - 1)]).convert('RGB') if FR is not None else Image.new('RGB', (A, Hh), (206, 200, 190))
        d = ImageDraw.Draw(I)
        u = uv[i] * esc
        ve = a['conf'][i]
        for l in range(8):
            cor = COR[B.PATAS[l][0]]
            J = [tuple(x) for x in u[9 + 5 * l:14 + 5 * l]]
            d.line(J, fill=cor if ve[l] > .25 else (150, 150, 150), width=3 if ve[l] > .25 else 1)
            for x in J[1:]:
                d.ellipse((x[0] - 3, x[1] - 3, x[0] + 3, x[1] + 3), fill=(255, 255, 255))
            if a['pis'][i, l] >= 0:
                d.ellipse((J[4][0] - 7, J[4][1] - 7, J[4][0] + 7, J[4][1] + 7), outline=(30, 255, 90), width=3)
        for c in range(2):
            J = [tuple(x) for x in u[49 + 5 * c:54 + 5 * c]]
            for m in ((0, 1, 2, 4), (1, 3)):
                d.line([J[y] for y in m], fill=(255, 240, 60) if ve[8 + c] > .25 else (150, 150, 150), width=2)
            d.line([tuple(x) for x in u[5 + 2 * c:7 + 2 * c]], fill=(255, 60, 200), width=2)
        d.line([tuple(u[j]) for j in (0, 4, 1, 3, 2, 0)], fill=(255, 255, 255), width=2)
        # a mesma câmera; como o nosso anda menos, ela desliza junto com ele e o chão dele também
        qt = np.array([np.interp(tf, np.arange(len(q)) / fps, q[:, m]) for m in range(9)])
        cam = qt[:6].copy()
        cam[3:5] += ck[t, :2] - qt[6:8]
        gg = g.copy()

        def mesma(X):
            R, C = B.camera(cam, gg)
            Y = (X - C) @ R.T
            f = np.exp(gg[2]) * esc
            return np.array([A / 2, Hh / 2]) + f * Y[..., :2] / np.maximum(Y[..., 2:], .05), Y[..., 2], f / np.maximum(Y[..., 2], .05)
        M, S = Image.new('RGB', (A, Hh), (206, 208, 210)), Image.new('RGB', (A, Hh), (206, 208, 210))
        chao(M, mesma, ck[t, :2])
        boneco(M, k, t, mesma)
        chao(S, de_lado, alvo[:2])
        boneco(S, k, t, de_lado)
        for l in range(8):
            if k['apoio'][t, l]:
                for im, o in ((M, mesma), (S, de_lado)):
                    x, y = o(k['ponta'][t, l][None] / LK)[0][0]
                    ImageDraw.Draw(im).ellipse((x - 5, y - 2, x + 5, y + 3), outline=(0, 150, 50), width=2)
        Q = Image.new('RGB', (3 * A, Hh + 40), (18, 18, 20))
        for j, (im, tx) in enumerate(((I, 'filmado, ossos achados (cinza = não visto; anel = apoiada)'), (M, 'Krávi, mesma câmera'), (S, 'Krávi, de lado'))):
            Q.paste(im, (j * A, 40))
            ImageDraw.Draw(Q).text((j * A + 10, 8), tx + (f'   {float(D["t0"]) + tf:.2f} s' if j == 0 else ''), font=F(20), fill=(240, 240, 240))
        p.stdin.write(Q.tobytes())
        if t in guarda:
            folha.append(Q.resize((1920, int((Hh + 40) * 1920 / (3 * A))), Image.LANCZOS))
    p.stdin.close()
    p.wait()
    h = folha[0].size[1]
    G = Image.new('RGB', (1920, h * len(folha)))
    for i, f in enumerate(folha):
        G.paste(f, (0, i * h))
    G.save(saida + '.jpg', quality=84)


if __name__ == '__main__':
    roda(*sys.argv[1:5], *(sys.argv[5:6]), **({'lento': float(sys.argv[6])} if len(sys.argv) > 6 else {}))
