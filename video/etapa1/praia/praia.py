"""A praia dos Kravi (cena B): relevo, mar, lamina d'agua, espuma, linha de mare, pedra, Teide, luz e cameras. Blender 4.2, metros de verdade.

P = praia.monta(cena, camera='aberta', detalhe=1.)     camera: 'aberta', 'rente' ou 'mare'; detalhe 0.5 para teste
P.atualiza(t)                                          t em segundos; o resultado nunca depende de outro quadro
praia.altura(x, y, t), praia.normal(x, y, t)           o chao, para a pata pisar
praia.agua(x, y, t)                                    metros de agua em cima do chao (0 = seco)
praia.LUGARES[camera]                                  lugares planos e livres para os tres caranguejos: (x, y, z, o que ha ali)

Mundo: +Y e o eixo da camera (azimute 325 em La Tejita, sul de Tenerife), o mar fica em -X, a origem esta 4 m acima da linha d'agua parada e tem z = 0."""
import bpy, os, sys, math, subprocess, time
import numpy as np
from mathutils import Vector, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import onda as O, espuma_tex as E
from nos import Mat
PH = os.environ.get('PH', '/tmp/ph'); RELEASE = 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/'
INSUMOS = 'praia_insumos_v3.blend'; RENDA = 'praia_renda_v1.npy'; CEU = 'syferfontein_18d_clear_puresky'; QPS = 30
lad, sobe = O.lad, O.sobe
S0 = 4.0; FI = math.radians(6.8); CF, SF = math.cos(FI), math.sin(FI); NIVEL = -S0 * O.RAMPA; LADO_RENDA = 2.4
SOL_AZ, SOL_ALT = -50., 18.5                                   # graus a partir de +Y (negativo = esquerda, lado do mar) e altura
E_SOL, E_CEU = np.array([4.85, 4.2, 2.6]), np.array([.39, .59, 1.02]); GANHO = np.array([.93, 1., 1.16]); CORTE = 12.   # luz no chao medida na foto do ceu; balanco de branco da camera


def baixa(u, f):
    f = os.path.join(PH, f); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): subprocess.run(['curl', '-fsSL', '--retry', '4', '-A', 'estudo-3d/1.0', '-o', f + '.p', u], check=True); os.replace(f + '.p', f)
    return f


# ------------------------------------------------------------------ forma da praia
class Costa:
    """linha d'agua: reta perto da camera, depois a curva real da baia (Copernicus)"""
    def __init__(c):
        P = np.array([(-S0 / CF + SF / CF * a, a) for a in (-60, -40, -20, 0, 20, 40)] + [(a - (S0 - 3.2) / CF, b) for a, b in ((3.4, 65), (-.9, 103), (-25, 154), (-60, 204), (-124, 284), (-223, 399), (-370, 532), (-505, 594), (-662, 628), (-900, 650))], float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); R = []
        for i in range(1, len(Q) - 2):
            a, b, d, e = Q[i - 1:i + 3]; d1, d2, d3 = (np.linalg.norm(v - u) ** .5 for u, v in ((a, b), (b, d), (d, e))); m1 = ((b - a) / d1 - (d - a) / (d1 + d2) + (d - b) / d2) * d2; m2 = ((d - b) / d2 - (e - b) / (d2 + d3) + (e - d) / d3) * d2; u = np.linspace(0, 1, 200, endpoint=False)[:, None]
            R.append((2 * b - 2 * d + m1 + m2) * u ** 3 + (-3 * b + 3 * d - 2 * m1 - m2) * u ** 2 + m1 * u + b)
        R = np.vstack(R); L = np.r_[0, np.cumsum(np.hypot(*np.diff(R, axis=0).T))]; l = np.arange(0, L[-1], .25); x = np.interp(l, L, R[:, 0]); y = np.interp(l, L, R[:, 1]); k = np.argmin(x * x + y * y); c.l = l - l[k] + x[k] * SF + y[k] * CF; c.x, c.y = x, y; n = np.hypot(np.gradient(x), np.gradient(y)); c.tx, c.ty = np.gradient(x) / n, np.gradient(y) / n
    def em(c, l): return [np.interp(l, c.l, v) for v in (c.x, c.y, c.tx, c.ty)]
    def lugar(c, s, l): x, y, tx, ty = c.em(l); return x + s * ty, y - s * tx
    def beira(c, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float); l = np.interp(y, c.y, c.l)
        for _ in range(6): cx, cy, tx, ty = c.em(l); l = l + np.clip((x - cx) * tx + (y - cy) * ty, -30, 30)
        cx, cy, tx, ty = c.em(l); return (x - cx) * ty - (y - cy) * tx, l


COSTA = Costa(); _sp = np.arange(-60, 420, .02); _inc = np.where(_sp < 0, 0, .119 - .107 * sobe(6.6, 9.4, _sp) + .11 * sobe(21, 30, _sp) * (1 - sobe(36, 46, _sp))); _inc[_sp < 0] = 0; _zp = np.cumsum(_inc) * .02
def perfil(s): s = np.asarray(s); return np.where(s < 0, O.fundo(s), np.interp(s, _sp, _zp))


TAM = dict(lava=(.34, .334, .192), pedra_preta=(1.70, 2.39, .607), crista_preta=(1.18, 3.28, .331), matacao=(2.735, 2.274, .89), laje=(1.824, 1.393, .902), campo=(8., 12., 1.49), afloramento=(10., 8.75, 2.29), lava2=(6., 5., 3.32), seixos=(3., 2.52, .606))
# pedra: peca, s, l, giro z, tombo x, tombo y, tamanho, quanto aparece acima do chao ou da agua (m), claridade. O resto fica enterrado.
ROCHAS = [('lava', 4.190, .005, 40, 8, -6, .205, .0240, .050), ('lava', 4.185, -.075, 200, 170, 12, .175, .0200, .045), ('lava', 4.125, -.030, 310, -14, 20, .078, .0095, .055), ('lava', 4.262, .115, 120, 20, 160, .115, .0130, .050), ('lava', 4.20, .72, 75, 12, 9, .15, .016, .050), ('lava', 4.62, 1.55, 15, 5, 175, .42, .045, .050), ('lava', 4.95, 2.1, 260, -8, 14, .85, .095, .055), ('lava', 5.25, 2.55, 20, 160, 5, .5, .05, .05),
          ('lava', 3.5, 4.6, 75, 12, 9, .62, .07, .042), ('lava', 3.0, 11.6, 260, -8, 14, 1.5, .17, .040), ('lava', 3.6, 12.4, 20, 160, 5, 1.1, .12, .040), ('lava', 5.9, 6.2, 80, 30, 8, .9, .09, .055), ('seixos', 6.3, 12.5, 210, 0, 0, .8, .26, .060), ('pedra_preta', 1.9, 15.5, 30, 0, 6, 1.3, .50, .042), ('crista_preta', 2.6, 21., 100, 4, 0, 1.5, .34, .040), ('matacao', 5.2, 19., 200, 0, 0, .8, .46, .050), ('laje', .6, 31., 60, 6, -8, 1.7, .8, .036), ('matacao', -.6, 36., 20, 0, 4, 1.2, .75, .040),
          ('afloramento', 1.5, 60., 150, 0, 0, 1.15, 1.7, .036), ('lava2', -3., 64., 190, 0, 0, .8, 1.5, .036), ('campo', -9., 72., 35, 3, 0, 1.25, 1.35, .034), ('afloramento', -15., 80., 300, 0, 0, 1.3, 1.6, .036), ('campo', -24., 90., 130, 0, 3, 1.3, 1.1, .034), ('crista_preta', -32., 95., 80, 0, 0, 3., .7, .036), ('afloramento', 6., 76., 20, 0, 0, 1.5, 2.1, .036),
          ('lava', 6.6, -7.4, 130, 8, 20, 1.3, .14, .055), ('lava', 4.9, -7.0, 250, -170, 8, .4, .04, .06), ('matacao', 7.6, -6.3, 90, 0, 0, .35, .2, .055), ('lava', 5.2, 5.25, 80, 30, 8, .14, .015, .05)]
