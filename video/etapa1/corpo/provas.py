# provas.py <corpo.blend> <esqueleto.json> <o que> [peso]: poses extremas de cada junta em close, teste de fresta e poses com nome
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import krav, junta as jt
from PIL import Image, ImageDraw
arq, ej, oque = argumentos()[:3]; peso = argumentos()[3] if len(argumentos()) > 3 else 'perto'
vazio(); esq = krav.le_esqueleto(ej); obj = krav.carrega(arq, peso); pc = esq['pecas']; luzes(); c = bpy.context.scene; [print('IMAGEM', i.name, i.colorspace_settings.name, tuple(i.size), i.depth) for i in bpy.data.images if i.name.startswith('krav')]; c.render.use_persistent_data = True; diz('carregado', len(obj))
FILHO = {'coxa': 'mero', 'mero': 'carpo', 'carpo': 'propodo', 'propodo': 'dactilo', 'base': 'mero', 'palma': 'dedo'}


def poe(ang, corpo=None):
    M = krav.mundo(esq, ang, corpo); krav.posa(obj, M, esq); bpy.context.view_layer.update(); return M


def mathutils_quat(d):
    import mathutils
    return mathutils.Vector(d).to_track_quat('-Z', 'Y')


def escreve(im, t, cor=(255, 255, 255)):
    ImageDraw.Draw(im).text((6, 4), t, fill=cor, font=fonte(17), stroke_width=2, stroke_fill=(0, 0, 0)); return im


def raio_x():
    """frente cinza, avesso rosa-choque: avesso a vista quer dizer fresta. Peca com pass_index 1 (o corpo, com os vizinhos escondidos) sai verde e nao conta: sao os encaixes vazios dos outros membros"""
    m = bpy.data.materials.get('raio_x')
    if not m:
        m = bpy.data.materials.new('raio_x'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); a = t.nodes.new('ShaderNodeEmission'); a.inputs[0].default_value = (.2, .2, .2, 1); b = t.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1, 0, 1, 1); d = t.nodes.new('ShaderNodeEmission'); d.inputs[0].default_value = (0, 1, 0, 1); oi = t.nodes.new('ShaderNodeObjectInfo'); y = t.nodes.new('ShaderNodeMixShader'); t.links.new(oi.outputs['Object Index'], y.inputs[0]); t.links.new(b.outputs[0], y.inputs[1]); t.links.new(d.outputs[0], y.inputs[2]); x = t.nodes.new('ShaderNodeMixShader'); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(a.outputs[0], x.inputs[1]); t.links.new(y.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], s.inputs[0])
    return m


def conta_avesso(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(int); return int(((a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] > 200)).sum())


def eixo_da(n):
    """direcao da peca: do pivo dela para o da filha (ou ponta)"""
    f = [x for x in pc if pc[x].get('pai') == n and not x.startswith('dobra')]; q = pc[n].get('ponta') or (pc[f[0]]['pivo'] if f else pc[n]['pivo']); return jt.uni(np.array(q) - pc[n]['pivo'])


