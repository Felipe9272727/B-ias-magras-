# giro.py <corpo.blend> <esqueleto.json> <movimento.npz> mede | fotos | varre <pata,pata>
# mede: angulo de cada junta do movimento contra a faixa (so numeros). fotos: as patas pedidas nos instantes ruins, close da junta e quadro do filme. varre: cada junta de ponta a ponta do limite, avesso a vista e batida com os vizinhos
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import krav, junta as jt, mathutils
from PIL import Image, ImageDraw
from mathutils.bvhtree import BVHTree
import builtins
def print(*a, **k):   # o log da nuvem so guarda o fim: os numeros vao tambem para um arquivo
    builtins.print(*a, **k); open(SA + '/numeros_%s.txt' % '_'.join(x.replace('@', '') for x in argumentos()[3:5]), 'a').write(' '.join(map(str, a)) + '\n')


arq, ej, mv, oque, *resto = argumentos(); vazio(); esq = krav.le_esqueleto(ej); pc = esq['pecas']; FX = json.load(open(AQUI + '/faixa_andar%s.json' % next(('_' + x for x in resto if x in ('v2', 'v3')), '')))['faixa']
d = dict(np.load(mv, allow_pickle=False)); d['pecas'] = [str(x) for x in d['pecas']]; d['qps'] = q_ = float(d['qps']); W = d['mundo'].astype(float); AP = d['apoio'].astype(float) > .5; ix = {n: i for i, n in enumerate(d['pecas'])}; SEG = ('coxa', 'mero', 'carpo', 'propodo', 'dactilo')


def vetor(R):   # rotacao -> eixo x angulo, em graus
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); s = np.linalg.norm(v) / 2; t = np.arctan2(s, (np.trace(R) - 1) / 2); return np.degrees(v / 2 * (t / s if s > 1e-9 else 1.))


def resolve(n, R, g):   # graus de cada eixo que refazem a rotacao R
    E = pc[n]['eixos']; g = np.array(g, float); f = lambda g: jt_(E, g)
    for _ in range(30):
        r = vetor(f(g).T @ R)
        if np.abs(r).max() < 1e-4: break
        J = np.stack([vetor(f(g).T @ f(g + np.eye(len(E))[k])) for k in range(len(E))], 1); g = g + np.linalg.lstsq(J, r, rcond=None)[0]
    return g, float(np.linalg.norm(vetor(f(g).T @ R)))


def jt_(E, g):
    R = np.eye(3)
    for a, x in zip(E, g): R = R @ krav.gira(a, x)
    return R


SO = next((x[3:].split(',') for x in resto if x.startswith('so=')), SEG); resto = [x for x in resto if x not in ('v2', 'v3') and not x.startswith('so=')]
NP = ['pata_%s_%s' % (p, s) for p in krav.PATAS for s in SEG]; G = {}; pior = 0
for n in NP:
    g = np.array([np.mean(l) for l in FX[n]]); L = []
    for f in range(len(W)): g, e = resolve(n, W[f, ix[pc[n]['pai']]][:3, :3].T @ W[f, ix[n]][:3, :3], g); pior = max(pior, e); L.append(g)
    G[n] = np.array(L)
print('GIRO quadros', len(W), 'qps', q_, 'resto da conta em graus %.4f' % pior)
fora = lambda n, k: np.maximum(np.maximum(FX[n][k][0] - G[n][:, k], G[n][:, k] - FX[n][k][1]), 0)
if oque == 'mede':
    for j, p in enumerate(krav.PATAS):
        a = AP[:, j]
        for s in SEG:
            n = 'pata_%s_%s' % (p, s)
            for k in range(len(pc[n]['eixos'])):
                x = G[n][a, k]; f = fora(n, k); fa = np.where(a, f, -1); w = int(fa.argmax()); y = G[n][:, k]
                print('GIRO', n, 'eixo', k + 1, 'limite', pc[n]['limites'][k], 'faixa', FX[n][k], 'apoio %.0f a %.0f' % (x.min(), x.max()), 'tudo %.0f a %.0f' % (y.min(), y.max()), 'mediana %.0f' % np.median(x), 'fora>1 em %.0f%% do apoio, pior %.0f graus em %.2f s (%.0f)' % (100 * (f[a] > 1).mean(), max(fa.max(), 0), w / q_, G[n][w, k]))
    raise SystemExit
