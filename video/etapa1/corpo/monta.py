# monta.py <pecas.npz> <saida.blend> [pecas so de: pata_D1,pinca_E,... | tudo]: junta as pecas rigidas com copo, pele de junta e tres pesos de malha
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import junta as jt, recorte as rc, esqueleto as eq, krav
from malha import cor_por_ponto
import acaba
arq, saida = argumentos()[:2]; quais = argumentos()[2] if len(argumentos()) > 2 else 'tudo'
PESOS = json.load(open(AQUI + '/ajustes.json'))['pesos']; AJ = json.load(open(AQUI + '/ajustes.json'))
P = eq.le(PH + '/' + arq); z = np.load(PH + '/' + arq); cor2 = z['cor2'].astype(np.float32) / 255
J = json.load(open(AQUI + '/juntas.json')); b0 = np.load(PH + '/corpo_base_v0.npz')['V']; J['_pontas'] = eq.pontas(J, b0)
esq, tab = eq.monta(P, J); pc = esq['pecas']


def limites(n):
    """limite escrito a mao por tipo de peca: 'pata_1_mero' vale para os dois lados"""
    k = re.sub(r'_[ED](\d?)', lambda m: '_' + m.group(1) if m.group(1) else '', n); return AJ['limites'].get(n) or AJ['limites'].get(k)


for n in pc:
    if pc[n]['eixos']: pc[n]['limites'] = limites(n) or pc[n]['limites']   # numero mais estreito, achado na prova de fresta
if quais != 'tudo':
    q = quais.split(','); pc = esq['pecas'] = {n: p for n, p in pc.items() if n == 'corpo' or any(n.startswith(x) for x in q)}
esq['poses'] = AJ.get('poses', {}); esq = krav.le_esqueleto(esq); diz('esqueleto', len(pc), 'pecas')

# imagens e materiais
def mistura(nome, img):
    m = bpy.data.materials.get(nome) or material(nome, img, rug=.55); return m


if 'krav_cor_2' not in bpy.data.images:
    im = bpy.data.images.new('krav_cor_2', cor2.shape[1], cor2.shape[0], alpha=False); px = np.ones((*cor2.shape[:2], 4), np.float32); px[..., :3] = cor2; im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
IM = [bpy.data.images['krav_cor_%d' % i] for i in range(3)]; MAT = [mistura('krav_foto_%d' % i, IM[i]) for i in range(3)]


def material_dobra():
    """couro fosco, escuro no fundo, com ruga paralela a beira"""
    m = bpy.data.materials.new('krav_dobra'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'dobra_cor'; t.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; b.inputs['Specular IOR Level'].default_value = .25
    uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 1.5, 1); w = t.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.; w.inputs['Detail'].default_value = 3.; w.inputs['Distortion'].default_value = .6; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.; bp.inputs['Distance'].default_value = .00022
    t.links.new(uv.outputs[0], mp.inputs['Vector']); t.links.new(mp.outputs[0], w.inputs['Vector']); t.links.new(w.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); return m


DOB = material_dobra(); im_np = [np.array(0)] * 3
for i in range(3): w, h = IM[i].size; px = np.empty(w * h * 4, np.float32); IM[i].pixels.foreach_get(px); im_np[i] = px.reshape(h, w, 4)[..., :3]
base = bpy.data.objects.get('krav_base')
if base: bpy.data.objects.remove(base)
diz('imagens')


def magra(n, alvo):
    """a casca da peca com 'alvo' triangulos, com a foto no lugar"""
    p = P[n]; o = faz_malha('_' + n, p['V'], p['F'], p['U'], p['M'], MAT)
    if alvo < len(p['F']):
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = alvo / len(p['F']); m.use_collapse_triangulate = True
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); velho = o.data; o.data = me; bpy.data.meshes.remove(velho); o.modifiers.clear()
    o.matrix_world.identity(); r = le_malha(o); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r


def parentes(n): return [f for f in pc if pc[f].get('pai') == n]


