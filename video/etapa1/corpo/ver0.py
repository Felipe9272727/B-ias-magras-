# ver0.py: olha o escaneamento cru: ilhas, emendas, simetria, e vistas com quadricula na unidade do arquivo
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
c = vazio()
bpy.ops.import_scene.gltf(filepath=PH + '/convexus.glb')
for m in bpy.data.materials:
    print('MAT', m.name, [(n.type, n.image.name, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'] if m.node_tree else None)
VV, FF, UU, MM, n = [], [], [], [], 0; mats = []
for o in sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name):
    nm = o.data.materials[0].name
    print('OBJ', o.name, len(o.data.vertices), nm, [round(x, 5) for l in o.matrix_world for x in l])
    if 'Q11299' not in nm: continue
    if nm not in mats: mats.append(nm)
    V, F, U, M = le_malha(o); VV.append(V); FF.append(F + n); UU.append(U); MM.append(np.full(len(F), mats.index(nm))); n += len(V)
V, F, U, M = np.concatenate(VV), np.concatenate(FF), np.concatenate(UU), np.concatenate(MM)
diz('cru', V.shape, F.shape, mats)
V, F = solda(V, F)
ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); print('faces degeneradas', (~ok).sum()); F, U, M = F[ok], U[ok], M[ok]
E, ce = arestas(F)
diz('soldado', V.shape, F.shape, 'arestas de borda', (ce == 1).sum(), 'de mais de 2', (ce > 2).sum())
borda = np.unique(E[ce == 1])
from scipy.spatial import cKDTree
if len(borda):
    d, _ = cKDTree(V[borda]).query(V[borda], k=2); print('vizinho mais perto entre pontos de borda', np.percentile(d[:, 1], [0, 5, 25, 50, 75]))
k, lab = ilhas(len(V), F)
nv = np.bincount(lab, minlength=k); nf = np.bincount(lab[F[:, 0]], minlength=k); ordem = np.argsort(-nf)
principal = ordem[0]
arv = cKDTree(V[lab == principal])
diz('ilhas', k, 'principal', nv[principal], nf[principal])
res = []
for i in ordem[1:]:
    p = V[lab == i]; q = p - p.mean(0); s = np.sqrt(np.maximum(np.linalg.eigvalsh(q.T @ q / max(len(p), 1)), 0))[::-1]
    dm = arv.query(p)[0].min()
    res.append((int(nv[i]), int(nf[i]), [round(float(x), 3) for x in p.mean(0)], [round(float(x), 4) for x in s], round(float(dm), 4)))
print('ILHAS pontos faces centro desvio(3 eixos) distancia_do_corpo')
for r in res[:70]: print('  ', *r)
print('total fora da principal: faces', sum(r[1] for r in res), 'ilhas', len(res))
a = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); print('comprimento de aresta (unid do arquivo)', np.percentile(a, [1, 25, 50, 75, 99]))
# area de textura por area de malha
_, cr = normais(V, F); ar = np.linalg.norm(cr, axis=1) / 2
d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2
for j in range(len(mats)): print('UV', mats[j], 'uso', au[M == j].sum(), 'pontos de textura por unidade', 4096 * np.sqrt(au[M == j].sum() / ar[M == j].sum()))
np.savez_compressed(PH + '/cru.npz', V=V, F=F, U=U, M=M, lab=lab, principal=principal)

# simetria: plano que leva o casco nele mesmo
P = V[lab == principal]
nuc = P[(np.abs(P[:, 0]) < 1.62) & (P[:, 2] > -.35) & (P[:, 1] > -1.8) & (P[:, 1] < .8)]
rng = np.random.default_rng(1); am = nuc[rng.choice(len(nuc), min(30000, len(nuc)), False)]; kd = cKDTree(nuc)
from scipy.optimize import least_squares
x = np.array([0., 0., .015])
def plano(x):
    n = np.array([1., x[0], x[1]]); return n / np.linalg.norm(n), x[2]
def refl(p, x):
    n, d = plano(x); return p - 2 * ((p @ n) - d)[:, None] * n
for it in range(60):
    r = refl(am, x); d, j = kd.query(r); s = d < np.percentile(d, 55)
    f = lambda y: ((refl(am[s], y) - nuc[j[s]])).ravel()
    y = least_squares(f, x, loss='soft_l1', f_scale=.02).x; dx = np.abs(y - x).max(); x = y
    if dx < 1e-6: break
n, dd = plano(x); diz('simetria', it, 'normal', n, 'desvio', dd, 'erro mediano', np.median(d))
# referencial simetrico: X = normal do plano, Z o mais perto do Z do arquivo
X = n * np.sign(n[0]); Y = np.cross([0, 0, 1.], X); Y /= np.linalg.norm(Y); Z = np.cross(X, Y)
R = np.array([X, Y, Z]); S = V @ R.T; S[:, 0] -= dd
print('R', R.tolist())
np.savez_compressed(PH + '/sim.npz', S=S)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
im = {m: [n.image for n in bpy.data.materials[m].node_tree.nodes if n.type == 'TEX_IMAGE'][0] for m in mats}
foto = [material('foto%d' % i, im[m]) for i, m in enumerate(mats)]
barro = material('barro', cor=(.55, .5, .45, 1), rug=.6)
ob = faz_malha('bicho', S, F, U, M, foto)
luzes()
cen = (S.max(0) + S.min(0)) / 2; cen = np.round(cen, 2); print('centro', cen, S.min(0), S.max(0))
vistas = [('frente', (0, -1, 0), (0, 0, 1), 0, 2), ('tras', (0, 1, 0), (0, 0, 1), 0, 2), ('direita_menosX', (-1, 0, 0), (0, 0, 1), 1, 2), ('esquerda_maisX', (1, 0, 0), (0, 0, 1), 1, 2), ('cima', (0, 0, 1), (0, 1, 0), 0, 1), ('baixo', (0, 0, -1), (0, 1, 0), 0, 1)]
for nome, olho, cima, u, v in vistas:
    px = camera_orto(cen, olho, cima, 7.0, (1400, 1400)); p = fotografa('v_' + nome, 16)
    quadricula(p, px, cen, u, v, .2, 25, nome + ' (unidade do arquivo, referencial simetrico)').save('%s/cru_%s.jpg' % (SA, nome), quality=86)
    diz(nome)
# so o tronco: corta as pinças fora para ver a borda do casco de lado
for lim in (1.45, 1.6, 1.75):
    fica = (np.abs(S[F]).max(1)[:, 0] < lim)
    o2 = faz_malha('tronco%g' % lim, S, F[fica], U[fica], M[fica], foto); ob.hide_render = True
    px = camera_orto((0, -.4, .7), (-1, 0, 0), (0, 0, 1), 4.0, (1400, 1100)); p = fotografa('t%g' % lim, 16)
    quadricula(p, px, (0, -.4, .7), 1, 2, .1, 40, 'lado direito, so |x| < %g' % lim).save('%s/tronco_%g.jpg' % (SA, lim), quality=86)
    if lim == 1.6:
        px = camera_orto((0, -.4, .7), (0, 0, 1), (0, 1, 0), 4.0, (1400, 1100)); p = fotografa('tc', 16)
        quadricula(p, px, (0, -.4, .7), 0, 1, .1, 40, 'cima, so |x| < %g' % lim).save('%s/tronco_cima.jpg' % SA, quality=86)
    o2.hide_render = True
diz('fim')
