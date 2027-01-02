# cena_prova.py: cena simples para provar luz, lente, câmera e render enquanto os outros blocos não publicam.
# Uma cena, para o render.py, é um .py com monta(cena, op) e, se algo muda com o tempo, atualiza(cena, t).
# op: bicho=boneco|scan|nenhum   graos=1|0   fundo=1|0
import math, os
import bpy
import numpy as np
import boneco
from mathutils import Matrix, Vector

PH = os.environ.get('PH', '.')
VIVO = {}


def material(nome, cor, aspero=.6, **k):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = aspero
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m


def malha(nome, V, F, mats=(), liso=True, qual=None):
    m = bpy.data.meshes.new(nome); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    m.vertices.add(len(V)); m.vertices.foreach_set('co', V.ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index', F.ravel())
    m.polygons.add(len(F)); m.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); m.update(calc_edges=True)
    m.polygons.foreach_set('use_smooth', np.full(len(F), liso))
    for x in mats: m.materials.append(x)
    if qual is not None: m.polygons.foreach_set('material_index', np.asarray(qual, np.int32))
    o = bpy.data.objects.new(nome, m); bpy.context.scene.collection.objects.link(o); return o


def casca(nx, nu, ponto):
    """malha de tubo fechado: ponto(s, ang) -> (x, y, z), s de 0 a 1"""
    s, a = np.meshgrid(np.linspace(0, 1, nx), np.arange(nu) / nu * 2 * math.pi, indexing='ij'); V = np.stack(ponto(s, a), -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(nu), indexing='ij'); k = (j + 1) % nu
    return V, np.stack([i * nu + j, i * nu + k, (i + 1) * nu + k, (i + 1) * nu + j], -1).reshape(-1, 4)


def barra(L, r0, r1, achata=1.0, curva=0.0):
    def p(s, a):
        x = s * L; tampa = np.sqrt(np.clip(1 - np.clip((np.abs(s - .5) - .42) / .08, 0, 1) ** 2, 0.0, 1)); r = (r0 + (r1 - r0) * s) * np.maximum(tampa, .02)
        return x, r * np.cos(a) * achata, r * np.sin(a) + curva * np.sin(np.pi * s) * L
    return casca(18, 16, p)


def faz_boneco(nomes):
    esc = material('casca_escura', (.040, .034, .031), .42); per = material('perna', (.17, .145, .115), .55); cla = material('pinca_clara', (.56, .49, .43), .38)
    olh = material('olho', (.006, .006, .007), .06); alg = material('alga', (.105, .075, .022), .5); lar = material('borda_laranja', (.42, .13, .035), .45)
    for n in nomes:
        p = n.split('_'); q = p[-1]
        if n == 'corpo':
            def f(s, a):
                e = lambda v, k: np.sign(v) * np.abs(v) ** k
                b = (s - .5) * math.pi; cb = e(np.cos(b), .62); return .040 * e(np.cos(a), .72) * cb, .031 * e(np.sin(a), .80) * cb - .001, .021 * e(np.sin(b), .8)
            V, F = casca(40, 64, f); V[:, 2] += .004 * np.exp(-((V[:, 1]) / .03) ** 2) * (V[:, 2] > 0); z = V[F].mean(1)[:, 2]; y = V[F].mean(1)[:, 1]
            malha(n, V, F, (esc, lar), qual=((z > .010) & (z < .0125) & (y < 0)).astype(int)); continue
        if p[0] == 'olho':
            V, F = casca(14, 16, lambda s, a: ((.0022 + .0012 * (s > .62)) * np.sin(np.pi * np.clip(s, .12, 1) ** .9 * .96 + .03) ** .5 * np.cos(a), (.0022 + .0012 * (s > .62)) * np.sin(np.pi * np.clip(s, .12, 1) ** .9 * .96 + .03) ** .5 * np.sin(a), s * .015))
            malha(n, V, F, (cla, olh), qual=(V[F].mean(1)[:, 2] > .0085).astype(int)); continue
        if n == 'provisao':
            V, F = casca(90, 10, lambda s, a: ((.0092 + .0042 * np.cos(a + 3 * s * 6.28) * (1 + .3 * np.sin(s * 44))) * np.cos(s * 4 * math.pi) + .0016 * np.sin(s * 61), .0042 * np.sin(a + 3 * s * 6.28) * 1.4 + .004 * np.sin(s * 9.4) , (.0092 + .0042 * np.cos(a + 3 * s * 6.28)) * np.sin(s * 4 * math.pi) + .0013 * np.cos(s * 47)))
            malha(n, V, F, (alg,)); continue
        V, F, m = {'coxa': (*barra(.008, .005, .005), per), 'mero': (*barra(.046, .0050, .0042, .62), per), 'carpo': (*barra(.008, .0044, .0040), per), 'propodo': (*barra(.044, .0042, .0028, .7), per),
                   'dactilo': (*barra(.026, .0026, .0004, 1, .06), per), 'palma': (*barra(.050, .0110, .0012, .62, -.03), cla), 'dedo': (*barra(.022, .0052, .0007, .6, .08), cla)}[q]
        if q == 'mero' and p[0] == 'pinca': V, F = barra(.032, .006, .0085); m = lar
        malha(n, V, F, (m,))