for n in pc:   # tocos de cerda rasgada viram casca lisa (a pele poe cerda de verdade)
    lim = AJ['lima_mm'].get(n.split('_')[0] + '_' + n.split('_')[-1], AJ['lima_mm'].get(n.split('_')[0])) if n in P else None   # dente da pinca e ponta da pata sao de verdade: ficam
    if lim:
        pt = [np.array(pc[n]['ponta'])] if 'ponta' in pc[n] else []; P[n]['V'], k = acaba.lima(P[n]['V'], P[n]['F'], lim / 1000, pt, so_fora=n == 'corpo')
        if k: diz('lima', n, k, 'pontos')
        if n == 'corpo': P[n]['V'], k = acaba.lima(P[n]['V'], P[n]['F'], .3e-3, so_fora=True, onde=lambda V: (np.abs(V[:, 0]) < 4.5e-3) & (V[:, 1] < .008) & (V[:, 1] > -.030) & (V[:, 2] > .002)); diz('lima do sulco das costas', k); P[n]['V'], k = acaba.lima(P[n]['V'], P[n]['F'], .2e-3, onde=lambda V: (np.hypot(V[:, 0], V[:, 1] + .027) < 4e-3) & (V[:, 2] > 0)); diz('furo da ponta do sulco', k)   # os dentes rasgados da beira do sulco
BEIRA = {}   # centro de cada junta na malha cheia, para reconhecer o laco depois de emagrecer
for n in pc:
    if pc[n].get('pai') and not n.endswith('_base') and n != 'abdome': BEIRA[n] = jt.laco(eq.beira(P, n, pc[n]['pai']))

for n in P:
    if n not in pc: continue
    if n.startswith('pata') and n.endswith('_mero'):   # lingua da raiz do mero que passa para tras da junta: com a pata levantada ela pendurava embaixo do corpo
        pv = np.array(pc[n]['pivo']); e = jt.uni(np.array(pc[n[:-4] + 'carpo']['pivo']) - pv); l = min((l for l in rc.voltas_da_borda(P[n]['F']) if len(l) > 20), key=lambda l: np.linalg.norm(P[n]['V'][l].mean(0) - BEIRA[n][0])); h = (P[n]['V'][l] - pv) @ e; corte = max(np.median(h) - 5e-4, -5e-4)
        f_ = (P[n]['V'].astype(float) - pv) @ e - corte; V2, F2, cs, _, lado, _ = rc.parte_triangulos(P[n]['V'].astype(float), P[n]['F'], {'U': P[n]['U'], 'M': P[n]['M']}, f_); u_, i_ = np.unique(F2[lado], return_inverse=True); diz('lingua', n, 'beira de %.2f a %.2f mm, corte em %.2f, sairam %d faces' % (h.min() * 1e3, h.max() * 1e3, corte * 1e3, (~lado).sum())); P[n].update(V=V2[u_], F=i_.reshape(-1, 3), U=cs['U'][lado], M=cs['M'][lado])
    k = acaba.sem_lasca(P[n])
    if k: diz('lasca solta', n, k, 'faces')
    if n.startswith(('pata', 'pinca')): P[n]['V'] = acaba.beiras_lisas(P[n]['V'], P[n]['F'])


def secao(n, p0, e):
    """corte plano da peca fechada: laco no sentido das faces do lado de la"""
    V, F = P[n]['V'].astype(float), P[n]['F']; V2, F2, _, _, lado, _ = rc.parte_triangulos(V, F, {}, (V - p0) @ e); ls = rc.voltas_da_borda(F2[lado]); return min([V2[l] for l in ls if len(l) > 20], key=lambda q: np.linalg.norm(q.mean(0) - p0))


def objeto(n, peso, V, F, U, M, mats, atr, viva=()):
    """guarda a malha com a origem no pivo"""
    pv = np.array(pc[n]['pivo'] if n in pc else pc[n[6:]]['pivo']); nome = '%s@%s' % (n, peso); o = faz_malha(nome, V - pv, F, U, M, mats, True, {'pos_corpo': ('FLOAT_VECTOR', 'POINT', V.astype(np.float32)), **atr}); me = o.data; me.use_fake_user = True; bpy.data.objects.remove(o)
    if len(viva):
        k = set(map(tuple, np.sort(viva, 1).tolist())); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); s = np.fromiter(((min(a, b), max(a, b)) in k for a, b in e.reshape(-1, 2).tolist()), bool, len(me.edges)); me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', s)
    return me