TAM = {'coxa': .034, 'mero': .03, 'carpo': .022, 'propodo': .02, 'dactilo': .017, 'base': .05, 'palma': .042, 'dedo': .034}
if oque.startswith('extremos'):   # extremos:<pecas> na faixa que o ANDAR usa; extremos_limite:<pecas> no limite do esqueleto
    so = oque.split(':')[1].split(',') if ':' in oque else None; FX = json.load(open(AQUI + '/faixa_andar.json'))['faixa']; no_limite = oque.startswith('extremos_limite')
    lista = [n for n in pc if n in FX and (so is None or any(n.startswith(s) for s in so))]; total = 0; rel = {}; grupos = {}; raio = {}; meio = {n: [(a + b) / 2 for a, b in FX[n]] for n in FX}
    for n in lista:
        fam = n.rsplit('_', 1)[0]; seg = n.split('_')[-1]; raiz = seg in ('coxa', 'base')
        for m, o in obj.items(): o.hide_render = not raiz and not (fam in m or (m == 'corpo' and seg == 'mero')); o.pass_index = int(not raiz and fam not in m)
        for k, a in enumerate(pc[n]['eixos']):
            lo, hi = (pc[n]['limites'] if no_limite else FX[n])[k]; tam = TAM.get(seg, .03) * (1.6 if n.startswith('pinca') and seg in ('carpo', 'mero') else 1); ims = []
            for g, lado in ((lo, -1), (lo, 1), (hi, -1), (hi, 1)):
                ang = {m: list(v) for m, v in meio.items()}; ang[n][k] = g; M = poe(ang); R_ = M[pc[n]['pai']][:3, :3]; e = R_ @ eixo_da(n); a_ = R_ @ jt.uni(a); pv = (M[n] @ np.r_[pc[n]['pivo'], 1])[:3]; o = jt.uni(jt.uni(np.cross(e, a_)) * lado + .35 * a_ + .25 * e); camera_orto(pv, o, e, tam, (480, 480), 1.)
                ims.append(escreve(Image.open(fotografa('x', 12)).convert('RGB'), '%s eixo %d  %+d' % (n, k + 1, g))); c.view_layers[0].material_override = raio_x(); f = fotografa('y', 4, True); q = conta_avesso(f); rx = Image.open(f).convert('RGB'); c.view_layers[0].material_override = None; total += q; r_ = '%s %d %+d %s' % (n, k, g, 'AB'[lado > 0]); rel[r_] = q; raio[r_] = rx
                if q: escreve(ims[-1], '\n\navesso %d' % q, (255, 80, 255))
            grupos.setdefault(fam, []).extend(ims)
        diz(n)
    for g, ims in grupos.items(): folha(ims, 4, 'extremos_' + g, 2000, 86)
    pior = sorted(rel, key=lambda k: -rel[k])[:16]; folha([escreve(raio[k].copy(), '%s: %d' % (k, rel[k])) for k in pior], 4, 'raio_x', 2000, 86)
    print('AVESSO total', total, json.dumps({k: rel[k] for k in sorted(rel, key=lambda k: -rel[k]) if rel[k]}))
if oque == 'zero':
    poe({}); P = np.array([[0, 0, 0]]); ims = []
    for nome, o, cima in (('frente', (0, -1, 0), (0, 0, 1)), ('direita', (-1, 0, 0), (0, 0, 1)), ('cima', (0, 0, 1), (0, 1, 0)), ('baixo', (0, 0, -1), (0, -1, 0)), ('tras', (0, 1, 0), (0, 0, 1)), ('tres quartos', (.7, -1, .6), (0, 0, 1))):
        camera_orto((0, .01, -.02), o, cima, .2, (900, 760), 1.); ims.append(escreve(Image.open(fotografa('x', 20)).convert('RGB'), nome))
    folha(ims, 3, 'zero', 2000, 88)

def camera_foto(alvo, azimute, sobe, dist, lente, res):
    """camera de lente: azimute 0 = de frente para o bicho, 90 = do lado esquerdo dele (+x)"""
    import mathutils
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in c.collection.objects: c.collection.objects.link(cam)
    a, e = np.radians(azimute), np.radians(sobe); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); cam.data.type = 'PERSP'; cam.data.lens = lente; cam.data.sensor_width = 36; cam.data.clip_start = .005; cam.data.clip_end = 20; cam.location = (np.array(alvo) + d * dist).tolist(); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = mathutils.Vector((-d).tolist()).to_track_quat('-Z', 'Y'); c.camera = cam; c.render.resolution_x, c.render.resolution_y = res


def chao(liga=True):
    o = bpy.data.objects.get('chao')
    if not o: bpy.ops.mesh.primitive_plane_add(size=6); o = bpy.context.object; o.name = 'chao'; o.data.materials.append(material('chao', cor=(.32, .31, .30, 1), rug=.9))
    o.hide_render = not liga


