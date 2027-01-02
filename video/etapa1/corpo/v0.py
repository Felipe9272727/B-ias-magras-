# v0.py: junta, solda, limpa a poeira, nivela, poe na escala e na origem do contrato. Numeros de mao em v0_ajuste.json
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
AJ = json.load(open(AQUI + '/v0_ajuste.json'))
c = vazio()
bpy.ops.import_scene.gltf(filepath=PH + '/convexus.glb')
VV, FF, UU, MM, n, mats = [], [], [], [], 0, []
for o in sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name):
    nm = o.data.materials[0].name
    if 'Q11299' not in nm: continue
    if nm not in mats: mats.append(nm)
    V, F, U, M = le_malha(o); VV.append(V); FF.append(F + n); UU.append(U); MM.append(np.full(len(F), mats.index(nm))); n += len(V)
V, F, U, M = np.concatenate(VV), np.concatenate(FF), np.concatenate(UU), np.concatenate(MM)
cru = len(V)
V, F = solda(V, F)
ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); F, U, M = F[ok], U[ok], M[ok]
diz('pontos', cru, '->', len(V), 'faces', len(F), 'degeneradas', int((~ok).sum()))

# ---------- poeira: ilhas soltas. Pelo que encosta na casca fica; o que flutua sai ----------
k, lab = ilhas(len(V), F)
nf = np.bincount(lab[F[:, 0]], minlength=k); pr = int(np.argmax(nf)); arv = cKDTree(V[lab == pr])
tira = np.zeros(k, bool); conta = {'pelo_que_ficou': [0, 0], 'pelo_flutuando': [0, 0], 'poeira': [0, 0]}; maior = 0
for i in range(k):
    if i == pr or nf[i] == 0: continue
    p = V[lab == i]; q = p - p.mean(0); s = np.sqrt(np.maximum(np.linalg.eigvalsh(q.T @ q / len(p)), 0))[::-1]
    comprido = s[0] > 3 * max(s[1], 1e-9); perto = arv.query(p)[0].min() < AJ['pelo_encostado']
    t = 'poeira' if not comprido else 'pelo_que_ficou' if perto else 'pelo_flutuando'
    tira[i] = t != 'pelo_que_ficou'; conta[t][0] += 1; conta[t][1] += int(nf[i]); maior = max(maior, int(nf[i]))
print('ILHAS fora do corpo', k - 1, '(ilhas, faces):', conta, 'maior ilha', maior, 'faces')
fica = ~tira[lab[F[:, 0]]]; F, U, M = F[fica], U[fica], M[fica]
us = np.unique(F); novo = np.full(len(V), -1); novo[us] = np.arange(len(us)); V, F = V[us], novo[F]; lab = lab[us]
pelo = (lab[F[:, 0]] != pr)

# ---------- simetria: plano que leva o casco nele mesmo ----------
P = V[lab == pr]; x0, y0, z0, x1, y1, z1 = AJ['caixa_tronco']
nuc = P[(P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1) & (P[:, 2] > z0) & (P[:, 2] < z1)]
rng = np.random.default_rng(1); am = nuc[rng.choice(len(nuc), min(30000, len(nuc)), False)]; kd = cKDTree(nuc)
def plano(x):
    a = np.array([1., x[0], x[1]]); return a / np.linalg.norm(a), x[2]
def refl(p, x):
    a, d = plano(x); return p - 2 * ((p @ a) - d)[:, None] * a
x = np.array([0., 0., .015])
for it in range(80):
    r = refl(am, x); d, j = kd.query(r); s = d < np.percentile(d, 55)
    y = least_squares(lambda y: (refl(am[s], y) - nuc[j[s]]).ravel(), x, loss='soft_l1', f_scale=.02).x
    dx = np.abs(y - x).max(); x = y
    if dx < 1e-6: break
a, dd = plano(x); print('SIMETRIA normal', a.round(5), 'desvio', round(dd, 5), 'erro mediano', round(float(np.median(d)), 5), 'voltas', it)
X = a * np.sign(a[0]); Y = np.cross([0, 0, 1.], X); Y /= np.linalg.norm(Y); Z = np.cross(X, Y)
Rs = np.array([X, Y, Z])

# ---------- nivel, escala, origem ----------
(ya, za), (yb, zb) = AJ['borda_frente_yz'], AJ['borda_tras_yz']
g = math.atan2(za - zb, yb - ya); AJ['inclina'] = round(math.degrees(g), 2)
Q = V @ Rs.T; Q[:, 0] -= dd; y0, y1, z0, x0m, x1m, vao = AJ['fatia_largura']
def borda(lado):
    """em cada fatia de y, anda do casco para fora ate o primeiro vao: ali e a borda"""
    r = []
    for y in np.arange(y0, y1, .02):
        m = (Q[:, 1] >= y) & (Q[:, 1] < y + .02) & (Q[:, 2] > z0) & (Q[:, 0] * lado > x0m) & (Q[:, 0] * lado < x1m)
        q = np.sort(Q[m, 0] * lado)
        if len(q) < 4: continue
        k = np.flatnonzero(np.diff(q) > vao)
        if len(k) or q[-1] < x1m - vao: r.append((round(float(y), 2), round(float(q[k[0]] if len(k) else q[-1]), 4)))
    return r