obj = krav.carrega(arq, 'perto'); luzes(); c = bpy.context.scene; c.render.use_persistent_data = True; diz('carregado', len(obj)); MALHA = {}
for n, o in obj.items():
    m = o.data; v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); f = np.empty(len(m.polygons) * 3, int); m.loops.foreach_get('vertex_index', f); MALHA[n] = (v.reshape(-1, 3), f.reshape(-1, 3))


def escreve(im, t, cor=(255, 255, 255)): ImageDraw.Draw(im).text((6, 4), t, fill=cor, font=fonte(17), stroke_width=2, stroke_fill=(0, 0, 0)); return im


def raio_x():
    m = bpy.data.materials.get('raio_x')
    if not m:
        m = bpy.data.materials.new('raio_x'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; g = N('ShaderNodeNewGeometry'); A = []
        for cor in ((.2, .2, .2, 1), (1, 0, 1, 1), (0, 1, 0, 1)): e = N('ShaderNodeEmission'); e.inputs[0].default_value = cor; A.append(e)
        oi = N('ShaderNodeObjectInfo'); x1, x2 = N('ShaderNodeMixShader'), N('ShaderNodeMixShader'); t.links.new(oi.outputs['Object Index'], x1.inputs[0]); t.links.new(A[1].outputs[0], x1.inputs[1]); t.links.new(A[2].outputs[0], x1.inputs[2]); t.links.new(g.outputs['Backfacing'], x2.inputs[0]); t.links.new(A[0].outputs[0], x2.inputs[1]); t.links.new(x1.outputs[0], x2.inputs[2]); s = N('ShaderNodeOutputMaterial'); t.links.new(x2.outputs[0], s.inputs[0])
    return m


def avesso(salva=None):
    vl = c.view_layers[0]; vl.material_override = raio_x(); p = fotografa('y', 3, True); vl.material_override = None; im = Image.open(p).convert('RGB'); a = np.asarray(im).astype(int)
    return int(((a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] > 200)).sum()), im


def familia(p): return [n for n in obj if 'pata_' + p in n]
def do_quadro(f): return {n: mathutils.Matrix(W[f, ix[n if n in ix else pc[n]['pai']]].tolist()) for n in obj}   # as dobras andam presas na peca filha


def da_pose(ang, corpo):   # angulos -> matriz de cada objeto
    M = krav.mundo(esq, ang, corpo); return {n: mathutils.Matrix(krav.do_objeto(esq, M, n if n in M else pc[n]['pai']).tolist()) for n in obj}


def poe(Q):
    for n, o in obj.items(): o.matrix_world = Q[n]
    bpy.context.view_layer.update()


def arvore(Q, nomes):
    V, F, b = [], [], 0
    for n in nomes: v, f = MALHA[n]; m = np.array(Q[n]); V.append(v @ m[:3, :3].T + m[:3, 3]); F.append(f + b); b += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())


VIZ = {'1': ('2',), '2': ('1', '3'), '3': ('2', '4'), '4': ('3',)}
def batidas(Q, p):   # quantos triangulos da pata cruzam o casco e as vizinhas
    eu = [n for n in familia(p) if 'coxa' not in n and n != 'dobra_pata_%s_mero' % p]; A = arvore(Q, eu); r = {'casco': len(A.overlap(arvore(Q, [n for n in ('corpo', 'abdome') if n in obj])))}
    for v in VIZ[p[1]]: r[p[0] + v] = len(A.overlap(arvore(Q, familia(p[0] + v))))
    if p[1] == '1': r['pinca'] = len(A.overlap(arvore(Q, [n for n in obj if 'pinca_' + p[0] in n])))
    return r


def chao(liga):
    o = bpy.data.objects.get('chao')
    if not o: bpy.ops.mesh.primitive_plane_add(size=6); o = bpy.context.object; o.name = 'chao'; o.data.materials.append(material('chao', cor=(.32, .31, .30, 1), rug=.9))
    o.hide_render = not liga


def lente(pos, alvo, mm, res, sensor=36.):
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in c.collection.objects: c.collection.objects.link(cam)
    c.camera = cam; cam.data.type = 'PERSP'; cam.data.lens = mm; cam.data.sensor_width = sensor; cam.data.clip_start = .005; cam.data.clip_end = 20; cam.rotation_mode = 'QUATERNION'; p = mathutils.Vector(pos); cam.location = p; cam.rotation_quaternion = (mathutils.Vector(alvo) - p).to_track_quat('-Z', 'Y'); c.render.resolution_x, c.render.resolution_y = res