VISTAS = [('frente', 0, 5, 1), ('lado', -90, 6, 1), ('tras', 180, 8, 1), ('cima', 0, 88, 1), ('tres quartos', -38, 14, 1), ('rente ao chao', 20, 2, 1), ('baixo', 0, -70, 0), ('tras baixo', 150, -12, 0), ('lado baixo', -75, -25, 0)]
def avesso(rot, n=3):
    c.view_layers[0].material_override = raio_x(); q = conta_avesso(fotografa('y', n, True)); c.view_layers[0].material_override = None
    if q: print('AVESSO', rot, q)
    return q


if oque.startswith('poses'):   # poses:nome,nome  (do esqueleto ou de alvos_prova)
    import pose
    AP = json.load(open(AQUI + '/ajustes.json'))['alvos_prova']; quer = oque.split(':')[1].split(',')
    for nome in quer:
        if nome in AP: R, rel = pose.calcula(esq, {nome: AP[nome]}); ang = R[nome]; C0 = AP[nome]['corpo']; [print('POSE', nome, q, json.dumps(rel[nome][q])) for q in rel[nome]]
        else: ang = esq['poses'][nome]; C0 = esq['corpo_na_pose'][nome]
        poe(ang, pose.corpo(C0)); ims = []; extra = []; a = AP.get(nome, {})
        if 'trouxa' in a: bpy.ops.mesh.primitive_uv_sphere_add(radius=.013, location=a['trouxa']); extra.append(bpy.context.object)
        if 'furo' in a:
            for z_, r in ((0, .022), (-.03, .016)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.0006, location=(*a['furo'], z_)); extra.append(bpy.context.object)
        for v, az, el, com in VISTAS:
            chao(bool(com) and 'furo' not in a); camera_foto((0, -.005, .022), az, el, .62, 85, (900, 630)); im = Image.open(fotografa('x', 20)).convert('RGB'); chao(False); q = avesso('%s %s' % (nome, v)); ims.append(escreve(im, '%s %s%s' % (nome, v, '  avesso %d' % q if q else '')))
        folha(ims, 3, 'pose_' + nome, 2000, 88); diz('pose', nome)
        for o in extra: bpy.data.objects.remove(o)
if oque in ('quem', 'rosto') or oque.startswith('planos'):   # tiro: de quem e o pixel
    import mathutils
    def ilha(o, i):
        m = o.data; F = np.empty(len(m.polygons) * 3, int); m.loops.foreach_get('vertex_index', F); F = F.reshape(-1, 3); l = np.arange(len(m.vertices))
        while True:
            b = l.copy(); np.minimum.at(b, F, l[F].min(1)[:, None]); b = b[b]
            if (b == l).all(): break
            l = b
        k = l[F[:, 0]]; return int((k == k[i]).sum()), len(F)
    dono = {o.name: n for n, o in obj.items()}; ch = bpy.data.objects.get('chao')
    def tiro(rot, res, pts):
        bpy.context.view_layer.update(); cam = c.camera; c.render.resolution_x, c.render.resolution_y = res; q = [cam.matrix_world @ v for v in cam.data.view_frame(scene=c)]; o0 = cam.matrix_world.translation; x0 = min(q, key=lambda v: (cam.matrix_world.inverted() @ v).x + -(cam.matrix_world.inverted() @ v).y); loc = [cam.matrix_world.inverted() @ v for v in q]; xs = [v.x for v in loc]; ys = [v.y for v in loc]; z = loc[0].z
        for px, py in pts:
            d = (cam.matrix_world @ mathutils.Vector((min(xs) + (max(xs) - min(xs)) * px / res[0], max(ys) - (max(ys) - min(ys)) * py / res[1], z)) - o0).normalized(); p = o0.copy()
            for k in range(3):
                ok, h, nn, i, o, _ = c.ray_cast(bpy.context.evaluated_depsgraph_get(), p, d)
                if not ok: break
                nm = dono.get(o.name, o.name); loc_ = (np.array(pc[nm.replace('dobra_', '')]['pivo']) + np.array(o.matrix_world.inverted() @ h)) * 1000 if nm.replace('dobra_', '') in pc else None
                print('QUEM', rot, (px, py), 'toque', k + 1, nm, 'scan_mm', None if loc_ is None else loc_.round(1).tolist(), 'dist_pivo', None if loc_ is None else round(float(np.linalg.norm(np.array(o.matrix_world.inverted() @ h))) * 1000, 1), 'avesso' if nn.dot(d) > 0 else 'frente', 'dentro' if 'dentro' in o.data.attributes and max(o.data.attributes['dentro'].data[v].value for v in o.data.polygons[i].vertices) > .5 else '', 'pedaco %d de %d' % ilha(o, i) if nm != 'chao' else '', flush=True); p = h + d * 2e-5