from mathutils.bvhtree import BVHTree
zb = np.load(PH + '/corpo_base_v0.npz'); kb = ~zb['pelo'].astype(bool); INTEIRO = BVHTree.FromPolygons(zb['V'].tolist(), zb['F'][kb].tolist())


def dentro(X, folga=1e-4):
    """o ponto esta dentro do bicho inteiro, na pose do escaneamento?"""
    r = np.zeros(len(X), bool)
    for i, x in enumerate(X):
        q, nn, _, _ = INTEIRO.find_nearest(x.tolist()); r[i] = (x - np.array(q)) @ np.array(nn) < -folga
    return r


def debaixo_da(n, folga=2.5e-4):
    """como dentro(), mas a pele tambem tem de ficar debaixo da casca da propria peca: era ela que saia em lascas claras na base da pinca"""
    b = BVHTree.FromPolygons(P[n]['V'].tolist(), P[n]['F'].tolist())

    def f(X):
        r = dentro(X)
        for i, x in enumerate(X):
            q, nn, _, dd = b.find_nearest(x.tolist())
            if r[i] and dd < 1.5e-3: r[i] = (x - np.array(q)) @ np.array(nn) < -folga
        return r
    return f


FAIXA = json.load(open(AQUI + '/faixa_andar.json'))['faixa']


def sai_da_mae(n):
    """quanto cada ponto da pele tem de andar, e para onde, para nao furar a casca da mae em nenhum angulo que a cena usa (0 = nao fura)"""
    m = P[pc[n]['pai']]; b = BVHTree.FromPolygons(m['V'].tolist(), m['F'].tolist()); bd = np.concatenate([m['V'][l] for l in rc.voltas_da_borda(m['F'])]); pv, a = np.array(pc[n]['pivo']), np.array(pc[n]['eixos'][0]); lo, hi = FAIXA.get(n, pc[n]['limites'])[0]

    def f(X):
        r = np.zeros(len(X)); vai = np.zeros((len(X), 3)); no_condilo = np.linalg.norm(np.cross(a, X - pv), axis=1) < 4.5e-3   # so perto do eixo a prova e rigorosa: longe dele o rigor amassava a membrana
        for ig, g in enumerate(np.linspace(lo, hi, 13)):
            Y = jt.gira(X, pv, a, np.radians(g)); q = [b.find_nearest(y.tolist(), 5e-3) for y in Y]; i = np.array([k for k, v in enumerate(q) if v[0] is not None and (no_condilo[k] or (ig % 2 == 0 and v[3] < 3e-3))], int)
            if not len(i): continue
            Q = np.array([q[k][0] for k in i]); N = np.array([q[k][1] for k in i]); h = ((Y[i] - Q) * N).sum(1); longe = np.array([np.min(np.linalg.norm(bd - x, axis=1)) for x in Q]) > np.where(no_condilo[i], 2e-4, 4e-4); k = np.where((h > -1e-4) & longe, h + 2e-4, 0); s_ = k > r[i]; vai[i[s_]] = jt.gira(Y[i[s_]] - N[s_] * k[s_][:, None], pv, a, -np.radians(g)) - X[i[s_]]; r[i] = np.maximum(r[i], k)
        return vai
    return f


PELE = {}   # a superficie que a pele de cada filha varre: o labio da mae encosta nela
for n in P:
    if n in BEIRA and len(pc[n]['eixos']) == 1:
        l = min((l for l in rc.voltas_da_borda(P[n]['F']) if len(l) > 20), key=lambda l: np.linalg.norm(P[n]['V'][l].mean(0) - BEIRA[n][0])); X, G, _, _ = jt.saia(P[n]['V'][l].astype(float), np.array(pc[n]['pivo']), np.array(pc[n]['eixos'][0]), pc[n]['limites'][0], passo=7e-4, fundo=AJ['fundo'], margem=AJ['margem'], dentro=dentro, sai=sai_da_mae(n)); PELE[n] = BVHTree.FromPolygons(X.tolist(), G.tolist())


