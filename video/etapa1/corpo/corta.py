# corta.py <membros|tudo> <nome do arquivo>: recorta o bicho inteiro em pecas, fecha o que o escaneamento nao viu e guarda cada peca com os seus lacos
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import separa as sp, recorte as rc, remendo as rm, junta as jt
from malha import anda, pares
from mathutils.bvhtree import BVHTree
quais = argumentos()[0]; saida = argumentos()[1]
TODOS = ['pata_%s%d' % (l, i) for l in 'DE' for i in (1, 2, 3, 4)] + ['pinca_D', 'pinca_E', 'olho_D', 'olho_E', 'abdome']; quais = TODOS if quais == 'tudo' else quais.split(',')
z = np.load(PH + '/corpo_base_v0.npz'); k = ~z['pelo'].astype(bool)
B = sp.Bicho(z['V'].astype(float), z['F'].astype(int)[k], z['U'].astype(float)[k], z['M'].astype(int)[k], diz); diz('pronto para cortar', len(B.V), len(B.F))
cru = argumentos()[2] if len(argumentos()) > 2 and argumentos()[2].endswith('.npz') else None
if cru:   # recorte ja feito: so refaz os remendos
    z = np.load(PH + '/' + cru, allow_pickle=False); B.V, B.F, B.U, B.M, B.nome, B.nomes = z['V'], z['F'], z['U'], z['M'], z['nome'], [str(n) for n in z['nomes']]
else:
    sp.patas(B, [q for q in quais if q.startswith('pata')]); sp.pincas(B, [q for q in quais if q.startswith('pinca')]); sp.olhos(B, [q for q in quais if q.startswith('olho')])
    if 'abdome' in quais: sp.abdome(B)
    sp.arruma_ilhas(B); np.savez_compressed('%s/%s_cru.npz' % (PH, saida), V=B.V, F=B.F, U=B.U, M=B.M, nome=B.nome, nomes=np.array(B.nomes)); diz('recorte cru guardado')
imgs = [rm.le_imagem('krav_cor_%d' % i) for i in range(2)]; foto = rm.Foto(imgs); diz('fotos lidas')

# cada peca com os seus proprios pontos
P = {}
for i, n in enumerate(B.nomes):
    f = B.nome == i; u, inv = np.unique(B.F[f], return_inverse=True); P[n] = dict(V=B.V[u], F=inv.reshape(-1, 3), U=B.U[f], M=B.M[f], R=np.zeros(f.sum(), int), g=u)
dono = {}   # ponto global -> pecas que o usam
for n, p in P.items():
    for q in p['g']: dono.setdefault(int(q), set()).add(n)


def poe(p, X, F, U, M, R):
    """acrescenta pontos X (os primeiros sao o laco ja existente, indices em p) e faces"""
    p['F'] = np.r_[p['F'], F]; p['U'] = np.r_[p['U'], U]; p['M'] = np.r_[p['M'], np.full(len(F), M)]; p['R'] = np.r_[p['R'], np.full(len(F), R)]; p['V'] = X


def uv_do_ponto(p, i):
    f, c = np.argwhere(p['F'] == i)[0]; return p['U'][f][c], p['M'][f]


def fecha_miudo(n, p, maximo=7e-3):
    """lacos pequenos: pontes e buraquinhos do escaneamento que sobraram de um lado ou do outro do corte"""
    for l in rc.voltas_da_borda(p['F'])[::-1]:
        c = sp.comprimento(p['V'], l)
        if c > maximo or len(l) < 3: continue
        t = l[jt.tampa(p['V'][l])][:, ::-1]; uv, m = uv_do_ponto(p, l[0]); poe(p, p['V'], t, np.broadcast_to(uv, (len(t), 3, 2)), m, 1); diz('   fecha buraquinho em', n, 'pontos', len(l), 'mm', round(c * 1000, 1), 'em mm', (p['V'][l].mean(0) * 1000).round(1).tolist())


for n, p in P.items(): fecha_miudo(n, p)


def remenda(n, l, aresta, empurra, raio, escuro, tiro=None):
    """fecha o laco l da peca n com superficie lisa e foto espelhada"""
    p = P[n]; L = p['V'][l]; X, F = rm.enche(L[::-1], aresta); X = rm.empurra(X, F, L, empurra, raio); k = len(l); nV = len(p['V']); m = np.r_[l[::-1], np.arange(nV, nV + len(X) - k)]; real = p['R'] == 0
    uv = foto.veste(X, F, L, p['V'], p['F'][real], p['U'][real], p['M'][real], escuro, tiro); poe(p, np.r_[p['V'], X[k:]], m[F], uv, 2, 1); diz('   remendo em', n, 'laco', k, 'faces', len(F), 'area mm2', round(float(np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1).sum() / 2e-6), 1))