if oque == 'fotos':   # fotos: D4@2.13 D4@coxa@1@-31 D2@pior E2@pior
    sys.path.append(os.environ['LUZ_PY']); import contas, cameras_a; corpo_ = contas.caminho(d); print('PLANOS', cameras_a.PLANOS); corte = len(W)
    for ped in resto:
        x = ped.split('@'); p = x[0]; j = krav.PATAS.index(p); a = AP[:, j]; J = [('pata_%s_%s' % (p, s), k) for s in SEG for k in range(len(pc['pata_%s_%s' % (p, s)]['eixos']))]
        if x[1] == 'pior': n, k = max(J, key=lambda t: np.where(a[:corte], fora(*t)[:corte], -1).max()); f = int(np.where(a[:corte], fora(n, k)[:corte], -1).argmax())
        elif x[1] == 'junta': n = 'pata_%s_%s' % (p, x[2]); k = int(x[3]) - 1; f = int(np.where(a[:corte], fora(n, k)[:corte], -1).argmax())
        elif x[1].replace('.', '').isdigit() and len(x) > 2: f = int(round(float(x[1]) * q_)); n = 'pata_%s_%s' % (p, x[2]); k = int(x[3]) - 1
        elif len(x) > 2: n = 'pata_%s_%s' % (p, x[1]); k = int(x[2]) - 1; f = int((np.abs(G[n][:corte, k] - float(x[3])) + 1000 * ~a[:corte]).argmin())
        else: f = int(round(float(x[1]) * q_)); n, k = max(J, key=lambda t: fora(*t)[f])
        t = f / q_; Q = do_quadro(f); poe(Q); rot = '%s_%.2f_%s%d' % (p, t, n.split('_')[-1], k + 1); ang = ' '.join('%s %s' % (s, '/'.join('%.0f' % v for v in G['pata_%s_%s' % (p, s)][f])) for s in SEG); print('FOTO', rot, 'apoio' if a[f] else 'no ar', '| alvo %.0f faixa %s' % (G[n][f, k], FX[n][k]), '|', ang, '| cruza', batidas(Q, p)); ims = []
        pv = np.array(Q[n].translation); C = np.array(Q['corpo'].translation); sg = np.sign(pv[0] - C[0]); pl = next(nm for nm, u, v in cameras_a.PLANOS if u <= t < v); cs = cameras_a.camera(pl, t, corpo_); chao(True)
        lente(cs['pos'], cs['alvo'], cs['mm'], (1920, 1080), contas.SENSOR); im = Image.open(fotografa('x', 48)).convert('RGB'); im.save(SA + '/filme_%s_%s.jpg' % (rot, pl), quality=91); q, _ = avesso(); print('AVESSO', rot, pl, q)
        pp = np.array(cs['pos']); ims.append(('do lugar da camera ' + pl, pp, None)); ims += [(r, pv + .3 * jt.uni(v), None) for r, v in (('por fora e de cima', (sg, -.5, .8)), ('por tras e de cima', (sg * .5, 1, .7)), ('por baixo', (sg * .6, -.5, -1)))]; FO = []
        for r, o, _ in ims: chao(o[2] > .002); lente(o, pv, 36 / (.055 / np.linalg.norm(o - pv)), (1000, 760)); i_ = Image.open(fotografa('x', 40)).convert('RGB'); chao(False); q, _ = avesso(); print('AVESSO', rot, r, q); FO.append(escreve(i_, '%s, %s, %.2f s: %s eixo %d em %.0f graus (faixa %s)\n%s' % (r, 'apoio' if a[f] else 'no ar', t, n, k + 1, G[n][f, k], FX[n][k], ang)))
        folha(FO, 2, 'close_' + rot, 2000, 90); diz('fotos', rot)