def faz_scan(corpo):
    """corpo escaneado cru (Chasmagnathus convexus, CC0), só para ver a luz na casca de verdade; pose de espécime parado"""
    u = 'https://huggingface.co/datasets/YiboZhang2001/TexVerse/resolve/main/glbs/glbs_4k/000-023/18274b2d31cb4c58aba07c5f9c6fa950_4096.glb'; p = PH + '/convexus.glb'
    if not os.path.exists(p): os.system(f'curl -fsSL --retry 5 -o {p} {u}')
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); novos = [o for o in bpy.data.objects if o not in antes]
    M = Matrix.Translation((0, 0, .012)) @ Matrix.Rotation(math.radians(-18), 4, 'X') @ Matrix.Scale(.08 / 3.47, 4) @ Matrix.Translation((0, .20, -.70)); mats = {}
    for o in [o for o in novos if o.type == 'MESH']:
        if len(o.data.vertices) < 100: bpy.data.objects.remove(o); continue
        W = M @ o.matrix_world; o.parent = None; o.data.transform(W); o.matrix_world = Matrix(); o.parent = corpo; o.matrix_parent_inverse = Matrix(); o.data.polygons.foreach_set('use_smooth', np.full(len(o.data.polygons), True))
        for s in o.material_slots:
            k = s.material.name
            if k not in mats:
                img = next(n.image for n in s.material.node_tree.nodes if n.type == 'TEX_IMAGE'); m = material('scan_' + k, (1, 1, 1), .46); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; b = m.node_tree.nodes['Principled BSDF']
                m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); bw = m.node_tree.nodes.new('ShaderNodeBump'); bw.inputs['Strength'].default_value = .35; bw.inputs['Distance'].default_value = .0004; m.node_tree.links.new(t.outputs[0], bw.inputs['Height']); m.node_tree.links.new(bw.outputs[0], b.inputs['Normal']); mats[k] = m
            s.material = mats[k]
    for o in novos:
        try:
            if o.type == 'EMPTY': bpy.data.objects.remove(o)
        except ReferenceError: pass


CORES = np.array([(.030, .029, .030), (.050, .047, .046), (.10, .095, .09), (.19, .175, .16), (.42, .38, .32), (.20, .095, .055)]); PESO = np.array([.34, .28, .17, .11, .065, .035])


CLARA = np.array([(.42, .37, .30), (.55, .49, .40), (.30, .25, .19), (.62, .56, .48), (.72, .68, .61), (.36, .24, .16)])      # só para a foto gêmea: cascalho claro