PEDRAS = [(a[1], a[2], .24 * (TAM[a[0]][0] + TAM[a[0]][1]) * a[6]) for a in ROCHAS if TAM[a[0]][0] * a[6] < 2.6]      # (s, l, raio) das que cabem na malha fina: a agua cava em volta
TOCAS = ((6.05, 2.35, .050, .6), (6.9, 4.6, .060, 2.2), (6.5, 7.4, .045, -.9), (7.6, -5.6, .055, 1.4))      # buracos rasos na areia alta: s, l, raio, lado do monte
def relevo(s, l):
    """tudo o que nao e rampa lisa: risco de agua que desceu, marca das ondas velhas, ondulacao de vento, duna, buraco, cova em volta da pedra"""
    a, b, c, d = lad('calombo'), lad('mancha'), lad('duna'), lad('lobinho'); acima = s - O.mare(l); alto = sobe(-.05, .45, acima); z = (1 - alto) * (.00045 * a(s * .30, l * 1.6) + .0016 * b(s * .5, l * .5) * sobe(.5, 2.5, s))
    for i in (0, 1, 2): z = z + .0013 * np.exp(-np.square(np.clip((s - O.alcance(i, l)) / .008, -9, 9))) * (.55 + .45 * np.clip(d(l, 3. * i), -1, 1.5))
    z = z + .0042 * np.exp(-np.square(np.clip((acima + .03) / .03, -9, 9)))                                      # crista da mare cheia
    vento = sobe(1.0, 2.6, acima); fase = (s * .42 + l * .91) / .092 * 2 * np.pi + 2.2 * b(s * .9, l * .9) + .7 * a(s * .6, l * .6); z = z + vento * .0036 * (np.sin(fase) + .30 * np.sin(2 * fase + .9)) * np.clip(.55 + .45 * b(s * .7 + 3, l * .7), .05, 1.4)
    z = z + alto * (.0024 * a(s, l) + .010 * b(s * .6, l * .6) * sobe(.2, 1.5, acima)) + .10 * c(s, l) * sobe(9., 26., s) + .22 * c(s * .5, l * .5 + 9) * sobe(20., 34., s)
    for ps, pl, r in PEDRAS: d_ = np.hypot(s - ps, l - pl) / r; z = z - .14 * r * np.exp(-np.square((d_ - 1.02) / .34)) + .05 * r * np.exp(-np.square((d_ - 1.75) / .35))
    for ps, pl, r, g in TOCAS:
        ds, dl = s - ps, l - pl; d_ = np.hypot(ds, dl) / r * (1 + .10 * a(s * 2, l * 2)); lado = (ds * np.cos(g) + dl * np.sin(g)) / r; z = z - 1.05 * r * (1 - sobe(.35, 1.1, d_)) + .16 * r * np.exp(-np.square((d_ - 1.35) / .30)); m = np.exp(-np.square((lado - 2.1) / .9) - np.square((d_ - 2.1) / .9)); z = z + .42 * r * m * (1 + .35 * np.clip(d(s * 6, l * 6), -1.5, 2))
    return z


def altura_sl(s, l): return NIVEL + perfil(s) + relevo(s, l)
def altura(x, y, t=0.): s, l = COSTA.beira(x, y); return altura_sl(s, l)
def normal(x, y, t=0., e=.004):
    x = np.asarray(x, float); y = np.asarray(y, float); n = np.stack([altura(x - e, y) - altura(x + e, y), altura(x, y - e) - altura(x, y + e), np.full(x.shape, 2 * e)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def agua(x, y, t):
    """metros de agua em cima do chao liso neste ponto (0 quando seco ou so molhado)"""
    s, l = COSTA.beira(x, y); s = np.asarray(s, np.float32); l = np.asarray(l, np.float32); W = O.na_rampa(l, t); h = np.zeros(s.shape, np.float32)
    for o in W: h = np.where(s < o.frente, np.maximum(o.lamina(s), 0), h)
    return np.maximum(h, O.mar(s, l, t)[0] - O.fundo(s) if np.any(s < .6) else 0) * (s < 8)


def grade(centro, fino, cresce, a, b):
    """pontos de a ate b, juntos no centro e cada vez mais abertos para longe"""
    k = np.arange(0, 4000); d = fino / cresce * ((1 + cresce) ** k - 1); x = np.r_[centro - d[::-1], centro + d[1:]]; x = x[(x > a) & (x < b)]; return np.r_[a, x, b].astype(np.float32)


# ------------------------------------------------------------------ blender: malha, imagem, pontos
def malha_grade(nome, nl, ns):
    me = bpy.data.meshes.new(nome); nf = (nl - 1) * (ns - 1); i = np.arange(nl - 1)[:, None] * ns + np.arange(ns - 1)[None]; q = np.stack([i, i + 1, i + ns + 1, i + ns], -1)
    me.vertices.add(nl * ns); me.loops.add(nf * 4); me.polygons.add(nf); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, nf * 4, 4, dtype=np.int32)); me.update(calc_edges=True); return me
def malha_tri(nome, v, f):
    me = bpy.data.meshes.new(nome); me.vertices.add(len(v)); me.loops.add(f.size); me.polygons.add(len(f)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32)); me.update(calc_edges=True); return me