def labio(f, X, N):
    """quanto a beira X da mae tem de crescer para chegar na pele da filha f"""
    ate = 2.6e-3 if f.startswith('pinca') else 1.1e-3; r = np.zeros_like(X)
    for i, x in enumerate(X):
        q = PELE[f].find_nearest(x.tolist(), ate + 1e-3)
        if q[0] is not None and q[3] > 1.2e-4: d = np.array(q[0]) - x; d -= N[i] * max(d @ N[i], 0); r[i] = d * (1 - 1.2e-4 / q[3]) * min(1, ate / q[3])
    return jt.alisa_laco(r, 5)


for n in P:   # a ponta do esqueleto tem de ser o fim da malha: na E4 ela ficava antes do fim e a pata pisava fundo demais
    for campo in ('ponta', 'ponta_fixa'):
        if n in pc and campo in pc[n] and n.startswith(('pata', 'pinca')):
            velha = np.array(pc[n][campo], float); pv = np.array(pc[n]['pivo']); e = jt.uni(velha - pv); V = P[n]['V'].astype(float); perto_ = V[np.linalg.norm(V - velha, axis=1) < 6e-3]
            if n.endswith('_dactilo'): perto_ = V
            fim = perto_[int(np.argmax((perto_ - pv) @ e))]; falta = float((fim - velha) @ e) * 1e3; longe_ = float(np.linalg.norm(fim - velha)) * 1e3; muda = n.endswith('_dactilo') and longe_ > .5
            if muda: pc[n][campo] = fim.round(6).tolist()
            diz('PONTA', n, campo, 'velha', velha.round(6).tolist(), 'fim da malha', fim.round(6).tolist(), 'falta %.2f mm no eixo, %.2f mm de distancia' % (falta, longe_), 'CORRIGIDA' if muda else 'fica')


CLARO = {}   # parede de dentro de cada peca: usa o pedaco da foto da propria peca mais parecido com a membrana. Herdando o pixel da beira, que as vezes e preto, a junta dobrada parecia ter furo
for n in P:
    if n.startswith(('pata', 'pinca')):
        q = cor_por_ponto(len(P[n]['V']), P[n]['F'], P[n]['U'], P[n]['M'], im_np)[P[n]['F']]; alvo_ = np.array(AJ['cor_dobra'].get(n.split('_')[0], AJ['cor_dobra']['*']), float) * .85; i = int(np.argmin(np.abs(q - alvo_).sum(2).max(1))); CLARO[n] = (P[n]['U'][i].mean(0), P[n]['M'][i])
        if n.startswith('pinca'): diz('parede de dentro', n, 'cor', q[i].mean(0).round(2).tolist())