def areia():
    """grão desenhado na textura (para longe): a mesma mistura de cores dos grãos de verdade"""
    m = material('areia', (.1, .1, .1), .85); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; co = n.new('ShaderNodeTexCoord'); vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 900; l.new(co.outputs['Object'], vo.inputs['Vector'])
    sp = n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'], sp.inputs[0]); r = n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; ac = np.concatenate([[0], np.cumsum(PESO)[:-1]])
    while len(e) < len(CORES): e.new(.5)
    for k, x in enumerate(e): x.position = float(ac[k])
    for k, x in enumerate(e): x.color = (*CORES[k], 1)
    l.new(sp.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); bp = n.new('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .0005; l.new(vo.outputs['Distance'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m


def espalha(nome, P, giro, tam, cor, qual, modelos):
    """um modelo em cada ponto (Geometry Nodes); cada grão com sua cor"""
    me = bpy.data.meshes.new(nome); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    for a, tipo, campo, d in (('giro', 'FLOAT_VECTOR', 'vector', giro), ('tam', 'FLOAT', 'value', tam), ('tinta', 'FLOAT_COLOR', 'color', cor), ('qual', 'INT', 'value', qual)): me.attributes.new(a, tipo, 'POINT').data.foreach_set(campo, np.asarray(d, np.int32 if tipo == 'INT' else np.float32).ravel())
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); col = bpy.data.collections.new(nome + '_modelos')
    for x in modelos: col.objects.link(x)
    g = bpy.data.node_groups.new(nome, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n, l = g.nodes, g.links
    i, s, ip, ci = n.new('NodeGroupInput'), n.new('NodeGroupOutput'), n.new('GeometryNodeInstanceOnPoints'), n.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ip.inputs['Pick Instance'].default_value = True; l.new(i.outputs[0], ip.inputs['Points']); l.new(ci.outputs[0], ip.inputs['Instance']); l.new(ip.outputs[0], s.inputs[0])
    for a, tipo, onde in (('giro', 'FLOAT_VECTOR', 'Rotation'), ('tam', 'FLOAT', 'Scale'), ('qual', 'INT', 'Instance Index')):
        q = n.new('GeometryNodeInputNamedAttribute'); q.data_type = tipo; q.inputs['Name'].default_value = a; l.new(q.outputs['Attribute'], ip.inputs[onde])
    o.modifiers.new('espalha', 'NODES').node_group = g; return o


def graos(x0, x1, y0, y1, passo, semente=7):
    g = np.random.default_rng(semente); x, y = np.meshgrid(np.arange(x0, x1, passo), np.arange(y0, y1, passo * .866), indexing='ij'); x = x + (np.arange(x.shape[1]) % 2) * passo / 2
    x = x.ravel() + g.normal(0, passo * .16, x.size); y = y.ravel() + g.normal(0, passo * .16, y.size)
    d = np.hypot(x - .066, y + .18); ok = np.abs(x - .05) < .10 + 1.0 * (y - y0); x, y, d = x[ok], y[ok], d[ok]; n = len(x)       # só o que as câmeras veem de perto
    tam = passo * .56 * np.exp(g.normal(0, .22, n)); grande = g.random(n) < .012; tam[grande] *= g.uniform(1.5, 2.8, grande.sum()); k = g.choice(len(CORES), n, p=PESO); cor = CORES[k] * np.exp(g.normal(0, .25, (n, 1)))
    mods = []; m = material('grao', (.1, .1, .1), .5); at = m.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'INSTANCER'; at.attribute_name = 'tinta'; m.node_tree.links.new(at.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    for q in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.object; me = o.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); h = np.random.default_rng(100 + q); c = h.normal(size=(9, 3)); c /= np.linalg.norm(c, axis=1, keepdims=True)
        for e in c: V *= (1 - .55 * np.clip(V @ e - h.uniform(.55, .85), 0, 1))[:, None]                                                                     # facetas de pedra quebrada
        V *= h.uniform(.72, 1.2, 3); me.vertices.foreach_set('co', V.ravel()); me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), True)); me.materials.append(m); bpy.context.scene.collection.objects.unlink(o); o.name = 'modelo_grao_%d' % q; mods.append(o)
    alto = -.15 * tam + g.uniform(-.25, .35, n) * passo; P = np.stack([x, y, boneco.altura(x, y, 0) + alto], -1)
    o = espalha('graos', P, g.uniform(0, 6.283, (n, 3)), tam, np.c_[cor, np.ones(n)], g.integers(0, 7, n), mods); VIVO['graos'] = (o, x, y, alto); print('graos', n, flush=True)


def longe(x, y):
    """o que fica fora do palco: a praia desce para o mar à esquerda, sobe à direita, e o vulcão ao fundo"""
    mar = np.clip(-x - .35 * y - 1.6 + .25 * np.minimum(y, 200), 0, None); z = -.08 * np.minimum(mar, 80); terra = np.clip(x + .25 * y - 1, 0, None); z = z + .010 * np.minimum(terra, 400)
    a = math.radians(69); u, v = x * math.cos(a) + y * math.sin(a) - 27500, -x * math.sin(a) + y * math.cos(a)                                                 # Teide a 27,5 km, 21 graus à direita do eixo da P1
    r = np.hypot(u * .8, v); serra = 2050 * np.exp(-(r / 8200) ** 2) + 1650 * np.exp(-np.abs(r / 3300) ** 1.5) + 260 * np.exp(-(r / 14000) ** 2) * np.sin(v / 1900) ** 2
    return z + serra * boneco.s5((np.hypot(x, y) - 4000) / 7000)                               # a serra só existe de 4 km em diante