def co(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def atributo(me, nome, v):
    v = np.asarray(v, np.float32); tipo = 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR'; a = me.attributes.get(nome) or me.attributes.new(nome, tipo, 'POINT'); a.data.foreach_set('value' if v.ndim == 1 else 'vector', v.ravel())
def imagem(nome, a, real=True):
    a = np.asarray(a, np.float32); h, w = a.shape[:2]; im = bpy.data.images.new(nome, w, h, float_buffer=real, is_data=True); p = np.ones((h, w, 4), np.float32); p[..., :a.shape[2] if a.ndim == 3 else 3] = a if a.ndim == 3 else a[..., None]; im.pixels.foreach_set(p.ravel()); im.update(); return im
def grupo_pontos(mat):
    """vertices com raio viram esferas exatas; o atributo `velocity` passa junto e da o desfoque de movimento"""
    g = bpy.data.node_groups.new('bolhas', 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; a, z = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    n = N.new('GeometryNodeInputNamedAttribute'); n.data_type = 'FLOAT'; n.inputs['Name'].default_value = 'raio'; raio = next(s for s in n.outputs if s.name == 'Attribute' and s.enabled); m = N.new('GeometryNodeMeshToPoints'); s = N.new('GeometryNodeSetMaterial'); s.inputs['Material'].default_value = mat
    L.new(a.outputs[0], m.inputs['Mesh']); L.new(raio, m.inputs['Radius']); L.new(m.outputs[0], s.inputs['Geometry']); L.new(s.outputs[0], z.inputs[0]); return g


# ------------------------------------------------------------------ cameras
def _mov(t, a, b, T=13.): u = np.clip(t / T, -.2, 1.2); return a + (b - a) * u
def _olha(x, y, h, gira, desce, lente, f, foco):
    """camera a `h` metros do chao em (x, y), virada `gira` graus para a direita de +Y e `desce` graus para baixo"""
    z = float(altura(np.array(float(x)), np.array(float(y)))) + h; g, p = math.radians(gira), math.radians(desce); return (float(x), float(y), z), (x + math.sin(g) * math.cos(p), y + math.cos(g) * math.cos(p), z - math.sin(p)), lente, f, foco
def camera(nome, t):
    """(lugar, alvo, lente mm, abertura, foco m) em 36 mm de sensor. Movimento lento e continuo."""
    if nome == 'rente': x, y = COSTA.lugar(4.47, _mov(t, -9.00, -8.90)); return _olha(x, y, _mov(t, .056, .062), _mov(t, -31., -28.5), 7.6, 28., 13., _mov(t, .24, .30))      # colada na areia: a renda de espuma chega na frente da lente, com o caminho do sol atras
    if nome == 'mare': l = _mov(t, 4.30, 4.42); x, y = COSTA.lugar(float(O.mare(np.array(4.4))) + .45, l); return _olha(x, y, .068, -40., 7.4, 70., 11., .63)                # teleobjetiva na linha de mare, contraluz, mar e brilho do sol desfocados atras
    if nome == 'topo': return (1., 2.5, 7.), (1.001, 2.501, 0), 28., 16., 7.
    return _olha(_mov(t, .046, .062), _mov(t, -.335, -.270), _mov(t, .128, .118), _mov(t, 3.6, 4.6), 9.6, 28., 22., .46)                                                     # aberta: caranguejo a 0,31 m, Teide no fundo (28 mm f/22 em 36 mm = 14 mm f/11 em camera pequena)
ONDE = dict(aberta=[(.31, -.068, 'na lamina, a onda passa pelas patas'), (.84, .27, 'areia umida, atras da alga'), (1.25, .07, 'beirada da agua')], rente=[(1.35, .60, 'areia molhada que espelha'), (.80, .36, 'areia umida'), (2.1, .45, 'dentro da lamina')], mare=[(.63, -.02, 'na linha de mare, em foco'), (1.05, -.15, 'areia molhada, desfocado'), (1.0, .16, 'entre as algas, desfocado')])
def _lug(nome):
    """os lugares contados da camera (frente, lado) viram pontos do mundo"""
    c = camera(nome, 3.); f = np.array(c[1][:2]) - np.array(c[0][:2]); f /= np.hypot(*f); R = []
    for d, e, q in ONDE[nome]: x = c[0][0] + d * f[0] + e * f[1]; y = c[0][1] + d * f[1] - e * f[0]; R.append((round(float(x), 3), round(float(y), 3), round(float(altura(np.array(x), np.array(y))), 4), q))
    return R
def livre(x, y, r): return all(math.hypot(x - a[0], y - a[1]) > .13 + r for L in LUGARES.values() for a in L)


# ------------------------------------------------------------------ a cena
class Praia:
    def __init__(P, cena, nome='aberta', detalhe=1., grao=True):
        t0 = time.time(); P.cena, P.nome, P.detalhe = cena, nome, detalhe; P.fala = lambda *a: print(f'[praia {time.time() - t0:5.1f}s]', *a, flush=True); P.olho = camera(nome, 6.)[0]; P.sc, P.lc = (float(v) for v in COSTA.beira(*P.olho[:2])); P.relogios = []; P.nos_umido = []; P.bolhas = {}; P.amostra = {}
        f = RENDA if os.path.exists(os.path.join(PH, RENDA)) else None
        try: P.renda = np.load(f and os.path.join(PH, RENDA) or baixa(RELEASE + RENDA, RENDA)).astype(np.float32) / 65535
        except Exception as e: P.fala('sem renda pronta, faco uma', e); P.renda = E.renda(1024, LADO_RENDA)
        P.luz(); P.pecas(); P.texturas(); P.pedras(); P.chao(); P.longe(); P.agua_malhas(); P.linha_de_mare(); P.plantas()
        if grao: P.graos()
        P.camera_obj = bpy.data.objects.new('camera_praia', bpy.data.cameras.new('camera_praia')); cena.collection.objects.link(P.camera_obj); c = P.camera_obj.data; c.sensor_width = 36; c.clip_start = .005; c.clip_end = 2e5; c.dof.use_dof = True; c.dof.aperture_blades = 7; cena.camera = P.camera_obj; P.fala('pronta')
    def poe(P, o): P.cena.collection.objects.link(o); return o

    # ---------------- luz: a foto do ceu sem o sol, e um sol so no lugar do sol da foto
    def luz(P):
        P.hdri = bpy.data.images.load(baixa(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/2k/{CEU}_2k.exr', CEU + '_2k.exr')); w, h = P.hdri.size; p = np.empty(w * h * 4, np.float32); P.hdri.pixels.foreach_get(p); k = int(np.argmax(p.reshape(h, w, 4)[..., 1])) % w; P.giro = math.radians((.5 - (k + .5) / w) * 360 - (90 - SOL_AZ))
        W = bpy.data.worlds.new('ceu'); P.cena.world = W; W.use_nodes = True; n, L = W.node_tree.nodes, W.node_tree.links; n.clear(); c = n.new('ShaderNodeTexCoord'); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, 0, P.giro); e = n.new('ShaderNodeTexEnvironment'); e.image = P.hdri; a = n.new('ShaderNodeVectorMath'); a.operation = 'MINIMUM'; a.inputs[1].default_value = (CORTE,) * 3; g = n.new('ShaderNodeVectorMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = tuple(GANHO); b = n.new('ShaderNodeBackground'); o = n.new('ShaderNodeOutputWorld')
        for x, y in ((c.outputs['Generated'], m.inputs[0]), (m.outputs[0], e.inputs[0]), (e.outputs[0], a.inputs[0]), (a.outputs[0], g.inputs[0]), (g.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])): L.new(x, y)
        W.cycles.sampling_method = 'MANUAL'; W.cycles.sample_map_resolution = 512; az, al = math.radians(SOL_AZ), math.radians(SOL_ALT); P.para_sol = Vector((math.sin(az) * math.cos(al), math.cos(az) * math.cos(al), math.sin(al))); S = E_SOL * GANHO / math.sin(al); s = bpy.data.lights.new('sol', 'SUN'); s.energy = float(S.max()); s.color = tuple(float(v) for v in S / S.max()); s.angle = .0093; s.cycles.max_bounces = 8
        o = P.poe(bpy.data.objects.new('sol', s)); o.rotation_euler = P.para_sol.to_track_quat('Z', 'Y').to_euler(); E_ = float((E_SOL + E_CEU) * GANHO @ np.array([.2126, .7152, .0722])); P.ev = math.log2(math.pi / E_) + .30
    def nevoa(P, m, s, alcance=26000.):
        """ar entre a camera e o lugar: mistura com a cor do horizonte da propria foto do ceu; mais densa embaixo que no alto da montanha"""
        d = m.vm('SUBTRACT', m.geo(), tuple(P.olho)); dist = m.vm('LENGTH', d); x, y, z = m.sep(m.vm('NORMALIZE', d)); h = m.f('MAXIMUM', m.sep(m.geo())[2], 2.); g = (1. - m.f('EXPONENT', h / -1400.)) * 1400. / h; f = 1. - m.f('EXPONENT', dist / -alcance * (.34 + .66 * g))
        r = m.no('Mapping'); r.inputs['Rotation'].default_value = (0, 0, P.giro); m.poe(r.inputs[0], m.vec(x, y, m.f('MAXIMUM', z * .30, .018))); e = m.no('TexEnvironment', image=P.hdri); m.nt.links.new(r.outputs[0], e.inputs[0]); from nos import V; c = m.vm('MULTIPLY', m.vm('MINIMUM', V(m, e.outputs[0]), (2.2,) * 3), tuple(GANHO)); m.mat.cycles.emission_sampling = 'NONE'; return m.mistura(s, m.emite(c), f)

    # ---------------- material livre
    def pecas(P):
        f = os.path.join(PH, INSUMOS); f = f if os.path.exists(f) else baixa(RELEASE + INSUMOS, INSUMOS)
        with bpy.data.libraries.load(f) as (de, para): para.objects = de.objects
        P.peca = {o.name.split('.')[0]: o for o in para.objects if o and o.type == 'MESH'}; P.fala(len(P.peca), 'pecas')
    def foto(P, nome):
        """(imagem de cor, imagem de relevo ou None, cor media) da peca"""
        cor = rel = None
        for m in P.peca[nome].data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image:
                    alvos = {l.to_node.type + ':' + l.to_socket.name for l in m.node_tree.links if l.from_node == n}
                    if any('NORMAL_MAP' in a for a in alvos): rel = n.image
                    elif cor is None or any('Base Color' in a for a in alvos): cor = n.image
        w, h = cor.size; p = np.empty(w * h * 4, np.float32); cor.pixels.foreach_get(p); p = p.reshape(-1, 4)[::97]; p = p[p[:, :3].sum(1) > .02]; return cor, rel, p[:, :3].mean(0)
    def sl(P, m):
        """s e l do ponto (conta reta, vale perto da camera)"""
        x, y, z = m.sep(m.geo()); return x * CF - y * SF + S0, x * SF + y * CF
    def umido(P, m, s, l):
        """(escuro da onda 0 a 1, umidade da mare 0 a 1) lidos dos mapas que atualiza() refaz"""
        a = m.no('TexImage', extension='EXTEND', interpolation='Linear'); b = m.no('TexImage', extension='EXTEND', interpolation='Linear'); P.nos_umido.append((a, b)); j = P.janela; m.poe(a.inputs[0], m.vec((s - j[0]) / j[1], (l - j[2]) / j[3])); m.poe(b.inputs[0], m.vec((s + .5) / 8., (l - P.lc + 4.) / 44.))
        from nos import V; d = m.f('MAXIMUM', m.f('ABSOLUTE', (s - j[0]) / j[1] - .5), m.f('ABSOLUTE', (l - j[2]) / j[3] - .5)); k = m.cor(V(m, a.outputs[0]), V(m, b.outputs[0]), m.passo(.47, .495, d)); r = m.sep(k); return r[0], r[1]
    def mat_pedra(P, nome, media=.055, sat=.35, tom=(1., .97, .95), limo=True):
        cor, rel, md = P.foto(nome); m = Mat('pedra_' + nome); c = m.img(cor, m.uv()); cinza = m.vm('DOT_PRODUCT', c, (.2126, .7152, .0722)); lum = float(md @ np.array([.2126, .7152, .0722])); k = media / lum; c = m.cor(m.vec(cinza, cinza, cinza), c, sat); c = m.vezes(c, tuple(k * a for a in tom)); s, l = P.sl(m); esc, umi = P.umido(m, s, l); z = m.sep(m.geo())[2]
        g = m.ruido(m.geo(), 38., 5, .62); g2 = m.ruido(m.geo(), 6., 3); alto = z - (NIVEL + O.RAMPA * 4.6 + .05); molh = m.corta((1. - m.passo(-.10, .10, alto + (g2 - .5) * .12)) * .85 + esc * (1. - m.passo(.02, .09, z - (s * O.RAMPA + NIVEL))) * .6); c = m.vezes(c, (.72 + .56 * g) * (1. - .45 * molh))
        po = m.passo(.55, .95, m.sep(m.geo('Normal'))[2]) * (1. - molh) * m.passo(.42, .66, g2); c = m.cor(c, (.15, .135, .12), po * .45); n = m.mapa_normal(m.img(rel, m.uv()), 1.) if rel else None; n = m.relevo(g, .0022, .7, n); return m.sai(P.nevoa(m, m.solido(c, m.num(.86, .33, molh), n, Coat_Weight=molh * .5, Coat_Roughness=.10, Coat_IOR=1.33)))
    def mat_coisa(P, nome, rug=.5, mistura=None, forca=.0, ganho=1., transluz=0.):
        cor, rel, md = P.foto(nome); m = Mat('coisa_' + nome); c = m.img(cor, m.uv()); c = m.cor(c, mistura, forca) if mistura else c; s, l = P.sl(m); esc, umi = P.umido(m, s, l); g = m.ruido(m.geo(), 260., 3); c = m.vezes(c, (.80 + .40 * g) * ganho * (1. - .25 * esc)); n = m.mapa_normal(m.img(rel, m.uv()), 1.) if rel else None; b = m.solido(c, m.num(rug, .22, esc), n)
        return m.sai(m.mistura(b, m.passa_luz(c, n), transluz) if transluz else b)
    def texturas(P):
        """areia de perto e de meio: cada ponto e um grao com cor propria"""
        g = np.random.default_rng(3); n, lado = 1024, .512; k = 470; jx, jy = g.random((k, k)), g.random((k, k)); cor = sorteia_grao(g, k * k).reshape(k, k, 3); J, I = np.mgrid[0:n, 0:n]; u, v = (I + .5) / n * k, (J + .5) / n * k; i0, j0 = np.floor(u).astype(int), np.floor(v).astype(int); d1 = np.full((n, n), 9.); C = np.zeros((n, n, 3))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): i, j = (i0 + a) % k, (j0 + b) % k; d = np.hypot(i0 + a + jx[j, i] - u, j0 + b + jy[j, i] - v); z = d < d1; d1 = np.where(z, d, d1); C = np.where(z[..., None], cor[j, i], C)
        C *= np.clip(1.25 - .55 * d1, .55, 1.2)[..., None]; h = np.sqrt(np.clip(1 - d1 * d1, 0, 1)); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .9; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .9; N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); P.media_areia = tuple(float(v) for v in C.reshape(-1, 3).mean(0)); P.t_cor, P.t_nor = imagem('areia_cor', C), imagem('areia_nor', N * .5 + .5); P.t_renda = imagem('renda', P.renda, False); P.t_ond = imagem('ondinha', np.clip(lad('ondinha').z / 8 + .5, 0, 1)); P.fala('media da areia', [round(v, 3) for v in P.media_areia])
        P.janela = (P.sc - 2.1, 3.4, P.lc - .45, 3.4) if P.nome != 'mare' else (P.sc - 2.9, 3.4, P.lc - .6, 3.4); P.relogio = 0.
    def mat_areia(P, grao=False):
        m = Mat('grao' if grao else 'areia'); p = m.geo(); x, y, z = m.sep(p); dist = m.vm('DISTANCE', p, tuple(P.olho))
        if grao: s, l = P.sl(m)
        else: s, l, acima = m.sep(m.attr('sl', 'Vector'))
        esc, umi = P.umido(m, s, l); grande = m.ruido(p, 1.1, 4, .55); medio = m.ruido(p, 11., 3, .55); faixa = m.passo(.50, .66, m.ruido(m.vec(s * 4.2, l * .7, 3.), 1., 4, .6)) * (1. - umi * .4); media = P.media_areia
        if grao:
            r = m.geo('Random Per Island'); q = m.f('FRACT', r * 91.7); c = m.rampa(r, paleta_rampa(), 'CONSTANT'); c = m.vezes(c, .70 + .60 * q); n = None; rug = m.num(.55, .24, esc)
        else:
            u = m.vec(x / .512, y / .512); u2 = m.vec(x * .31 / .512 + y * .95 / .512, y * .31 / .512 - x * .95 / .512); c = m.cor(m.img(P.t_cor, u), m.img(P.t_cor, u2), m.passo(.45, .55, medio)); c = m.cor(c, media, m.passo(2.5, 11., dist)); n = m.mapa_normal(m.img(P.t_nor, u), m.reta(.5, 14., dist, .85, .12)); n = m.relevo(medio, .010, m.reta(1., 30., dist, .25, .6), n); rug = m.num(.90, .36, esc)
        c = m.vezes(c, (.70 + .60 * grande) * (1. - .42 * faixa)); c = m.cor(c, (.19, .165, .145), (1. - umi) * .22); c = m.vezes(c, (1. - .34 * umi) * (1. - .40 * esc)); b = m.solido(c, rug, n, Specular_IOR_Level=m.num(.35, .6, esc)) if grao else m.solido(c, rug, n, Coat_Weight=esc * .35, Coat_Roughness=.22, Coat_IOR=1.33); return m.sai(b if grao else P.nevoa(m, b))

    # ---------------- pedras enterradas de verdade
    def pedras(P):
        M = {}
        for nome, s, l, gz, gx, gy, e, h, tom in ROCHAS:
            k = (nome, tom); M[k] = M.get(k) or P.mat_pedra(nome, tom); me = P.peca[nome].data.copy(); me.materials.clear(); me.materials.append(M[k]); v = co(me) * e; v -= (v.min(0) + v.max(0)) / 2; R = np.array(Matrix.Rotation(math.radians(gz), 3, 'Z') @ Matrix.Rotation(math.radians(gx), 3, 'X') @ Matrix.Rotation(math.radians(gy), 3, 'Y')); v = v @ R.T; x, y = (float(a) for a in COSTA.lugar(s, l)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update()
            o = P.poe(bpy.data.objects.new(f'pedra_{nome}', me)); o.location = (x, y, NIVEL + max(float(perfil(np.array(s))), 0.) + h - float(v[:, 2].max()))
        P.fala(len(ROCHAS), 'pedras')

    # ---------------- chao
    def chao(P):
        d = P.detalhe; f = .0030 / d; P.ll = grade(P.lc + .35, f, .0075 / d, P.lc - (3. if P.nome != 'mare' else 30.), 700.); P.ss = grade(P.sc - .35, f * 1.1, .010 / d, -2.2, 190.); S, Lg = np.meshgrid(P.ss, P.ll); z = altura_sl(S, Lg) - sobe(230, 320, Lg) * 1.5; x, y = COSTA.lugar(S, Lg); me = malha_grade('areia', len(P.ll), len(P.ss)); me.vertices.foreach_set('co', np.stack([x, y, z - .0002], -1).astype(np.float32).ravel()); atributo(me, 'sl', np.stack([S, Lg, S - O.mare(Lg)], -1).reshape(-1, 3)); me.update(); me.materials.append(P.mat_areia()); P.poe(bpy.data.objects.new('areia', me)); P.fala('chao', S.shape)
    def graos(P):
        """grao de areia modelado perto da lente: um ladrilho de 6 cm repetido com giro"""
        g = np.random.default_rng(77); X = E.empacota(.06, 31, .00004, ((.0016, .0011, 2600), (.0011, .0007, 90000), (.0007, .00045, 480000), (.00045, .00030, 700000)), .80); import bmesh; V, F = [], []; base = 0
        for sub, sel in ((2, X[:, 2] > .0011), (1, (X[:, 2] <= .0011) & (X[:, 2] > .00045)), (0, X[:, 2] <= .00045)):
            b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub + 1, radius=1.); iv = np.array([v.co[:] for v in b.verts]); fi = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); Y = X[sel]; n = len(Y); k = g.normal(size=(n, 3, 3)) * 1.1; fa = g.random((n, 1, 3)) * 6.3; w = iv[None] * (1 + .17 * np.sin(np.einsum('vj,nij->nvi', iv, k) * 2 + fa).sum(-1, keepdims=True) * .6); w = w * (.72 + .50 * g.random((n, 1, 3))); a = g.random((n, 3)) * 6.283; ca, sa = np.cos(a), np.sin(a)
            for e, (i, j) in enumerate(((0, 1), (1, 2), (0, 2))): wi = w[..., i] * ca[:, e:e + 1] - w[..., j] * sa[:, e:e + 1]; wj = w[..., i] * sa[:, e:e + 1] + w[..., j] * ca[:, e:e + 1]; w[..., i], w[..., j] = wi, wj
            w = w * Y[:, 2][:, None, None]; w[..., 0] += Y[:, 0:1] - .03; w[..., 1] += Y[:, 1:2] - .03; w[..., 2] += (Y[:, 2] * (-.35 + .55 * g.random(n)))[:, None]; V.append(w.reshape(-1, 3)); F.append((fi[None] + (np.arange(n) * len(iv))[:, None, None] + base).reshape(-1, 3)); base += n * len(iv)
        me = malha_tri('grao', np.vstack(V), np.vstack(F)); me.materials.append(P.mat_areia(True)); oc = P.olho; c = camera(P.nome, 6.); eixo = np.array(c[1][:2]) - np.array(oc[:2]); eixo /= np.hypot(*eixo); alc = {'aberta': 1.75, 'rente': 1.5, 'mare': 1.7}.get(P.nome, .01); abre = math.atan(18 / c[2]) + .10; passo = .0585; k = int(alc / passo) + 2; i, j = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1)); x = oc[0] + i.ravel() * passo; y = oc[1] + j.ravel() * passo; dx, dy = x - oc[0], y - oc[1]; d = np.hypot(dx, dy); f = dx * eixo[0] + dy * eixo[1]; lat = np.abs(dx * eixo[1] - dy * eixo[0]); perto = .10 if P.nome == 'rente' else .20 if P.nome == 'aberta' else .24
        ok = (d < alc) & (f > perto - .08) & (lat < (f + .10) * math.tan(abre) + .06); x, y = x[ok], y[ok]; z = altura(x, y); n = normal(x, y, 0, .02)
        for a, b, h, m in zip(x, y, z, n): o = P.poe(bpy.data.objects.new('g', me)); q = Vector(m).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.matrix_world = Matrix.Translation((a, b, h)) @ q @ Matrix.Rotation(math.pi / 2 * g.integers(4), 4, 'Z')
        P.fala('graos', len(X), 'por ladrilho', len(me.polygons), 'faces', len(x), 'ladrilhos')

    # ---------------- longe: Teide real e mar aberto
    def longe(P):
        d = np.load(os.path.join(AQUI, 'dados/teide_v2.npz')); k = 1 if P.detalhe > .7 else 2; z = np.cumsum(d['dz'].astype(np.int32), 0)[:, ::k] / 10.; r, az = d['r'][:, None], np.radians(d['az'][::k])[None]; queda = r * r / 2 / (6371000 / .87); zz = np.where(z < .6, -6., z) + NIVEL - queda; inc = np.hypot(np.gradient(z, axis=0) / np.gradient(r, axis=0), np.gradient(z, axis=1) / (r * np.gradient(az, axis=1)))
        me = malha_grade('teide', *z.shape); me.vertices.foreach_set('co', np.stack([r * np.sin(az), r * np.cos(az), zz], -1).astype(np.float32).ravel()); atributo(me, 'zi', np.stack([z, np.clip(inc, 0, 3), np.zeros_like(z)], -1).reshape(-1, 3)); me.update(); m = Mat('teide'); h, i, _ = m.sep(m.attr('zi', 'Vector')); n = m.ruido(m.geo(), .0016, 6, .62); n2 = m.ruido(m.geo(), .012, 4, .6); hh = h + (n - .5) * 700.
        c = m.cor((.175, .145, .115), (.125, .120, .085), m.passo(250., 900., hh)); c = m.cor(c, (.040, .058, .036), m.passo(950., 1250., hh) * (1. - m.passo(1950., 2250., hh))); c = m.cor(c, (.155, .120, .098), m.passo(1950., 2300., hh)); c = m.cor(c, (.095, .085, .080), m.passo(.55, 1.0, i) * .6); c = m.vezes(c, .62 + .76 * n2); me.materials.append(m.sai(P.nevoa(m, m.difuso(c, None, .4)))); P.poe(bpy.data.objects.new('teide', me))
        r = np.geomspace(25, 11000, 150); a = np.radians(np.linspace(-84, 45, 430)); P.mr, P.ma = r[:, None].astype(np.float32), a[None].astype(np.float32); P.mx, P.my = P.mr * np.sin(P.ma), P.mr * np.cos(P.ma); s, l = COSTA.beira(P.mx, P.my); P.ms = np.where(l > 690, 30., s).astype(np.float32); g = np.random.default_rng(12); P.ondas = [(math.radians(a), 2 * math.pi / c, h, f) for a, c, h, f in zip(g.normal(62, 24, 26), np.geomspace(2.2, 34, 26) * (.9 + .2 * g.random(26)), .014 * np.geomspace(2.2, 34, 26) ** .72, g.random(26) * 6.28)]; P.m_mar = malha_grade('mar_longe', *P.mx.shape)
        m = Mat('mar_longe'); t = m.no('Value'); P.relogios.append(t); from nos import V; x, y, z = m.sep(m.geo()); tt = V(m, t.outputs[0]); dist = m.vm('DISTANCE', m.geo(), tuple(P.olho)); n = m.relevo(m.ruido(m.vec(x * .9 + tt * .5, y * .9, tt * .35), 1.1, 5, .6), .16, m.reta(20., 900., dist, .9, .25)); F = m.fresnel(n); b = m.mistura(m.difuso((.010, .052, .066), n), m.brilho((1, 1, 1), m.reta(20., 2000., dist, .10, .26), n), F); P.m_mar.materials.append(m.sai(P.nevoa(m, b, 30000.))); P.poe(bpy.data.objects.new('mar_longe', P.m_mar))
    def ondulacao(P, x, y, t):
        """mar aberto: soma de ondas com a velocidade certa de cada comprimento"""
        z = np.zeros(np.shape(x), np.float32)
        for a, k, h, f in P.ondas: z += (h * np.cos(k * (x * math.sin(a) + y * math.cos(a)) - math.sqrt(9.81 * k * math.tanh(k * 6.)) * t + f)).astype(np.float32)
        return z

    # ---------------- agua perto: malha da lamina (segue a beirada) e malha do mar
    def agua_malhas(P):
        m = Mat('agua'); from nos import V; lim, ca, cb = m.sep(m.attr('e1', 'Vector')); w, Dm, um = m.sep(m.attr('e2', 'Vector')); sel, prof, crista = m.sep(m.attr('e3', 'Vector')); l, tex, rip = m.sep(m.attr('e4', 'Vector')); tn = m.no('Value'); P.relogios.append(tn); t = V(m, tn.outputs[0]); p = m.geo(); dist = m.vm('DISTANCE', p, tuple(P.olho)); L = LADO_RENDA
        renda = lambda u, k: m.sep(m.img(P.t_renda, m.vec(u / L + k * .61, l / L + k * .37)))[0]; mordida = m.ruido(p, 55., 3, .6) - .5; xs = m.num(renda(ca, 3), renda(cb, 4), w); xm = renda(um, 7); Ms = m.passo(lim - .02, lim + .05, xs); Mm = m.passo(1. - Dm - .02, 1.05 - Dm, xm); qual = m.passo(-.15, .15, sel * .25 + mordida * 1.4); M = m.num(Mm, Ms * tex, qual)
        ond = lambda a, b: m.sep(m.img(P.t_ond, m.vec(a / 2.4, b / 2.4), interp='Cubic'))[0]; hs = m.num(ond(ca - t * .05, l), ond(cb - t * .05, l + .7), w) + ond(ca * .6 + t * .13, l * .8 + t * .10 + .3) * .8; hm = ond(um * .8 - t * .22, l * .8) + ond(um * .55 + t * .12, l * .6 - t * .15 + .4) * 1.5; h = m.num(hm * 1.6, hs, qual); n = m.relevo(h * rip, .0125, m.reta(1., 26., dist, 1., .45)); F = m.fresnel(n); rug = m.reta(.5, 30., dist, .025, .17)
        T = m.vec(*[m.f('EXPONENT', prof * -k) for k in (9., 3.6, 4.2)]); op = 1. - m.f('EXPONENT', prof * -4.2); fundo_ = m.cor((.055, .078, .066), (.012, .062, .070), m.passo(.08, .9, prof)); corpo = m.mistura(m.difuso(fundo_, n), m.passa_luz((.10, .34, .27), n), .25 + .55 * m.corta(crista)); ag = m.mistura(m.mistura(m.transp(T), corpo, op), m.brilho((1, 1, 1), rug, n), F)
        ne = m.relevo(m.num(xm, xs, qual) * .6 + m.ruido(p, 240., 2) * .5 + m.ruido(p, 42., 3) * 1.2, .010, .8); esp = m.mistura(m.mistura(m.difuso((.84, .86, .86), ne), m.passa_luz((.80, .84, .84), ne), .30), m.brilho((1, 1, 1), .25, ne), .05); P.mat_agua = m.sai(P.nevoa(m, m.mistura(ag, esp, M * .97)))
        d = P.detalhe; P.nA, P.nB, P.nC = int(200 * d ** .5), int(110 * d ** .5), int(70 * d ** .5); u = np.linspace(0, 1, P.nA); P.wA = (1 - (1 - u) ** 2.1)[None].astype(np.float32); u = np.linspace(0, 1, P.nB); P.wB = (.5 - .5 * np.cos(np.pi * u))[None].astype(np.float32); P.wC = np.linspace(0, 1, P.nC)[None].astype(np.float32); P.la = P.ll[P.ll < 690][:, None]; P.me_lam = malha_grade('lamina', len(P.la), P.nA + P.nB + P.nC + 1); P.me_lam.materials.append(P.mat_agua); P.poe(bpy.data.objects.new('lamina', P.me_lam))
        k = P.la[:, 0]; P.lm = k[k > P.lc + (1. if P.nome == 'aberta' else .4 if P.nome == 'rente' else -30)][:, None]; d = np.arange(0, 400); a = np.cumsum(np.r_[0, np.clip((.030 + .0012 * d) / P.detalhe ** .7, 0, .22)]); P.sm = (O.BICO - a[a < 46])[::-1][None].astype(np.float32); P.sm[0, 0] = -47.; P.me_mar = malha_grade('mar', len(P.lm), P.sm.size); P.me_mar.materials.append(P.mat_agua); P.poe(bpy.data.objects.new('mar', P.me_mar)); P.fala('lamina', len(P.la), P.nA + P.nB + P.nC + 1, 'mar', len(P.lm), P.sm.size)
        mb = Mat('bolha'); i = mb.no('PointInfo'); pc, pr = V(mb, i.outputs['Position']), V(mb, i.outputs['Radius']); alto = mb.sep(mb.vm('SUBTRACT', mb.geo(), pc))[2] / pr; F = mb.fresnel(None, .035, 4.2); vid = mb.mistura(mb.transp((.985, .99, .99)), mb.brilho((1, 1, 1), .035), F); miuda = 1. - mb.passo(.00075, .0024, pr); aro = 1. - mb.passo(.03, .24, alto); br = mb.corta(miuda * .62 + aro * mb.num(.75, .35, miuda)); leite = mb.mistura(mb.difuso((.88, .90, .90)), mb.passa_luz((.86, .89, .90)), .42); s = mb.mistura(vid, leite, br * (1. - F)); P.mat_bolha = mb.sai(mb.mistura(mb.transp(), s, mb.f('GREATER_THAN', alto, -.02)))
        g = grupo_pontos(P.mat_bolha); P.me_bol = bpy.data.meshes.new('bolhas'); o = P.poe(bpy.data.objects.new('bolhas', P.me_bol)); o.modifiers.new('pontos', 'NODES').node_group = g
        if P.nome in ('aberta', 'rente'): B = np.load(os.path.join(AQUI, 'dados/bolhas_v1.npz')); P.lb = float(B['lado']); xy = B['xy'] / 65535. * P.lb; r = B['r'] * 1e-6; q, l, a = [], [], []; la, lz = P.lc + (.02 if P.nome == 'rente' else .12), P.lc + 3.0; Q = 1.9; [(q.append(xy[:, 0] + i * P.lb), l.append(xy[:, 1] + j * P.lb + math.floor(la / P.lb) * P.lb), a.append(r)) for i in range(int(Q / P.lb) + 1) for j in range(int((lz - la) / P.lb) + 2)]; q, l, a = map(np.concatenate, (q, l, a)); g = np.random.default_rng(9); dl = l - P.lc; ok = (q < Q) & (l > la) & (l < lz) & (a > .00042 * np.clip(dl / .55, .1, 9) * (.75 + .5 * g.random(len(a)))) & (g.random(len(a)) > sobe(1.9, 2.9, dl)); P.lay = (q[ok].astype(np.float32), l[ok].astype(np.float32), a[ok].astype(np.float32)); P.fala('bolhas por onda', int(ok.sum()))
        else: P.lay = None
    def _agua(P, t):
        l = P.la; W = O.na_rampa(l, t); n = W[-1]; a = W[-2] if len(W) > 1 else None; F = np.maximum(n.frente, O.BICO); Ea = np.maximum(a.frente, O.BICO) if a else F; E_ = np.maximum(F, Ea); topo = np.full(l.shape, O.BICO, np.float32)
        for o in W: topo = np.maximum(topo, np.where(o.tp > o.tu, o.R, np.where(o.tp > 0, o.frente, O.BICO)))
        Lim = np.maximum(E_, topo); s = np.concatenate([O.BICO + (F - O.BICO) * P.wA, F + 3e-4 + (E_ - F) * P.wB, E_ + 5e-4 + (Lim - E_) * P.wC, Lim + .012], 1).astype(np.float32); A, B = P.nA, P.nA + P.nB; fi = O.filme(s, W); h = fi.copy(); lim = np.full(s.shape, 2., np.float32); ca, cb, w, v = (np.zeros(s.shape, np.float32) for _ in range(4))
        def trecho(o, x):
            sx = s[:, x]; seco = o.tp > o.tu; hh = o.lamina(sx); hh = np.where(seco, np.maximum(hh, .0010), hh); D, q, preso = o.espuma(sx); c1, c2, ww = o.fases(sx, q); c1 = np.where(preso, sx, c1); c2 = np.where(preso, sx, c2); ww = np.where(preso, 0, ww); dentro = sx <= o.frente; h[:, x] = np.where(dentro, hh, h[:, x]); lim[:, x] = np.where(D > .004, O.limiar(D, ww), 2.); ca[:, x], cb[:, x], w[:, x] = c1, c2, ww; v[:, x] = np.where(dentro, o.velocidade(sx), 0)
        trecho(n, slice(0, A)); volta = a is None or t > O.ONDAS[n.i][0] + 2.6; trecho(n if volta else a, slice(A, None)); bed = O.fundo(s); sup = bed + h; m = s < .9; eta = np.full(s.shape, -9., np.float32); Dm, um, cr = (np.zeros(s.shape, np.float32) for _ in range(3)); L1 = np.broadcast_to(l, s.shape); um[:] = s
        if m.any(): e, d, u, q, ve = O.mar(s[m], L1[m], t); eta[m] = e + O.onda_miuda(s[m], L1[m], t) * sobe(.2, -.8, s[m]); Dm[m], um[m] = d, u; cr[m] = sobe(.06, .24, e); v[m] = np.where(eta[m] > sup[m], ve, v[m])
        z = (sup + eta + np.sqrt(np.square(sup - eta) + .004 ** 2)) / 2; z = np.where(eta < -5, sup, z); z[:, -1] = bed[:, -1] - .006; x, y = COSTA.lugar(s, l); tx, ty = COSTA.em(l)[2:]; dist = np.hypot(x - P.olho[0], y - P.olho[1]); tex = sobe(.75, 1.9, dist) if P.lay is not None else np.ones_like(dist); riz = np.where(eta > sup, 1., np.clip(h / .007, .04, 1.)); me = P.me_lam; me.vertices.foreach_set('co', np.stack([x, y, z + NIVEL], -1).astype(np.float32).ravel())
        for k, c in (('e1', (lim, ca, cb)), ('e2', (w, Dm, um)), ('e3', (np.clip((sup - eta) / .010, -5, 5), np.maximum(z - bed, 0), cr)), ('e4', (L1, tex, riz)), ('velocity', (v * ty, -v * tx, np.zeros_like(v)))): atributo(me, k, np.stack(c, -1).reshape(-1, 3))
        me.update()
        s, l = P.sm, P.lm; e, D, u, q, ve = O.mar(s, l, t); x, y = COSTA.lugar(s, l); pf = sobe(-14., -44., s); z = e * (1 - .55 * pf) + O.onda_miuda(s, l, t) * (1 - .6 * pf) + P.ondulacao(x, y, t) * pf; z[:, 0] -= .9; prof = z - O.fundo(s); tx, ty = COSTA.em(l)[2:]; L1 = np.broadcast_to(l, e.shape); u1 = np.ones_like(e); me = P.me_mar; me.vertices.foreach_set('co', np.stack([x, y, z + NIVEL], -1).astype(np.float32).ravel())
        for k, c in (('e1', (u1 * 2, u, u)), ('e2', (u1 * 0, D, u)), ('e3', (u1 * -5, prof, sobe(.06, .24, e))), ('e4', (L1, u1, u1)), ('velocity', (ve * ty, -ve * tx, u1 * 0))): atributo(me, k, np.stack(c, -1).reshape(-1, 3))
        me.update(); z = P.ondulacao(P.mx, P.my, t) * sobe(25, 60, P.mr) - P.mr ** 2 / 2 / (6371000 / .87); P.m_mar.vertices.foreach_set('co', np.stack([P.mx, P.my, np.where(P.ms > -43.5, -1.6, z) + NIVEL], -1).astype(np.float32).ravel()); P.m_mar.update()
    def _bolhas(P, t):
        X = []
        if P.lay is not None:
            ativas = [i for i, (T, R, k) in enumerate(O.ONDAS) if T + .05 < t < T + 13]
            for i in ativas:
                if i not in P.bolhas: P.bolhas[i] = O.Bolhas(i, *P.lay, P.renda, LADO_RENDA)
                b = P.bolhas[i]; j, s, enc = b.agora(t, [k for k in range(len(O.ONDAS)) if k > i and O.ONDAS[k][0] - .5 < t])
                if not len(j): continue
                l = b.l[j]; o = O.Onda(i, l, t); h = np.where(enc, np.maximum(O.filme(s, [o]), .0004), np.maximum(o.lamina(s), .0008)); te = np.minimum(o.tp, b.ts[j]); r = b.r[j] * (.60 + .40 * sobe(.6, 2.1, te)); x, y = COSTA.lugar(s, l); v = np.where(enc, 0, o.velocidade(s)); X.append(np.stack([x, y, NIVEL + O.fundo(s) + h + r * np.where(r > .0016, -.06, .15) + np.where(r < .0016, b.u[j] * .0009, 0), r, v], -1))
        X = np.concatenate(X) if X else np.zeros((1, 5)); dx, dy = X[:, 0] - P.olho[0], X[:, 1] - P.olho[1]; d = np.hypot(dx, dy); X = X[(d > .07) & (X[:, 3] > .00035 * d)] if len(X) > 1 else X; me = P.me_bol; me.clear_geometry(); me.vertices.add(len(X)); me.vertices.foreach_set('co', X[:, :3].astype(np.float32).ravel()); atributo(me, 'raio', X[:, 3]); atributo(me, 'velocity', np.stack([X[:, 4] * CF, -X[:, 4] * SF, X[:, 4] * 0], -1)); me.update(); P.n_bolhas = len(X)
    def _umidade(P, t):
        """mapas de molhado: um fino na frente da camera, outro largo. Imagem nova a cada quadro, para a placa nunca reaproveitar a velha"""
        def mapa(nome, s, l): L = l[:, None]; return imagem(f'{nome}_{t:.3f}', np.stack([O.escuro(s[None], L, t), 1 - sobe(-.55, .30, s[None] - O.mare(L) + .10 * lad('mancha')(s[None], L)), np.zeros((len(l), len(s)))], -1))
        j = P.janela; n = int(1100 * P.detalhe ** .5); velhas = {x for a, b in P.nos_umido for x in (a.image, b.image) if x}; a = mapa('perto', (j[0] + (np.arange(n) + .5) / n * j[1]).astype(np.float32), (j[2] + (np.arange(n) + .5) / n * j[3]).astype(np.float32)); b = mapa('largo', ((np.arange(640) + .5) / 640 * 8. - .5).astype(np.float32), (P.lc - 4. + (np.arange(1100) + .5) / 1100 * 44.).astype(np.float32))
        for x, y in P.nos_umido: x.image, y.image = a, b
        for v in velhas: bpy.data.images.remove(v)

    # ---------------- o que o mar largou
    def coisa(P, nome, me, x, y, z, e, giro, tombo=(0, 0), fundo=0.):
        """poe a peca com o ponto mais baixo `fundo` metros abaixo do chao, inclinada como o chao"""
        if me.name not in P.amostra: v = co(me); P.amostra[me.name] = v[:: max(1, len(v) // 1500)].copy()
        n = Vector(normal(np.array(x), np.array(y), 0, .012).tolist()); M = n.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(giro, 3, 'Z') @ Matrix.Rotation(tombo[0], 3, 'X') @ Matrix.Rotation(tombo[1], 3, 'Y') * e; o = P.poe(bpy.data.objects.new(nome, me)); o.matrix_world = Matrix.Translation((x, y, z - float((P.amostra[me.name] @ np.array(M)[2]).min()) - fundo)) @ M.to_4x4(); return o
    def alga(P, s, l, e, giro, corte=None, afunda=.012, semente=0):
        """monte de alga do escaneamento, deitado no nosso chao ponto por ponto; `corte` = (x, y, raio) tira so um tufo"""
        me0 = P.peca['kelp'].data; v = co(me0).copy(); ct = (v[:, :2].min(0) + v[:, :2].max(0)) / 2
        if corte is not None: cx, cy, r = corte; v[:, :2] -= ct; f = np.empty(len(me0.polygons) * 3, np.int32); me0.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 3); a = np.arctan2(v[:, 1] - cy, v[:, 0] - cx); dd = np.hypot(v[:, 0] - cx, v[:, 1] - cy) / (r * (1 + .25 * np.sin(3 * a + semente) + .15 * np.sin(7 * a + 2 * semente))); ok = (dd[f] < 1).all(1); v[:, 2] *= np.clip(1.25 - dd, .15, 1) * .55; v[:, 0] -= cx; v[:, 1] -= cy
        else: v[:, :2] -= ct; ok = None
        v *= e; c, si = math.cos(giro), math.sin(giro); x0, y0 = (float(a) for a in COSTA.lugar(s, l)); x, y = x0 + v[:, 0] * c - v[:, 1] * si, y0 + v[:, 0] * si + v[:, 1] * c; z = altura(x, y) + v[:, 2] - afunda * e; me = me0.copy(); me.vertices.foreach_set('co', np.stack([x, y, z], -1).astype(np.float32).ravel())
        if ok is not None: import bmesh; b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(~ok)[0]], context='FACES'); b.to_mesh(me); b.free()
        me.materials.clear(); me.materials.append(P.m_alga); me.update(); return P.poe(bpy.data.objects.new('alga', me))
    def linha_de_mare(P):
        """a onda larga o que carrega no ponto mais alto: o grande em cima, na beirada certinha; o miudo escorre um pouco para baixo; mais coisa nas pontas das linguas"""
        g = np.random.default_rng(41); P.m_alga = P.mat_coisa('kelp', .42, None, 0, 1.15, .18); mare = lambda l: float(O.mare(np.array(l)))
        for s_, l, e, gi, corte in ((4.255, .318, .18, .6, (.1, .1, .36)), (4.40, .37, .22, 2.0, (.25, .1, .42)), (4.55, .47, .24, 3.9, (-.35, .25, .42)), (4.33, .36, .15, 5.0, (.5, .1, .30)), (4.48, .42, .15, 1.2, (-.1, .3, .30)), (4.19, .29, .14, 2.9, (.2, -.3, .22)), (4.66, .60, .22, .3, (.1, -.35, .38)), (4.10, 1.30, .14, 4., (.3, .1, .22)), (4.30, .74, .12, 1., (-.3, -.1, .20))): P.alga(s_, l, e, gi, corte, .03, s_ * 7)
        for l, ds, e, gi, corte in ((1.15, .0, .20, 1., (.25, .1, .40)), (1.75, .05, .17, .4, None), (2.45, -.02, .24, 2., (-.35, .25, .40)), (3.15, .03, .22, 3.3, (.1, -.35, .36)), (4.36, .0, .12, 2.3, None), (4.62, -.03, .15, .2, (.5, .1, .30)), (4.92, .02, .18, 5., (-.1, .3, .34)), (5.25, -.04, .15, 1.7, (.2, .2, .28)), (5.7, .04, .25, 4., (-.3, -.1, .42)), (6.5, .05, .24, 2.3, None), (8.3, .08, .30, 4.1, None), (10.4, 0, .3, 2., (.2, .1, .45)), (13.5, .1, .42, 1.1, None), (20., .1, .5, 5., None), (-4.9, .1, .33, 3., None), (-7.2, .0, .25, .9, (.3, .1, .40)), (-6.2, .03, .22, 2.9, (-.25, .2, .36))): P.alga(mare(l) + ds, l, e, gi, corte, .03, l)
        G = [('concha_a', .30, .55), ('concha_b', .26, .5), ('concha_c', .42, .6), ('concha_d', .40, .6), ('torre', .42, .5), ('caramujo', .9, .5), ('craca', .8, .9), ('torcida', .6, .5), ('leque', .8, .6)]; mi = [n for n in P.peca if n.startswith('caco_') and 'vieira' not in n]; M = {}
        def mat(n):
            b = n.replace('caco_', '').rsplit('_', 1)[0] if n.startswith('caco_') else n
            if b not in M: M[b] = P.mat_coisa(b, .5, (.62, .56, .48), .30 if b != 'craca' else .0, .92)
            return M[b]
        def poe(n, s, l, e, fundo, tombo):
            x, y = (float(a) for a in COSTA.lugar(s, l))
            if not livre(x, y, .03): return
            me = P.peca[n].data
            if not me.get('ok'): a = mat(n); [me.materials.__setitem__(i, a) for i in range(len(me.materials))]; me['ok'] = 1
            P.coisa(n, me, x, y, float(altura(x, y)), e, g.random() * 6.28, tombo, fundo)
        MAO = (('concha_b', 4.254, .147, .46, 2.2, .15, .1, .25), ('leque', 4.336, .202, 1.05, .9, .0, .0, .2), ('concha_a', 4.148, .252, .43, 4.0, 3.3, .1, .3), ('torre', 4.30, .06, .5, 1.1, 1.3, .1, .3), ('concha_c', 4.47, .28, .55, 5.2, 3.1, .2, .2), ('craca', 4.60, .30, 1.0, 2., 0, 0, .2))
        for n, s_, l, e, gi, tx, ty, af in MAO: x, y = (float(a) for a in COSTA.lugar(s_, l)); me = P.peca[n].data; a = mat(n); [me.materials.__setitem__(i, a) for i in range(len(me.materials))]; me['ok'] = 1; P.coisa(n, me, x, y, float(altura(x, y)), e, gi, (tx, ty), af * float(min(P.peca[n].dimensions)) * e)
        faixa = [(-12., 9., 1.), (9., 34., .16)]; ng = nm = 0
        for l0, l1, dens in faixa:
            for _ in range(int((l1 - l0) * 9 * dens)):                                    # inteiras: na beirada de cima
                n, e, af = G[g.integers(len(G))]; l = l0 + (l1 - l0) * g.random(); e *= .7 + .5 * g.random(); t = float(max(P.peca[n].dimensions)) * e; poe(n, mare(l) + g.normal(.02, .03) - .02, l, e, t * .10, (math.pi * (g.random() < .5) + g.normal(0, .25), g.normal(0, .25))); ng += 1
            for _ in range(int((l1 - l0) * 75 * dens)):                                   # cacos: caem para o lado do mar
                n = mi[g.integers(len(mi))]; l = l0 + (l1 - l0) * g.random(); e = .28 + .75 * g.random() ** 2; poe(n, mare(l) + .03 - g.exponential(.10), l, e, .001, (g.normal(0, .35) + math.pi * (g.random() < .5), g.normal(0, .35))); nm += 1
        for n in ('seixo', 'rock_09_0', 'moon_rock_01_0'):                                 # pedrinha escura, mais embaixo e espalhada
            me = P.peca[n].data; a = P.mat_pedra(n, .050 if n != 'moon_rock_01_0' else .09, .25); me.materials.clear(); me.materials.append(a); t = float(max(P.peca[n].dimensions))
            for _ in range(330):
                l = -11 + 30 * g.random() ** 1.3; s = mare(l) - g.exponential(.30) + .06 if g.random() < .62 else 1.6 + 6.5 * g.random(); d = .004 + .022 * g.random() ** 2.4; x, y = (float(a) for a in COSTA.lugar(s, l))
                if livre(x, y, d): P.coisa(n, me, x, y, float(altura(x, y)), d / t, g.random() * 6.28, (g.normal(0, .5), g.normal(0, .5)), d * .22)
        for n, e in (('coral_osso', .7), ('coral_graveto', .5)):
            for _ in range(14): l = -9 + 20 * g.random(); poe(n, mare(l) + .02 - g.exponential(.05), l, e * (.5 + .6 * g.random()), .001, (math.pi / 2 * (n == 'coral_osso'), 0))
        for i in range(26): n = f'dry_branches_medium_01_{g.integers(3)}'; l = -9 + 30 * g.random() ** 1.2; s = mare(l) + g.normal(.05, .05); x, y = (float(a) for a in COSTA.lugar(s, l)); livre(x, y, .08) and P.coisa('graveto', P.peca[n].data, x, y, float(altura(x, y)), .05 + .11 * g.random() ** 2, FI + g.normal(0, .5), (0, 0), .002)
        P.fala('linha de mare:', ng, 'conchas', nm, 'cacos')
    def plantas(P):
        """planta rasteira so na areia alta e seca, em moitas; arbusto na duna"""
        g = np.random.default_rng(8); A = P.peca['leipoldtia_schultzei_0'].data; B = [P.peca[f'crystalline_iceplant_{i}'].data for i in range(6)]; C = [P.peca[f'searsia_lucida_{i}'].data for i in range(7)]; D = [P.peca[f'grass_medium_02_{i}'].data for i in range(5)]; secos = set()
        for me in [A] + B + C + D:
            for m in me.materials:
                if m and m.name not in secos and m.use_nodes:
                    secos.add(m.name); nt = m.node_tree
                    for k in [k for k in nt.links if k.to_node.type == 'BSDF_PRINCIPLED' and k.to_socket.name == 'Base Color']: h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = .485; h.inputs['Saturation'].default_value = .62; h.inputs['Value'].default_value = 1.15; a, b = k.from_socket, k.to_socket; nt.links.remove(k); nt.links.new(a, h.inputs['Color']); nt.links.new(h.outputs[0], b)
        cont = 0
        def moita(s, l, raio, n, tam, tipos):
            nonlocal cont
            for _ in range(n): r = raio * math.sqrt(g.random()); a = g.random() * 6.28; x, y = (float(v) for v in COSTA.lugar(s + r * math.cos(a), l + r * math.sin(a))); me = tipos[g.integers(len(tipos))]; P.coisa('planta', me, x, y, float(altura(x, y)), tam * (.55 + .7 * g.random()), g.random() * 6.28, (g.normal(0, .08), g.normal(0, .08)), .01); cont += 1
        for s, l, r, n in ((7.9, 3.2, .7, 8), (8.6, 6.5, .9, 10), (7.6, 9.8, .8, 9), (9.4, 12., 1.4, 14), (8.2, 16.5, 1.2, 12), (10.5, 20., 2., 18), (8.9, 26., 1.8, 16), (11., 33., 2.5, 22), (7.8, -4.2, .6, 7), (8.8, .2, .8, 9)): moita(s, l, r, n, 1., [A]); moita(s, l, r * 1.3, n // 2, .8, B); moita(s, l, r * 1.2, n // 3, 1., D)
        for _ in range(70): s = 15 + 60 * g.random() ** 1.3; l = 2 + 190 * g.random() ** 1.5; moita(s, l, 1.5 + 2 * g.random(), int(2 + 5 * g.random()), .9 + .6 * g.random(), C if g.random() < .55 else [A] + D)
        P.fala(cont, 'plantas')

    # ---------------- o tempo
    def atualiza(P, t, quadro=None):
        t0 = time.time(); P.t = t; q = t * QPS if quadro is None else quadro;
        for n in P.relogios: n.outputs[0].default_value = t
        P._umidade(t); P._agua(t); P._bolhas(t); o = P.camera_obj; c = o.data
        if o.animation_data: o.animation_data_clear()
        for dq in (-.5, 0, .5):
            L, A, lente, f, foco = camera(P.nome, t + dq / QPS); o.location = L; o.rotation_euler = (Vector(A) - Vector(L)).to_track_quat('-Z', 'Y').to_euler(); o.keyframe_insert('location', frame=q + dq); o.keyframe_insert('rotation_euler', frame=q + dq)
        L, A, c.lens, c.dof.aperture_fstop, c.dof.focus_distance = camera(P.nome, t); P.cena.frame_set(int(math.floor(q)), subframe=q - math.floor(q)); return time.time() - t0


PALETA = ((.42, (.022, .021, .022)), (.24, (.060, .056, .054)), (.11, (.115, .100, .088)), (.07, (.105, .062, .038)), (.04, (.150, .070, .038)), (.055, (.46, .41, .34)), (.035, (.30, .26, .21)), (.015, (.60, .57, .52)), (.015, (.13, .15, .05)))
def sorteia_grao(g, n): p = np.array([a for a, _ in PALETA]); c = np.array([b for _, b in PALETA]); return c[g.choice(len(p), n, p=p / p.sum())] * (.7 + .6 * g.random((n, 1)))
def paleta_rampa():
    p = np.cumsum([0] + [a for a, _ in PALETA]); return [(float(a / p[-1]), c) for a, (_, c) in zip(p, PALETA)]


def ajusta_render(cena, P, larg=1920, alt=1080, amostras=64, placa=False, guarda=True):
    r = cena.render; r.engine = 'CYCLES'; c = cena.cycles; c.device = 'GPU' if placa else 'CPU'; c.samples = amostras; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = 16; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.use_animated_seed = True
    c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 48; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3.; c.sample_clamp_direct = 30.; r.resolution_x, r.resolution_y, r.resolution_percentage = larg, alt, 100; r.fps = QPS; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = guarda
    v = cena.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = P.ev; cena.render.film_transparent = False
def monta(cena, camera='aberta', detalhe=1., grao=True): return Praia(cena, camera, detalhe, grao)
LUGARES = {k: _lug(k) for k in ONDE}