if oque == 'rosto':   # o lugar que o bloco ROSTO ocupa, aberto com a funcao dele
    import pose, importlib.util
    sp = importlib.util.spec_from_file_location('recorte_rosto', PH + '/rosto_recorte.py'); rr = importlib.util.module_from_spec(sp); sp.loader.exec_module(rr); antes = len(obj['corpo'].data.polygons); k = krav.tira_rosto(obj, rr.apaga); print('ROSTO tirou', k, 'de', antes, 'faces; sobram', len(obj['corpo'].data.polygons)); [print('ROSTO em', p_, 'tirou', krav.tira_rosto(x_, rr.apaga), 'sobram', len(x_['corpo'].data.polygons)) or [setattr(o_, 'hide_render', True) for o_ in x_.values()] for p_, x_ in ((q_, krav.carrega(arq, q_)) for q_ in ('medio', 'multidao'))]; M = poe(esq['poses']['descanso'], pose.corpo(esq['corpo_na_pose']['descanso'])); chao(); ims = []
    for az, el, d_ in ((0, 5, .45), (-38, 14, .45), (38, 14, .45), (0, 45, .45), (150, 40, .3), (25, 30, .25)): chao(el > 0); camera_foto((0, -.02, .03), az, el, d_, 85, (900, 700)); ims.append(escreve(Image.open(fotografa('x', 20)).convert('RGB'), 'azimute %d sobe %d' % (az, el)))
    folha(ims, 3, 'rosto', 2000, 88)
    chao(False); [(camera_foto((0, -.02, .03), az, el, d_, 85, (900, 700)), tiro('rosto %d' % az, (900, 700), pts)) for az, el, d_, pts in ((38, 14, .45, ((385, 270), (386, 276), (380, 262))), (25, 30, .25, ((270, 151), (262, 142), (276, 158))))]
if oque in ('juntas', 'espiral', 'dedo', 'quem'):
    import pose
    AP = json.load(open(AQUI + '/ajustes.json'))['alvos_prova']; R, _ = pose.calcula(esq, {'carrega': AP['carrega']}); CP = {'carrega': (R['carrega'], AP['carrega']['corpo']), 'descanso': (esq['poses']['descanso'], esq['corpo_na_pose']['descanso'])}
    ab = dict(R['carrega']); ab['pinca_E_dedo'] = [22.]; ab['pinca_D_dedo'] = [22.]; CP['abre'] = (ab, AP['carrega']['corpo']); chao()

    def espiral(M, res):   # a camera do close da demo (bloco LUZ, cameras_demo.py, plano D1): 60 mm em sensor de 24,89 mm, a 38,5 cm
        m = (M['pinca_E_palma'] @ np.array([.0788, -.0049, -.0157, 1]))[:3]; n_ = M['pinca_E_palma'][:3, :3] @ np.array([1., -.016, -.015]); a = np.arctan2(n_[1], n_[0]); r_ = np.array([-np.sin(a), np.cos(a), 0]); al = m - r_ * .020 - np.array([0, 0, .013])
        camera_foto(al, np.degrees(a) + 90, 6, .385, 60, res); c.camera.data.sensor_width = 24.89