MATP = {k: [bpy.data.materials.new('krav_foto_' + k)] for k in PESOS if k != 'perto'}
conta = {}
for peso, alvo in PESOS.items():
    ar = {n: np.linalg.norm(np.cross(P[n]['V'][P[n]['F'][:, 1]] - P[n]['V'][P[n]['F'][:, 0]], P[n]['V'][P[n]['F'][:, 2]] - P[n]['V'][P[n]['F'][:, 0]]), axis=1).sum() / 2 for n in P}; tot = sum(len(P[n]['F']) for n in P); passo = {'perto': 7e-4, 'medio': 1.6e-3, 'multidao': 3.2e-3}[peso]; conta[peso] = {}
    for n in pc:
        if n not in P: continue
        V, F, U, M = magra(n, max(60, int(alvo['casca'] * len(P[n]['F']) / tot))); ls = rc.voltas_da_borda(F); Vs, Fs, Us, Ms, D, viva = [V], [F], [U], [M], [np.zeros(len(V))], []; nV = len(V); N = jt.ordena_normais(V, F); C = None
        cen = [V[l].mean(0) for l in ls]; de = {}
        fv = np.full(len(V), -1); cv = np.zeros(len(V), int); fv[F.ravel()] = np.repeat(np.arange(len(F)), 3); cv[F.ravel()] = np.tile([0, 1, 2], len(F))
        for i, l in enumerate(ls):
            f = min([x for x in parentes(n) if x in BEIRA] + ([n] if n in BEIRA else []), key=lambda x: np.linalg.norm(BEIRA[x][0] - cen[i]), default=None)
            if f is not None and np.linalg.norm(BEIRA[f][0] - cen[i]) < 4e-3 and len(l) > (5 if peso == 'perto' else 2) and (f not in de or len(ls[de[f]]) < len(l)): de[f] = i
        # copo atras de cada beira onde entra uma filha
        for i, l in enumerate(ls):
            f = [x for x, k in de.items() if k == i]
            if f and f[0] == n: continue
            if len(l) < 3: continue
            g = l[fv[l] >= 0]
            if f: X, G, I = jt.copo(V[l], N[l], passo=passo, labio=labio(f[0], V[l], N[l]) if f[0] in PELE and peso != 'multidao' else None, **(dict(aneis=((1.3e-4, 0.), (2.2e-4, 5e-4)), fecha=False) if n.endswith('_coxa') else {})); X, G = X[len(l):], np.where(G < len(l), l[np.minimum(G, len(l) - 1)], G - len(l) + nV); I = l[I]; novo = I[len(l):]
            else: X = np.zeros((0, 3)); G = l[jt.tampa(V[l])][:, ::-1]; I = l; novo = l[:0]
            quem = np.r_[np.arange(nV), novo] if len(novo) else np.arange(nV); pr = quem[G[:, 0]] if len(novo) else G[:, 0]; Vs.append(X); Fs.append(G); u = U[fv[pr], cv[pr]]; cl = CLARO.get(n) if f else None; Us.append(np.repeat(u[:, None], 3, 1) if cl is None else np.broadcast_to(cl[0], (len(pr), 3, 2)).astype(U.dtype)); Ms.append(M[fv[pr]] if cl is None else np.full(len(pr), cl[1], M.dtype)); D.append(np.ones(len(X))); nV += len(X); viva.append(np.stack([l, np.roll(l, -1)], 1))
            V = np.concatenate(Vs); fv = np.r_[fv, np.full(len(X), -1)]; cv = np.r_[cv, np.zeros(len(X), int)]; N = np.r_[N, np.zeros((len(X), 3))]
        F2, U2, M2 = np.concatenate(Fs), np.concatenate(Us), np.concatenate(Ms); M2 = M2 if peso == 'perto' else M2 * 0; me = objeto(n, peso, V, F2, U2, M2, MAT if peso == 'perto' else MATP[peso], {'dentro': ('FLOAT', 'POINT', np.concatenate(D).astype(np.float32)), **({'linha_das_costas': ('FLOAT', 'POINT', acaba.costas(V))} if n == 'corpo' else {})}, np.concatenate(viva) if viva else ()); conta[peso][n] = len(F2)
        # pele da junta, presa na filha
        es_ = AJ['estufa_mm'].get(n.split('_')[0], AJ['estufa_mm']['*']); CHAO = np.array(AJ['cor_dobra'].get(n.split('_')[0], AJ['cor_dobra']['*']), float)
        if not pc[n].get('pai'): continue
        ax = [np.array(a) for a in pc[n]['eixos']]; pv = np.array(pc[n]['pivo']); lm = pc[n]['limites']; c0 = cor_por_ponto(len(Vs[0]), F, U, M, im_np)
        if n in de and len(ax) == 1: l = ls[de[n]]; X, G, UV, S = jt.saia(V[l], pv, ax[0], lm[0], passo=passo, fundo=AJ['fundo'], margem=AJ['margem'], dentro=dentro, puxa=es_[0] / 1e3, larg=es_[1] / 1e3, sai=sai_da_mae(n))
        elif n in de: l = ls[de[n]]; mr = n.startswith('pata') and n.endswith('_mero'); X, G, UV, S = jt.esfera(V[l], pv, jt.laco(V[l])[1], R0=.93 * np.linalg.norm(V[l] - pv, axis=1).mean() if mr else None, mistura=20. if mr else 35., passo=passo, fundo=AJ['fundo'], dentro=dentro)
        elif n.endswith('_base'):
            e = jt.uni(np.array(pc[n[:-4] + 'mero']['pivo']) - pv); L = secao(n, pv + e * AJ['raiz_pinca'], e); c = L.mean(0); L = c + (L - c) * .96; X, G, UV, S = jt.esfera(L, pv, e, passo=passo, dentro=debaixo_da(n)); l = None
        else:
            if n != 'abdome': diz('SEM PELE', n, peso)
            continue
        cb = c0[l] if l is not None else np.tile(CHAO, (len(L), 1)); nb = len(cb); K = np.zeros((len(X), 3)); K[:nb] = cb; seg = UV[:, 0] / max(UV[:, 0].max(), 1e-9); K[nb:] = cb[np.minimum((seg[nb:] * nb).astype(int), nb - 1)]; q = np.clip(S / .0009, 0, 1)[:, None]; rg = np.random.default_rng(len(X)); K = K * .75 * (1 - q) + CHAO * q; K = np.where(K <= .04045, K / 12.92, ((np.maximum(K, .04045) + .055) / 1.055) ** 2.4)   # a cor do ponto e lida em luz linear
        u = UV[G] / 1000 * 1000; per = UV[:, 0].max(); larga = np.ptp(u[..., 0], axis=1) > per / 2; u[larga, :, 0] = np.where(u[larga, :, 0] < per / 2, u[larga, :, 0] + per, u[larga, :, 0])
        objeto('dobra_' + n, peso, X, G, u, np.zeros(len(G), int), [DOB], {'dobra_cor': ('FLOAT_COLOR', 'POINT', np.c_[K, np.ones(len(K))].astype(np.float32))}); conta[peso]['dobra_' + n] = len(G)
    if peso != 'perto':   # textura propria: a foto original nao aguenta a malha rala
        ob = {}
        for n in conta[peso]:
            if not n.startswith('dobra_'): o = bpy.data.objects.new('a', bpy.data.meshes[n + '@' + peso]); bpy.context.scene.collection.objects.link(o); ob[n] = (o, np.array(pc[n]['pivo']))
        img = acaba.assa(ob, {n: tuple(P[n][k] for k in 'VFUM') for n in ob}, {'medio': 2048, 'multidao': 1024}[peso], im_np, 'krav_cor_' + peso, diz)
        for o, _ in ob.values(): bpy.data.objects.remove(o)
        t = MATP[peso][0]; t.use_nodes = True; bs = t.node_tree.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .55; ti = t.node_tree.nodes.new('ShaderNodeTexImage'); ti.image = img; t.node_tree.links.new(ti.outputs['Color'], bs.inputs['Base Color'])
    diz('PESO', peso, 'triangulos', sum(conta[peso].values()), 'casca', sum(v for k, v in conta[peso].items() if not k.startswith('dobra')), 'dobras', sum(v for k, v in conta[peso].items() if k.startswith('dobra')))

