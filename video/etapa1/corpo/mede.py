# mede.py <quais: todos ou lista D1,garra_E,...> <vistas: sim/nao>: pontas, comprimento, raio por fatia, e closes com regua ao longo do membro
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
from malha import *
import membros as mb
from PIL import Image, ImageDraw
arg = argumentos(); quais = arg[0] if arg else 'todos'; vistas = len(arg) > 1 and arg[1] == 'sim'
z = np.load(PH + '/corpo_base_v0.npz'); V, F, U, M, pelo = z['V'].astype(float), z['F'].astype(int), z['U'].astype(float), z['M'].astype(int), z['pelo'].astype(bool)
Fc = F[~pelo]; G = grafo(V, Fc)
_, cr = normais(V, Fc); ar = np.linalg.norm(cr, axis=1) / 2; area = sum(np.bincount(Fc[:, k], ar / 3, len(V)) for k in range(3))
topo = np.flatnonzero((np.hypot(V[:, 0], V[:, 1]) < .003) & (area > 0)); src = topo[np.argmax(V[topo, 2])]
d = anda(G, src); d[area == 0] = -np.inf; diz('distancia pronta, maior mm', round(float(d.max() * 1000), 1))
pk = mb.picos(np.where(np.isfinite(d), d, -np.inf), G, .005)
print('PICOS ponto | distancia mm | encontro mm | lugar mm')
for p, v, e in pk: print('  ', p, round(v * 1000, 1), round(e * 1000, 1), (V[p] * 1000).round(1))
# ---------- nome de cada ponta ----------
# pata e pinca: pico com mais de 20 mm de subida. olho: pico perto da frente, acima do casco
tam = [(p, v, e) for p, v, e in pk if v - e > .018 and e > 0]
pat = []; gar = []; olh = []
for p, v, e in pk:
    x, y, zc = V[p]
    if v - e < .006 or e == 0 and v < .03: continue
    (olh if (zc > .005 and y < -.015 and abs(x) < .04) else gar if (y < -.012 and abs(x) > .03) else pat).append((p, v, e))
print('pata', len(pat), 'garra', len(gar), 'olho', len(olh))
sai = {}
for l, sx in (('E', 1), ('D', -1)):
    q = sorted([t for t in pat if V[t[0], 0] * sx > 0 and t[1] - t[2] > .025], key=lambda t: -t[1])[:4]
    # ordem da frente para tras pelo lugar da RAIZ (ponto de encontro com o corpo)
    r = []
    for p, v, e in q:
        reg = mb.regiao(G, d, p, max(e + .002, .045)); base = reg & (d < max(e, .045) + .008); r.append((float(V[base, 1].mean()), p, v, e, int(reg.sum())))
    r.sort()
    for i, (yb, p, v, e, n) in enumerate(r): sai['pata_%s%d' % (l, i + 1)] = dict(ponta=int(p), d=v, encontro=e, yraiz=yb, pontos=n)
    for p, v, e in gar:
        if V[p, 0] * sx > 0: sai.setdefault('garra_' + l, dict(pontas=[]))['pontas'].append((int(p), v, e))
    for p, v, e in olh:
        if V[p, 0] * sx > 0: sai.setdefault('olho_' + l, dict(pontas=[]))['pontas'].append((int(p), v, e))
for a, b in sai.items(): print('MEMBRO', a, b)
json.dump(sai, open(SA + '/membros.json', 'w'), indent=1)

# ---------- perfil ----------
ims = [bpy.data.images['krav_cor_%d' % i] for i in range(2)]; px = []
for im in ims:
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); px.append(a.reshape(im.size[1], im.size[0], 4)[:, :, :3].copy())
C = cor_por_ponto(len(V), F, U, M, px); del px; lum = C @ [.3, .59, .11]
A = media_vizinho(len(V), Fc); rel, _ = relevo(V, Fc, A, 25)
ob = bpy.data.objects['krav_base']; ob.hide_render = True; c = bpy.context.scene; c.render.engine = 'CYCLES'; c.cycles.device = 'CPU'; luzes()
foto = [bpy.data.materials['casca%d' % i] for i in range(2)]
perfis = {}
def grafico(nome, f, L):
    W, H = 1500, 420; im = Image.new('RGB', (W, H), (250, 250, 250)); dr = ImageDraw.Draw(im); fo = fonte(14)
    X = lambda s: 40 + (W - 60) * s / (L * 1000); s = f['s'] * 1000
    for k in range(0, int(L * 1000) + 1, 5):
        dr.line([(X(k), 0), (X(k), H)], fill=(215, 215, 215)); dr.text((X(k) + 2, H - 18), str(k), fill=(0, 0, 0), font=fo)
    curvas = [(f['R'][:, 0] * 1000, (200, 30, 30), 'raio maior', H - 30, 30), (f['R'][:, 1] * 1000, (30, 90, 200), 'raio menor', H - 30, 30), (f['lum'] * 10, (30, 30, 30), 'claro x10', H - 30, 30), (f['dobra'] / 6, (20, 150, 60), 'dobra em 3 mm /6', H - 30, 30), (f['sulco'] * 1e4, (200, 140, 0), 'relevo x1e4', H - 200, 30)]
    for j, (y, cor, n, b0, esc) in enumerate(curvas):
        pts = [(X(a), b0 - v * esc) for a, v in zip(s, y)]; dr.line(pts, fill=cor, width=2); dr.text((60 + 190 * j, 4), n, fill=cor, font=fo)
    dr.text((W - 200, 4), nome, fill=(0, 0, 0), font=fonte(18)); return im