if oque == 'quem':   # de quem e o caco: atira um raio pelo pixel da folha e diz peca, lugar no escaneamento, lado da face e tamanho do pedaco
    for ps, n, az, el, pts in (('carrega', 'pinca_E_base', -25, 3, ((345, 350), (460, 305), (480, 303))), ('descanso', 'pata_E1_dactilo', 40, 5, ((173, 350), (200, 350))), ('carrega', 'pata_E2_mero', 60, -20, ((255, 250), (390, 285), (418, 235), (290, 215), (60, 335))), ('descanso', 'pata_E2_mero', 110, -25, ((238, 290), (420, 235), (473, 205), (318, 400), (185, 330))), ('descanso', 'pinca_E_base', 10, -15, ((587, 350), (527, 343))), ('carrega', 'pinca_E_palma', 35, -5, ((283, 133), (290, 185))), ('carrega', 'pinca_E_palma', 75, 5, ((408, 235), (400, 215))), ('carrega', 'pinca_D_palma', -35, -5, ((379, 125), (390, 120))), ('carrega', 'pinca_D_palma', -75, 5, ((400, 145), (415, 140)))):
        M = poe(CP[ps][0], pose.corpo(CP[ps][1])); chao(False); camera_foto((M[n] @ np.r_[np.array(pc[n]['pivo']), 1])[:3], az, el, .3, 200 if 'pinca' in n else 260, (960, 720)); tiro('%s %s %d' % (ps, n, az), (960, 720), [(x * 1.44, y * 1.44) for x, y in pts])
    espiral(poe(CP['carrega'][0], pose.corpo(CP['carrega'][1])), (1900, 1069)); tiro('espiral', (1900, 1069), ((1318, 190), (1312, 186), (1430, 670), (1420, 680), (1330, 238), (1512, 330)))
if oque == 'juntas':   # os mesmos closes em que a PELE achou defeito
    ims = []
    for ps, n, az, el in (('carrega', 'pinca_E_palma', 35, -5), ('carrega', 'pinca_E_palma', 75, 5), ('carrega', 'pinca_D_palma', -35, -5), ('carrega', 'pinca_D_palma', -75, 5), ('carrega', 'pinca_E_carpo', 60, 25), ('carrega', 'pinca_D_carpo', -60, 25), ('carrega', 'pinca_E_dedo', 5, 5), ('descanso', 'pinca_E_dedo', 30, 15), ('carrega', 'pata_E2_mero', 60, -20), ('descanso', 'pata_E2_mero', 110, -25), ('descanso', 'pinca_E_base', 10, -15), ('carrega', 'pinca_E_base', -25, 3), ('descanso', 'pata_E1_dactilo', 40, 5), ('descanso', 'pata_E2_carpo', 70, 10), ('descanso', 'pata_D3_carpo', -100, 10), ('descanso', 'corpo', 0, 55)):
        M = poe(CP[ps][0], pose.corpo(CP[ps][1])); chao(el > 0); p_ = np.array(pc[n]['pivo']) if n != 'corpo' else np.array([0, -.022, .012]); camera_foto((M[n] @ np.r_[p_, 1])[:3], az, el, .3, 200 if 'pinca' in n or n == 'corpo' else 260, (960, 720)); ims.append(escreve(Image.open(fotografa('x', 24)).convert('RGB'), '%s, %s, azimute %d sobe %d' % (n, ps, az, el)))
    folha(ims[:8], 3, 'juntas_pinca', 2000, 90); folha(ims[8:], 3, 'juntas_resto', 2000, 90)
if oque == 'espiral':
    ims = []
    for ps in ('carrega', 'abre'): espiral(poe(CP[ps][0], pose.corpo(CP[ps][1])), (1900, 1069)); ims.append(escreve(Image.open(fotografa('x', 48)).convert('RGB'), ps + ', camera do close da espiral'))
    for im, ps in zip(ims, ('carrega', 'abre')): folha([im], 1, 'espiral_' + ps, 1900, 91)
if oque == 'dedo':   # o dedo da pinca E abre e fecha em 12 quadros, na camera do close; conta quanto de pele aparece em cada quadro
    ims = []; M0 = poe(CP['carrega'][0], pose.corpo(CP['carrega'][1])); espiral(M0, (1280, 720)); cam = c.camera; g0 = CP['carrega'][0]['pinca_E_dedo'][0]; V0 = []; c.render.use_border = False
    for k in range(12):
        an = dict(CP['carrega'][0]); an['pinca_E_dedo'] = [g0 + (22 - g0) * (1 - np.cos(2 * np.pi * k / 12)) / 2]; poe(an, pose.corpo(CP['carrega'][1])); im = Image.open(fotografa('x', 20)).convert('RGB')
        for o in obj.values(): o.pass_index = 0
        V0.append(avesso('dedo quadro %d' % k)); im.save(SA + '/dedo_%02d.jpg' % k, quality=88); ims.append(escreve(im, 'quadro %d  %.0f graus' % (k + 1, an['pinca_E_dedo'][0])))
    folha(ims, 3, 'dedo', 2000, 90); print('DEDO avesso por quadro', V0)