if oque == 'varre':   # cada junta sozinha, do limite ao limite; as outras na mediana do apoio deste movimento
    med = {n: np.median(G[n][AP[:, krav.PATAS.index(n.split('_')[1])]], 0) for n in NP}; base = dict(esq['poses']['descanso']); base.update({n: list(v) for n, v in med.items()}); C = np.eye(4); chao(False)
    for p in resto[0].split(','):
        Q0 = da_pose(base, C); print('VARRE', p, 'mediana', {n.split('_')[-1]: np.round(med[n]).tolist() for n in NP if p in n}, 'cruza', batidas(Q0, p))
        for s in SO:
            n = 'pata_%s_%s' % (p, s)
            for k, eixo in enumerate(pc[n]['eixos']):
                lo, hi = pc[n]['limites'][k]; passo = 10 if hi - lo > 60 else 5
                if s == 'mero' and k == 1: lo, hi = max(lo, med[n][1] - 70), min(hi, med[n][1] + 70)
                gs = sorted(set([lo, hi] + [float(v) for v in range(int(np.ceil((lo + 2) / passo)) * passo, int(hi - 1), passo)])); FO, L = [], []
                so = familia(p) if s not in ('coxa', 'mero') else list(obj)
                for m, o in obj.items(): o.hide_render = m not in so; o.pass_index = int(m not in familia(p))
                for g in gs:
                    a = {m: list(v) for m, v in base.items()}; a[n][k] = g; Q = da_pose(a, C); poe(Q); pai = np.array(Q[pc[n]['pai']])[:3, :3]; f_ = [x for x in pc if pc[x].get('pai') == n and not x.startswith('dobra')]; e = pai @ jt.uni(np.array(pc[n].get('ponta') or pc[f_[0]]['pivo']) - pc[n]['pivo']); a_ = pai @ jt.uni(eixo); pv = np.array(Q[n].translation); sg = np.sign(pv[0]); av = []
                    vs = [('de fora e de cima', jt.uni((sg, -.6, .9))), ('de tras e de cima', jt.uni((sg * .6, 1, .7))), ('de frente, baixo', jt.uni((sg * .4, -1, .1)))] if s in ('coxa', 'mero') else [('lado A', jt.uni(jt.uni(np.cross(e, a_)) + .35 * a_ + .25 * e)), ('lado B', jt.uni(-jt.uni(np.cross(e, a_)) + .35 * a_ + .25 * e)), ('eixo', jt.uni(-a_ + .2 * e))]
                    for r, o in vs:
                        camera_orto(pv, o, (0, 0, 1) if s in ('coxa', 'mero') else e, {'coxa': .05, 'mero': .05, 'carpo': .024, 'propodo': .022, 'dactilo': .018}[s], (480, 400), 1.); im = Image.open(fotografa('x', 12)).convert('RGB'); q, _ = avesso(); av.append(q); FO.append(escreve(im, '%s eixo %d %+.0f %s\navesso %d' % (n, k + 1, g, r, q)))
                    L.append((round(g), av, batidas(Q, p) if s in ('coxa', 'mero') else ''))
                print('VARRE', n, 'eixo', k + 1, 'limite', [lo, hi], 'faixa', FX[n][k], '| graus avesso cruza:', ' ; '.join('%d %s %s' % (g, v, json.dumps(b).replace('"', '') if b else '') for g, v, b in L), flush=True)
                if len(FO) > 24: folha(FO[:len(FO) // 6 * 3], 6, 'varre_%s_%d_a' % (n, k + 1), 2000, 88); folha(FO[len(FO) // 6 * 3:], 6, 'varre_%s_%d_b' % (n, k + 1), 2000, 88)
                else: folha(FO, 6, 'varre_%s_%d' % (n, k + 1), 2000, 88)

if oque == 'numeros':   # so a conta de batida da coxa e do mero, de 5 em 5 graus, e quando a pata vizinha anda junto
    med = {n: np.median(G[n][AP[:, krav.PATAS.index(n.split('_')[1])]], 0) for n in NP}; base = dict(esq['poses']['descanso']); base.update({n: list(v) for n, v in med.items()}); C = np.eye(4)
    for p in resto[0].split(','):
        for s, k in (('coxa', 0), ('mero', 0), ('mero', 1)):
            n = 'pata_%s_%s' % (p, s); lo, hi = pc[n]['limites'][k]; L = []
            for g in np.arange(np.ceil(lo / 5) * 5, hi + .1, 5): a = {m: list(v) for m, v in base.items()}; a[n][k] = g; b = batidas(da_pose(a, C), p); L.append('%d:%s' % (g, '/'.join(str(v) for v in b.values())))
            print('NUMEROS', n, 'eixo', k + 1, list(b), ' '.join(L), flush=True)
    for p in resto[0].split(','):   # no movimento de verdade, a cada 0,1 s
        R = [(f / q_, batidas(do_quadro(f), p), G['pata_%s_coxa' % p][f, 0], bool(AP[f, krav.PATAS.index(p)])) for f in range(0, len(W), 3)]
        for v in R[0][1]: X = [(r[1][v], '%.1f s, coxa %.0f' % (r[0], r[2])) for r in R]; print('MOVIMENTO', p, 'contra', v, 'cruza em', sum(x[0] > 0 for x in X), 'de', len(X), 'instantes; mais de 100 em', sum(x[0] > 100 for x in X), '; piores', sorted(X, reverse=True)[:4], flush=True)