bd, be = borda(-1), borda(1); print('BORDA direita', bd); print('BORDA esquerda', be)
auto = (max(v for _, v in bd) + max(v for _, v in be)) if bd and be else 0
print('LARGURA do casco no arquivo: medida', round(auto, 4), 'a olho', AJ['largura_a_olho'])
AJ['largura_casco'] = round(auto, 4) if abs(auto - AJ['largura_a_olho']) < .03 else AJ['largura_a_olho']; print('LARGURA usada', AJ['largura_casco'])
Rx = np.array([[1, 0, 0], [0, math.cos(g), -math.sin(g)], [0, math.sin(g), math.cos(g)]])
R = Rx @ Rs
S = V @ R.T; S[:, 0] -= dd
e = .08 / AJ['largura_casco']; o3 = np.array([0., AJ['centro_y'], AJ['centro_z']])
T = np.eye(4); T[:3, :3] = R * e; T[:3, 3] = (np.array([-dd, 0, 0]) - o3) * e
K = V @ T[:3, :3].T + T[:3, 3]
assert np.abs(K - (S - o3) * e).max() < 1e-9 and np.linalg.det(R) > .999
json.dump({'de': 'coordenada de mundo do GLB importado no Blender 4.2 (Z para cima)', 'para': 'contrato: metro, frente -Y, Z para cima, origem no centro da carapaca',
           'matriz': T.tolist(), 'escala': e, 'inclina_graus': AJ['inclina'], 'largura_casco_no_arquivo': AJ['largura_casco'],
           'texturas': mats, 'pontos': len(V), 'triangulos': len(F), 'ilhas_soltas_(quantas, faces)': conta, 'postura_natural': 'o plano zero tem a borda do casco na horizontal; vivo, o bicho fica com a frente levantada uns 20 a 25 graus'},
          open(SA + '/base.json', 'w'), indent=1)
print('CAIXA mm', (K.min(0) * 1000).round(1), (K.max(0) * 1000).round(1))

im = {m: [n.image for n in bpy.data.materials[m].node_tree.nodes if n.type == 'TEX_IMAGE'][0] for m in mats}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
foto = []
for i, m in enumerate(mats):
    im[m].name = 'krav_cor_%d' % i; f = material('casca%d' % i, im[m], rug=.5); foto.append(f)
o = faz_malha('krav_base', K, F, U, M, foto, atributos={'pelo': ('INT8', 'FACE', pelo.astype(np.int8))}); o['versao'] = 'v0'
for w in list(bpy.data.materials):
    if w not in foto: bpy.data.materials.remove(w)
for w in list(bpy.data.images):
    if w not in im.values(): bpy.data.images.remove(w)
for w in im.values():
    print('IMAGEM', w.name, tuple(w.size), w.packed_file is not None)
    if not w.packed_file: w.pack()
np.savez_compressed(PH + '/corpo_base_v0.npz', V=K.astype(np.float32), F=F.astype(np.int32), U=U.astype(np.float32), M=M.astype(np.int8), pelo=pelo)
c.unit_settings.system = 'METRIC'
bpy.ops.wm.save_as_mainfile(filepath=PH + '/corpo_base_v0.blend', compress=True)
diz('salvo', os.path.getsize(PH + '/corpo_base_v0.blend') // 1024, 'KB')

# ---------- folha com regua de 1 cm ----------
luzes(); ims = []
cen = np.array([0, .01, -.015])
for nome, olho, cima, u, v in [('frente', (0, -1, 0), (0, 0, 1), 0, 2), ('lado direito dele (-X)', (-1, 0, 0), (0, 0, 1), 1, 2), ('cima', (0, 0, 1), (0, 1, 0), 0, 1), ('baixo', (0, 0, -1), (0, 1, 0), 0, 1)]:
    px = camera_orto(cen, olho, cima, .19, (1000, 1000), 1.0); p = fotografa('f' + nome[:3], 32)
    ims.append(quadricula(p, px, cen, u, v, .01, 12, nome + ', quadro de 1 cm', (255, 240, 90)))
folha(ims, 2, 'folha_v0', 2000)
# borda do casco sozinha, para conferir nivel e largura
for lim in (.0365, .0395):
    fica = np.abs(K[F][:, :, 0]).max(1) < lim
    o2 = faz_malha('tronco', K, F[fica], U[fica], M[fica], foto); o.hide_render = True
    px = camera_orto((0, 0, 0), (-1, 0, 0), (0, 0, 1), .11, (1100, 800), 1.0); p = fotografa('t', 16)
    quadricula(p, px, (0, 0, 0), 1, 2, .005, 24, 'so |x| < %g mm, quadro de 5 mm' % (lim * 1000)).save('%s/nivel_%g.jpg' % (SA, lim * 1000), quality=86); o2.hide_render = True
diz('fim')
