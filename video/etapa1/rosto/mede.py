"""Medidas antes de construir: o que sobra do rosto quando se tira o que é mais fino que 2 r; olho desenrolado; olho de perto."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from blend import *
sc, kr = abre_base(); motor(12); estudio(); P, F, UV, M, pelo = base(); kr.matrix_world = VIVO; im = imagens_base(); diz('base', len(P), len(F))
F0, UV0, M0 = F[~pelo], UV[~pelo], M[~pelo]
lo = np.array([-47.03, -45.02, -6.01]); hi = np.array([47, -6, 52.]); h = .2; n = np.ceil((hi - lo) / h).astype(int) + 1; d = voxeliza(P, F0, lo, h, n); s = sinal(d, h); diz('volume', n, 'dentro', round(float(d.mean()), 3))
barro = simples('barro', (.5, .5, .5), .75); kr.hide_render = True
VIS = (('frente', (0, 0, .75), (0, -1, 0), 92), ('quartoE', (.1, 0, .75), (.8, -1, .12), 88))
for r in (.3, .5, .8):
    a = nd.gaussian_filter(abre(s, r, h), .8); V, Q = rede(a, lo, h); diz('ABRE', r, 'pontos', len(V)); o = malha(f'a{r}', para_contrato(V), Q, [barro]); o.matrix_world = VIVO
    for q in VIS: foto(f'abre{int(r * 10)}_{q[0]}', *q[1:])
    o.hide_render = True
    f = le(a, lo, h, P[F0].mean(1)); den = np.all((P[F0].mean(1) > lo + 1) & (P[F0].mean(1) < hi - 1), 1); print('RASGADO r', r, 'faces', int((den & (f > .25)).sum()), 'de', int(den.sum()))
# olho desenrolado: raios do eixo para fora
ft = Foto(P, F0, UV0, M0, im); diz('bvh')
for lado, A, B in (('E', (.67, -1.19, 1.18), (.87, -1.30, 1.64)), ('D', (-.63, -1.19, 1.20), (-.80, -1.30, 1.67))):
    A, B = np.array(A) * U, np.array(B) * U
    for _ in range(4):   # acerta o eixo pelo meio de cada fatia
        a = (B - A) / np.linalg.norm(B - A); e1 = np.array([0, -1., 0]); e1 -= a * (a @ e1); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1); L = np.linalg.norm(B - A); ph = np.linspace(-np.pi, np.pi, 48, endpoint=False); D = np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2; cs = []
        for v in np.linspace(.3, .8, 11) * L: c = A + a * v; g, q = ft.raio(np.repeat(c[None], 48, 0), D, 9); ok = g >= 0; cs.append((v, *(q[ok].mean(0))))
        cs = np.array(cs); k1 = [np.polyfit(cs[:, 0], cs[:, 1 + j], 1) for j in range(3)]; A, B = (np.array([np.polyval(k, x) for k in k1]) for x in (0, L))
    a = (B - A) / np.linalg.norm(B - A); g, q = ft.raio((B - a * 3)[None], a[None], 20); tip = q[0]; L = (tip - A) @ a; Rr = 2.6; C = A + a * (L - Rr)
    print('OLHO', lado, 'base', (A / U).round(4).tolist(), 'ponta', (tip / U).round(4).tolist(), 'eixo', a.round(4).tolist(), 'comprimento mm', round(float(L), 2))
    px = 40; nv, nf = int((L + Rr * (np.pi / 2 - 1)) * px), int(17 * px); vv = np.arange(nv) / px; ph = (np.arange(nf) + .5) / nf * 2 * np.pi - np.pi; VV, PH_ = np.meshgrid(vv, ph, indexing='ij'); th = np.clip((VV - (L - Rr)) / Rr, 0, np.pi / 2); d0 = np.cos(PH_)[..., None] * e1 + np.sin(PH_)[..., None] * e2; O = A + a * np.minimum(VV, L - Rr)[..., None]; D = d0 * np.cos(th)[..., None] + a * np.sin(th)[..., None]
    g, q = ft.raio(O.reshape(-1, 3), D.reshape(-1, 3), 9); c = srgb(ft.cor(g, q)).reshape(nv, nf, 3)[::-1]; r = np.where(g >= 0, np.linalg.norm(q - O.reshape(-1, 3), axis=1), 0).reshape(nv, nf); np.savez_compressed(f'{SAIDA}/olho_{lado}.npz', r=r[::8, ::8].astype(np.float16), A=A, tip=tip, a=a, e1=e1, e2=e2, L=L, Rr=Rr)
    from PIL import Image, ImageDraw
    I = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((nf * 2, nv * 2), 3); J = Image.fromarray((np.clip(r[::-1] / 4.5, 0, 1) * 255).astype(np.uint8)).resize((nf * 2, nv * 2)).convert('RGB')
    for z in (I, J):
        w = ImageDraw.Draw(z)
        for k in range(-180, 181, 30): x = (k + 180) / 360 * nf * 2; w.line([(x, 0), (x, nv * 2)], fill=(0, 255, 255)); w.text((x + 2, 2), str(k), fill=(255, 255, 0))
        for k in range(0, int(vv[-1]) + 1): y = nv * 2 - k * px * 2; w.line([(0, y), (nf * 2, y)], fill=(0, 255, 255) if k % 5 == 0 else (0, 110, 110)); w.text((2, y - 12), str(k), fill=(255, 255, 0))
    X = Image.new('RGB', (nf * 2, nv * 4 + 8)); X.paste(I, (0, 0)); X.paste(J, (0, nv * 2 + 8)); X.save(f'{SAIDA}/olho_{lado}.jpg', quality=90); print('RAIO por altura', lado, [(k, r[min(k * px, nv - 1)][::nf // 12].round(2).tolist()) for k in range(0, int(vv[-1]) + 1, 2)])
diz('olhos')
# de perto, na cor e com luz
kr.hide_render = False; mc = [simples(f'cor{k}', imagem=bpy.data.images[f'krav_cor_{k}'], emite=True) for k in (0, 1)]; ml = [simples(f'luz{k}', imagem=bpy.data.images[f'krav_cor_{k}'], aspero=.5) for k in (0, 1)]
from PIL import Image
for modo, mm in (('cor', mc), ('luz', ml)):
    for k in (0, 1): kr.data.materials[k] = mm[k]
    sc.view_settings.view_transform = 'Standard' if modo == 'cor' else 'AgX'; fs = []
    for lado, al in (('E', (.80, -1.25, 1.42)), ('D', (-.74, -1.25, 1.44))):
        for i, de in enumerate(((0, -1, 0), (.9, -1, .1), (-.9, -1, .1), (0, -.4, 1), (1 if lado == 'E' else -1, .25, .2), (0, 1, .5))): foto(f'_o{modo}{lado}{i}', al, de, 22, (480, 480), am=4 if modo == 'cor' else 16); fs.append(f'{SAIDA}/_o{modo}{lado}{i}.jpg')
    X = Image.new('RGB', (480 * 4, 480 * 3))
    for i, f in enumerate(fs): X.paste(Image.open(f), (i % 4 * 480, i // 4 * 480)); os.remove(f)
    X.save(f'{SAIDA}/olhos_{modo}.jpg', quality=90)
# canto de fora da órbita, boca por cima e por baixo, e o vão da antena
for k in (0, 1): kr.data.materials[k] = ml[k]
for nome, al, de, la in (('cantoE', (1.2, -1.1, 1.15), (.5, -1, .1), 24), ('cantoD', (-1.2, -1.1, 1.15), (-.5, -1, .1), 24), ('antena', (0, -1.2, 1.15), (0, -1, -.15), 34), ('bocaperto', (0, -1.3, .55), (0, -1, 0), 32), ('bocaE', (0, -1.3, .55), (.9, -1, -.1), 32)): foto(nome, al, de, la, (1400, 1000), am=20)