graf = []
lista = [a for a in sai if not a.startswith('olho')]
for nome in lista:
    m = sai[nome]; tips = [m['ponta']] if 'ponta' in m else [p for p, _, _ in sorted(m['pontas'], key=lambda t: -t[1])]
    L = (m['d'] - .038) if 'ponta' in m else (m['pontas'][0][1] - .03)
    s = anda(G, tips[0], L + .02)
    enc = m['encontro'] if 'ponta' in m else m['pontas'][0][2]
    reg = mb.regiao(G, np.where(np.isfinite(s), -s, -np.inf), tips[0], -L) if False else np.isfinite(s)
    f = mb.fatias(V, area, np.where(np.isfinite(s), s, 9), L, .0005, reg)
    b = np.clip((np.where(np.isfinite(s), s, 9) / .0005).astype(int), 0, len(f['s'])); nb = len(f['s'])
    f['lum'] = np.bincount(b, area * lum, nb + 1)[:nb] / (np.bincount(b, area, nb + 1)[:nb] + 1e-20); f['sulco'] = np.bincount(b, area * rel, nb + 1)[:nb] / (np.bincount(b, area, nb + 1)[:nb] + 1e-20)
    T = f['T']; k = 6; do = np.zeros(nb); do[k:-k] = np.degrees(np.arccos(np.clip((T[2 * k:] * T[:-2 * k]).sum(1), -1, 1))); f['dobra'] = do
    perfis[nome] = {a: np.round(np.asarray(f[a]), 6).tolist() for a in ('s', 'C', 'R', 'volta', 'lum', 'sulco', 'dobra')}; perfis[nome]['ponta'] = tips
    graf.append(grafico(nome, f, L)); diz(nome, 'comprimento olhado mm', round(L * 1000, 1))
json.dump(perfis, open(SA + '/perfis.json', 'w'))
folha(graf, 1, 'perfis', 2600)

# ---------- closes ----------
if vistas:
    for nome in lista:
        if quais != 'todos' and nome not in quais.split(','): continue
        m = sai[nome]; f = perfis[nome]; Cc = np.array(f['C']); L = f['s'][-1]; s = anda(G, f['ponta'][0], L + .002); dentro = np.isfinite(s)
        fc = dentro[F].all(1); o = faz_malha('so_' + nome, V, F[fc], U[fc], M[fc], foto)
        P = V[dentro & (area > 0)]; cen = (P.min(0) + P.max(0)) / 2; q = P - P.mean(0); l, v = np.linalg.eigh(q.T @ q)
        e1, e2, e3 = v[:, 2], v[:, 1], v[:, 0]; cima = np.array([0, 0, 1.]); tam = np.linalg.norm(P - cen, axis=1).max() * 2.02; out = []
        for r, (olho, rot) in enumerate([(e3, 'plano da pata, lado A'), (-e3, 'lado B'), (e2, 'de cima do plano'), (-e2, 'de baixo do plano')]):
            up = cima if abs(olho @ cima) < .9 else np.array([0, 1., 0]); pix = camera_orto(cen, olho, up, tam, (1300, 1300), 1.0); im = Image.open(fotografa('c', 16)).convert('RGB'); dr = ImageDraw.Draw(im)
            for k in range(0, len(Cc), 4):
                u, w = pix(Cc[k]); g5 = k % 10 == 0
                dr.ellipse([u - 2, w - 2, u + 2, w + 2], fill=(255, 255, 0) if g5 else (0, 255, 255))
                if k % 20 == 0: dr.text((u + 5, w - 9), '%d' % round(k * .5), fill=(255, 255, 0), font=fonte(17), stroke_width=2, stroke_fill=(0, 0, 0))
            dr.text((10, 8), '%s, %s, 1 mm = %.1f pontos' % (nome, rot, 1300 / tam / 1000), fill=(255, 255, 255), font=fonte(20)); out.append(im)
        folha(out, 2, 'closes_' + nome, 2000, 86); o.hide_render = True; diz('closes', nome)
diz('fim')