for p_ in conta: assert set(conta[p_]) == set(conta['perto']), (p_, set(conta['perto']) - set(conta[p_]))   # todo peso tem as mesmas pecas e peles
# objetos: um por peca, com a origem na junta
for n in list(conta['perto']):
    o = bpy.data.objects.new('krav:' + n, bpy.data.meshes[n + '@perto']); o['peca'] = n; bpy.context.scene.collection.objects.link(o); o.location = pc[n if n in pc else n[6:]]['pivo']
for n in [k for k in conta['perto'] if k.startswith('dobra_')]: pc[n] = dict(pai=n[6:], pivo=pc[n[6:]]['pivo'], eixos=[], limites=[])
import pose
al = {k: v for k, v in AJ['alvos'].items()}; esq['ordem'] = krav.le_esqueleto(dict(esq))['ordem']; esq['poses'], rel = pose.calcula(esq, al); esq['corpo_na_pose'] = {k: v['corpo'] for k, v in al.items()}
for k in rel:
    for q in rel[k]: print('POSE', k, q, json.dumps(rel[k][q]))
esq.pop('ordem', None); json.dump(esq, open(SA + '/krav_esqueleto.json', 'w'), indent=1); tx = bpy.data.texts.new('krav_esqueleto.json'); tx.write(json.dumps(esq)); json.dump(conta, open(SA + '/triangulos.json', 'w'), indent=0); json.dump(tab, open(SA + '/medidas.json', 'w'), indent=0)
with open(SA + '/medidas.txt', 'w') as f: f.write('\n'.join(eq.compara(tab)))
bpy.context.scene.unit_settings.system = 'METRIC'; bpy.ops.wm.save_as_mainfile(filepath='%s/%s' % (PH, saida), compress=True); diz('fim', os.path.getsize('%s/%s' % (PH, saida)))