def chao(fundo):
    f = lambda a, b, p: np.arange(a, b, p); fora = np.geomspace(.012, 1500, 64).cumsum(); fora = fora[fora < 5200]
    X = np.concatenate([-.32 - fora[::-1], f(-.32, .72, .0025), .72 + fora]); Y = np.concatenate([-.34 - fora[:40][::-1], f(-.34, .62, .0025), .62 + fora]); x, y = np.meshgrid(X, Y, indexing='ij')
    z = boneco.altura(x, y, 0) * np.exp(-np.hypot(x, y) / 6) + (longe(x, y) * (np.hypot(x, y) > 1.2) if fundo else 0); nx, ny = x.shape; i = np.arange(nx * ny).reshape(nx, ny)
    o = malha('chao', np.stack([x, y, z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), (areia(),)); VIVO['chao'] = (o, x.ravel(), y.ravel(), z.ravel())
    if fundo:
        q = o.data.polygons; c = np.empty(len(q) * 3); q.foreach_get('center', c); c = c.reshape(-1, 3); [o.data.materials.append(m) for m in longe_e_mar()]; d = np.hypot(c[:, 0], c[:, 1]); q.foreach_set('material_index', np.where(d > 60, 2, 0).astype(np.int32))


def longe_e_mar(anel=False):
    """serra com o vulcão (provisório, até o relevo do bloco PRAIA), mar e, com anel, a praia de 45 m até 5 km. Devolve (serra, restinga)"""
    serra, restinga = material('serra', (.075, .06, .05), .95), material('restinga', (.16, .14, .09), .95)
    def leque(nome, r0, r1, nr, a0, a1, na, mat, f):
        r, a = np.meshgrid(np.geomspace(r0, r1, nr) if nome != 'serra' else np.linspace(r0, r1, nr), np.radians(np.linspace(a0, a1, na)), indexing='ij'); x, y = r * np.cos(a), r * np.sin(a); i = np.arange(r.size).reshape(r.shape); malha(nome, np.stack([x, y, f(x, y)], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), (mat,))
    leque('serra', 4200, 42000, 190, 15, 155, 560, serra, lambda x, y: np.maximum(longe(x, y) + 30 * np.sin(x / 700) * np.sin(y / 900 + 1) + 18 * np.sin(x / 260 + y / 310), -40))
    if anel: leque('praia_longe', 45, 5200, 90, -10, 190, 400, restinga, lambda x, y: longe(x, y) - .03)
    V = np.array([(-6e4, -3e3, -.30), (6e4, -3e3, -.30), (6e4, 4.5e4, -.30), (-6e4, 4.5e4, -.30)]); m = material('mar', (.012, .045, .07), .12, IOR=1.33); n, l = m.node_tree.nodes, m.node_tree.links; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.3; t.inputs['Detail'].default_value = 6
    co = n.new('ShaderNodeTexCoord'); l.new(co.outputs['Object'], t.inputs['Vector']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .25; l.new(t.outputs[0], b.inputs['Height']); l.new(b.outputs[0], n['Principled BSDF'].inputs['Normal']); malha('mar', V, [(0, 1, 2, 3)], (m,))
    return serra, restinga


def monta(cena, op):
    global CORES
    if op.get('areia') == 'clara': CORES = CLARA
    VIVO.clear(); fundo = op.get('fundo', '1') == '1'; chao(fundo)
    if op.get('graos', '1') == '1': graos(-.30, .62, -.15, .42, float(op.get('grao', .0012)))
    bicho = op.get('bicho', 'boneco'); nomes = op.get('_pecas', ['corpo'])
    if bicho == 'boneco': faz_boneco(nomes)
    elif bicho == 'scan':
        faz_boneco([n for n in nomes if n in ('provisao',)]); e = bpy.data.objects.new('corpo', None); e.location = (0, .058, .050); cena.collection.objects.link(e); faz_scan(e)
    return dict(nevoa=['serra', 'mar'] if fundo else [])


def atualiza(cena, t):
    """a areia cobre o buraco entre 15,4 e 17,9 s: muda a altura do chão e dos grãos"""
    u = round(float(min(max(t, 15.4), 17.95)), 4)
    if VIVO.get('t') == u: return
    VIVO['t'] = u
    for nome in ('chao', 'graos'):
        if nome not in VIVO: continue
        o, x, y, z = VIVO[nome]; perto = np.hypot(x, y) < .15; me = o.data; c = np.empty(len(x) * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
        c[perto, 2] = boneco.altura(x[perto], y[perto], t) * (np.exp(-np.hypot(x[perto], y[perto]) / 6) if nome == 'chao' else 1) + (0 if nome == 'chao' else z[perto]); me.vertices.foreach_set('co', c.ravel()); me.update()