if oque.startswith('planos'):   # planos=<mov.npz>@P4@15.4@17.5 escolhe movimento, plano e segundos; os planos P2 e P4 da LUZ, com o movimento do ANDAR, recortados em volta do bicho (chao cinza liso no P2; sem chao no P4, que tem cova)
    sys.path.append(os.environ['LUZ_PY']); import contas, cameras_a, mathutils, bpy_extras
    mv = oque.split('=')[1].split('@') if '=' in oque else None; d = dict(np.load(PH + '/' + (mv[0] if mv else 'cenaA.npz'), allow_pickle=False)); d['pecas'] = [str(x) for x in d['pecas']]; d['qps'] = float(d['qps']); corpo_ = contas.caminho(d); poe({}); ims = []
    for nome, a, b in cameras_a.PLANOS:
        if nome not in ((mv[1],) if mv else ('P2', 'P4')): continue
        for u in ([(float(x) - a) / (b - a) for x in mv[2:]] if mv else (.12, .5, .88)):
            t = a + (b - a) * u; W = d['mundo'][min(int(round(t * d['qps'])), len(d['mundo']) - 1)]; cs = cameras_a.camera(nome, t, corpo_); camera_foto((0, 0, 0), 0, 0, 1, cs['mm'], (1920, 1080)); cam = c.camera; cam.data.sensor_width = contas.SENSOR; p_, q_ = mathutils.Vector(cs['pos']), mathutils.Vector(cs['alvo']); cam.location = p_; cam.rotation_quaternion = (q_ - p_).to_track_quat('-Z', 'Y'); chao(nome == 'P2')
            for k_, n in enumerate(d['pecas']):
                if n in obj: obj[n].rotation_mode = 'QUATERNION'; M_ = mathutils.Matrix(W[k_].tolist()); obj[n].location = M_.translation; obj[n].rotation_quaternion = M_.to_quaternion()
            for n in obj:
                if n not in d['pecas']: bpy.context.view_layer.update(); obj[n].matrix_world = obj[pc[n]['pai'] if n in pc else n[6:]].matrix_world.copy() if n.startswith('dobra_') else obj[n].matrix_world; print('SEM MOVIMENTO', n) if u < .2 else None
            bpy.context.view_layer.update(); xy = np.array([(v.x * 1920, (1 - v.y) * 1080) for o in obj.values() for v in (bpy_extras.object_utils.world_to_camera_view(c, cam, o.matrix_world @ mathutils.Vector(k)) for k in o.bound_box)]); x0, y0 = np.maximum(xy.min(0) - 20, 0); x1, y1 = np.minimum(xy.max(0) + 20, (1920, 1080)); im = Image.open(fotografa('x', 40)).convert('RGB').crop((int(x0), int(y0), int(x1), int(y1))); im.save(SA + '/%s_%s.jpg' % (nome, ('%.2f' % t) if mv else '%02d' % int(u * 100)), quality=91); print('PLANO', nome, round(t, 2), im.size)
            for nz in filter(None, os.environ.get('ZOOM', '').split('_x_')):   # a mesma camera do filme, do mesmo lugar, com lente longa em cima de uma junta
                l_, q_ = cam.data.lens, cam.rotation_quaternion.copy(); cam.data.lens = l_ * 6; pv_ = obj[nz].matrix_world.translation; cam.rotation_quaternion = (pv_ - p_).to_track_quat('-Z', 'Y'); c.render.resolution_x, c.render.resolution_y = 1200, 800; Image.open(fotografa('z', 48)).convert('RGB').save(SA + '/zoom_%s_%.2f.jpg' % (nz, t), quality=90); print('AVESSO', nz, round(t, 2), avesso('%s %.2f' % (nz, t))); cam.data.lens = l_; cam.rotation_quaternion = q_; c.render.resolution_x, c.render.resolution_y = 1920, 1080
            pass
            for n in ('pinca_D_palma', 'pinca_E_palma', 'pinca_D_carpo', 'pinca_E_carpo', 'pinca_E_dedo', 'pinca_D_dedo'):   # angulo da junta neste instante
                i_, j_ = d['pecas'].index(n), d['pecas'].index(pc[n]['pai']); R_ = W[j_][:3, :3].T @ W[i_][:3, :3]; a_ = jt.uni(pc[n]['eixos'][0]); print('ANGULO', n, round(float(np.degrees(np.arctan2(np.array([R_[2, 1] - R_[1, 2], R_[0, 2] - R_[2, 0], R_[1, 0] - R_[0, 1]]) @ a_, np.trace(R_) - 1))), 1))
            os.environ.get('TIRO') and tiro('%s %.2f' % (nome, t), (1920, 1080), [(int(x0) + float(q.split('x')[0]), int(y0) + float(q.split('x')[1])) for q in os.environ['TIRO'].split('_')])