extra = {}
for m in [q for q in quais if q.startswith('pinca')]:
    w = m + '_mero'; ls = [l for l in rc.voltas_da_borda(P[w]['F']) if sp.comprimento(P[w]['V'], l) > .01]; g = P[w]['g']; R = [l for l in ls if np.mean(['corpo' in dono.get(int(g[q]) if q < len(g) else -1, ()) for q in l]) > .5]; assert len(R) == 1, [len(l) for l in ls]; R = R[0]
    alvo = set(g[R].tolist()); gc = P['corpo']['g']; lc = [l for l in rc.voltas_da_borda(P['corpo']['F']) if len(alvo & set(gc[l[l < len(gc)]].tolist())) > .6 * len(l)]; diz('   buraco do braco no corpo', [len(l) for l in lc]); assert len(lc) >= 1, [(len(l), round(len(alvo & set(gc[l[l < len(gc)]].tolist())) / len(l), 2)) for l in rc.voltas_da_borda(P['corpo']['F'])[:16]]
    x = -1 if m.endswith('D') else 1; tiro = [x * 49, 60, 1., 0, -1, 0, 9.]
    remenda(w, R, 6e-4, 1.1e-3, 4e-3, .92, tiro)
    for l in lc: remenda('corpo', l, 9e-4, -2.4e-3 if sp.comprimento(P['corpo']['V'], l) > .05 else -4e-4, 2.2e-3, .8, [x * 20, 21, -90, 0, 0, 1, 6.])
    p = P[w]; b = sp.Bicho(p['V'], p['F'], p['U'], p['M'], diz); R0 = p['R']; sp.ischio(b, m, R0); p0 = p
    for nome in ('mero', 'base'):
        f = b.nome == b.nomes.index('corpo' if nome == 'base' else nome); u, inv = np.unique(b.F[f], return_inverse=True); P['%s_%s' % (m, nome)] = dict(V=b.V[u], F=inv.reshape(-1, 3), U=b.U[f], M=b.M[f], R=(b.M[f] == 2).astype(int), g=-np.ones(len(u), int))
    diz(m, 'mero e base', len(P[m + '_mero']['F']), len(P[m + '_base']['F']))
if 'abdome' in quais:
    l = max([l for l in rc.voltas_da_borda(P['abdome']['F'])], key=len); g = P['abdome']['g']; alvo = set(g[l].tolist()); gc = P['corpo']['g']; lc = [x for x in rc.voltas_da_borda(P['corpo']['F']) if len(alvo & set(gc[x[x < len(gc)]].tolist())) > .6 * len(x)]
    extra['L_abdome'] = P['abdome']['V'][l].astype(np.float32)
    remenda('abdome', l, 1.0e-3, 1.0e-3, 1.6e-3, .85, [0, 17, -90, 0, 0, 1, 8.])
    for x in lc: remenda('corpo', x, 1.0e-3, -1.5e-3, 1.6e-3, .7, [20, 21, -90, 0, 0, 1, 6.])

# confere e guarda
d = {}; rel = {}
for n, p in P.items():
    e = np.sort(np.r_[p['F'][:, [0, 1]], p['F'][:, [1, 2]], p['F'][:, [2, 0]]], 1); _, ct = np.unique(e, axis=0, return_counts=True); ls = rc.voltas_da_borda(p['F'])
    rel[n] = dict(faces=len(p['F']), remendo=int((p['R'] > 0).sum()), nao_manifold=int((ct > 2).sum()), lacos=[[len(l), round(sp.comprimento(p['V'], l) * 1000, 1)] + (p['V'][l].mean(0) * 1000).round(2).tolist() for l in ls]); print('PECA', n, json.dumps(rel[n]))
    for c in 'VFUMR': d['%s_%s' % (c, n)] = p[c].astype(np.float32 if c in 'VU' else np.int32)
np.savez_compressed('%s/%s.npz' % (PH, saida), nomes=np.array(list(P)), cor2=(np.clip(foto.T, 0, 1) * 255).astype(np.uint8), **extra, **d); json.dump(rel, open('%s/corte.json' % SA, 'w'), indent=0)
from PIL import Image
Image.fromarray((np.clip(foto.T[::-1], 0, 1) * 255).astype(np.uint8)).save(SA + '/remendos.jpg', quality=88); diz('fim')