if oque == 'tocos':   # close nas patas de tras e na base das pincas, no descanso
    import pose
    M = poe(esq['poses']['descanso'], pose.corpo(esq['corpo_na_pose']['descanso'])); chao(); ims = []; onde = lambda n: (M[n] @ np.r_[pc[n]['pivo'], 1])[:3]
    for n, az, el in (('pata_E4_propodo', 140, 12), ('pata_D4_propodo', -140, 12), ('pata_E3_propodo', 120, 12), ('pata_D3_propodo', -120, 12), ('pinca_E_palma', 100, 12), ('pinca_D_palma', -100, 12), ('pinca_E_dedo', 30, 15), ('pinca_D_dedo', -30, 15), ('pinca_E_palma', 40, 25), ('pinca_D_palma', -40, 25), ('pinca_E_mero', 60, 35), ('pinca_D_mero', -60, 35)):
        camera_foto(onde(n), az, el, .3, 150, (800, 700)); ims.append(escreve(Image.open(fotografa('x', 24)).convert('RGB'), '%s  azimute %d' % (n, az)))
    folha(ims, 4, 'tocos', 2000, 90)
if oque == 'alcance':
    import pose
    M = pose.corpo(esq['corpo_na_pose']['descanso']); pes = json.load(open(AQUI + '/ajustes.json'))['alvos']['descanso']['patas']
    for q in krav.PATAS:
        t = pes[q[1]]; sg = 1. if q[0] == 'E' else -1.; r = []
        for x in (.045, .055, .06, .07, .08, .09, .1, .11, .12): r.append('%d:%.1f' % (x * 1000, pose.pata(esq, M, q, [sg * x, t[1], 0], t[2], n=8)[1]['erro_mm']))
        print('ALCANCE', q, 'lado_mm:erro_mm', ' '.join(r))
if oque == 'modulo':   # krav.py de ponta a ponta: angulos -> npz -> chaves -> foto borrada; tres pesos lado a lado; dois bichos na cena
    import pose, mathutils
    d = esq['poses']['descanso']; al = json.load(open(AQUI + '/ajustes.json'))['alvos']['descanso']; Q, C, t0 = [], [], time.time(); pior = 0; ult = {q: None for q in krav.PATAS}
    for f in range(24):
        M = pose.corpo(dict(al['corpo'], x=-.004 * f)); a = dict(d)
        for k, q in enumerate(krav.PATAS):
            sg = 1. if q[0] == 'E' else -1.; x = al['patas'][q[1]]; fase = (f / 12 + (k % 2) * .5) % 1; r, e = krav.ik_pata(esq, q, M, [sg * x[0] - .004 * f + .012 * np.cos(2 * np.pi * fase), x[1], max(0, .01 * np.sin(2 * np.pi * fase))], inicio=ult[q], em_pe=x[2]); ult[q] = r; a.update(r); pior = max(pior, e)
        Q.append(a); C.append(M)
    krav.grava_npz(PH + '/teste.npz', esq, Q, np.array(C)); print('MODULO ik s/pata', round((time.time() - t0) / 192, 4), 'pior erro mm', round(pior * 1000, 3)); qps, n = krav.anima(obj, PH + '/teste.npz'); z = np.load(PH + '/teste.npz'); pior = 0
    c.render.fps = 30
    for f in (1, 7, 20):
        c.frame_set(f)
        for o_i, nome in enumerate(z['pecas']):
            if str(nome) in obj: pior = max(pior, float(np.abs(np.array(obj[str(nome)].matrix_world) - z['mundo'][f - 1, o_i]).max()))
    print('MODULO pecas', len(z['pecas']), 'quadros', n, 'diferenca objeto x npz', pior); chao(); c.render.use_motion_blur = True; c.render.motion_blur_shutter = .5; c.frame_set(9); camera_foto((-.03, -.005, .022), -25, 9, .62, 85, (1000, 700)); ims = [escreve(Image.open(fotografa('x', 48)).convert('RGB'), 'andando, com borrao')]; c.render.use_motion_blur = False
    for o in obj.values(): o.animation_data_clear(); o.hide_render = True
    for p_ in ('perto', 'medio', 'multidao'):
        ob = krav.carrega(arq, p_); krav.posa(ob, krav.mundo(esq, d, pose.corpo(al['corpo'])), esq); tr = sum(len(o.data.polygons) for o in ob.values())
        for az in (-32, 150): camera_foto((0, -.005, .022), az, 12, .62, 85, (1000, 700)); ims.append(escreve(Image.open(fotografa('x', 32)).convert('RGB'), '%s, %d triangulos' % (p_, tr)))
        for o in ob.values(): o.hide_render = True
    folha(ims, 2, 'modulo', 2000, 88)
if oque == 'explode':
    import pose, colorsys
    M0 = np.eye(4); pcn = [n for n in pc if not n.startswith('dobra')]; W = {}
    for n in pcn:
        t = np.zeros(3); k = n
        while pc[k].get('pai'): v = np.array(pc[k]['pivo']) - np.array(pc[pc[k]['pai']]['pivo']); t += jt.uni(v) * (.016 if 'pata' in k or 'pinca' in k else .02); k = pc[k]['pai']
        W[n] = krav.leva(t=t)
    krav.posa(obj, {**W, **{'dobra_' + n: W[n] for n in pcn}}, esq); ims = []
    for cor in (0, 1):
        for i_, n in enumerate(pcn):
            for o in (obj.get(n), obj.get('dobra_' + n)):
                if o and cor:
                    m = material('e' + o.name, cor=(*colorsys.hsv_to_rgb(i_ * .618 % 1, .65, .8 if o.name == n else .25), 1)); o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), int))
        for o_, ci in (((0, 0, 1), (0, 1, 0)), ((0, 0, -1), (0, 1, 0)), ((0, -1, .3), (0, 0, 1))): camera_orto((0, .025, -.01), o_, ci, .33, (1000, 1000), 1.); ims.append(Image.open(fotografa('x', 20)).convert('RGB'))
    folha(ims, 3, 'explode', 2000, 88)
if oque == 'sol':   # luz rasante dando meia volta na carapaca: sombra que nao anda esta presa na foto
    import pose
    poe(esq['poses']['descanso'], pose.corpo(esq['corpo_na_pose']['descanso'])); chao(); ims = []; c.world.node_tree.nodes['Background'].inputs[1].default_value = .12; sol = bpy.data.objects['sol']; sol.data.energy = 4; sol.data.angle = .02
    for g in range(0, 181, 36): a = np.radians(g); sol.rotation_quaternion = mathutils_quat((-np.cos(a), -np.sin(a) * .9, -.45)); camera_foto((0, .0, .035), 0, 62, .5, 120, (900, 760)); ims.append(escreve(Image.open(fotografa('x', 32)).convert('RGB'), 'sol a %d graus' % g))
    folha(ims, 3, 'sol', 2000, 88)
diz('fim')
