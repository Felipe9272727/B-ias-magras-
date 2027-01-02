"""Quadros seguidos da areia reagindo, com ferramentas cinza no lugar do bicho.
Uso: filme.py -- caso=pisa|cobre lente=P4 de=12.5 ate=14.6 passo=1 parte=1/7 res=1280x720 amostras=24 reacao=t3a espera=1200
corpo=andar_xxx.npz põe o bicho de verdade, em cinza; pincas=0 tira as ferramentas
de e ate em segundos do relógio da cena; 30 quadros por segundo; `parte` divide os quadros entre máquinas"""
import bpy, json, math, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
import chao, palco, puxa
from nos import Nos, material, fecha, malha, objeto

QPS = 30
PATAS = [(lado, k) for lado in (1, -1) for k in range(4)]          # E1..E4, D1..D4
FICA = {0: (.056, -.032), 1: (.082, -.010), 2: (.086, .018), 3: (.064, .046)}      # onde a ponta fica, a partir do meio do corpo
FASE = {(1, 0): .0, (1, 1): .5, (1, 2): .25, (1, 3): .75, (-1, 0): .5, (-1, 1): .0, (-1, 2): .75, (-1, 3): .25}


def passeio(x0=.345, ate=chao.PARADA, passo=.042, ciclo=.46, chega=6.0, peso=170.):
    """caminhada de prova no ritmo medido nos vídeos reais (cada pata no chão 3/4 do tempo). Devolve contatos e a posição de cada ponta no tempo"""
    v = passo / ciclo; sai = chega - (x0 - ate[0]) / v; corpo = lambda t: x0 - v * np.clip(t - sai, 0, chega - sai); contatos, trilha = [], {}; sorte = np.random.default_rng(12)
    for lado, k in PATAS:
        dx, dy = FICA[k][0] * lado, FICA[k][1] + ate[1]; L = [(-9., corpo(0) + dx + sorte.normal(0, .003), dy + sorte.normal(0, .002))]; t = sai + ciclo * FASE[lado, k]
        while t < chega + ciclo * .3: toca = t + .25 * ciclo; meio = corpo(min(toca + .375 * ciclo, chega)); L.append((toca, meio + dx + sorte.normal(0, .0025), dy + sorte.normal(0, .002))); t += ciclo * (1 + sorte.normal(0, .04))
        lista = []
        for i, (toca, x, y) in enumerate(L): solta = L[i + 1][0] - .25 * ciclo if i + 1 < len(L) else 1e9; lista.append((toca, solta, x, y)); contatos.append((x, y, toca, solta, peso / 6, -1., 0.))
        trilha[lado, k] = lista
    return sorted(contatos, key=lambda c: c[2]), trilha


def ponta(lista, t):
    """onde a ponta está: firme no chão ou no arco do passo, com subida rápida e descida mansa"""
    for i, (toca, solta, x, y) in enumerate(lista):
        if t <= solta:
            if t >= toca: return np.array([x, y, float(chao.altura(x, y, 0.)) - chao.afunda(28)])
            a = lista[i - 1]; u = np.clip((t - a[1]) / (toca - a[1]), 0, 1); s = u * u * (3 - 2 * u); p, q = np.array(a[2:]), np.array([x, y]); c = p + (q - p) * s; z0, z1 = (float(chao.altura(*w, 0.)) - chao.afunda(28) for w in (p, q)); return np.array([*c, z0 + (z1 - z0) * s + .021 * math.sin(math.pi * u ** .8)])
    return None


def cinza():
    m, n = material('ferramenta'); fecha(n, n('ShaderNodeBsdfPrincipled', entra={'Base Color': (.18, .18, .18), 'Roughness': .55})); return m


def haste(nome, r0, r1, comp, mat):
    """tronco de cone com ponta redonda: origem na ponta, sobe em +Z"""
    a = np.linspace(0, 2 * np.pi, 24, endpoint=False); aneis = [(r0 * math.sin(f), r0 - r0 * math.cos(f)) for f in np.linspace(.15, math.pi / 2, 6)] + [(r0 + (r1 - r0) * u, r0 + (comp - r0) * u) for u in np.linspace(.1, 1, 6)]
    V = np.array([(r * math.cos(t), r * math.sin(t), z) for r, z in aneis for t in a]); i = np.arange(len(V)).reshape(len(aneis), 24); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4); return objeto(nome, malha(nome, V, F, [mat]))


def pinca(nome, mat):
    """a pinça fechada e deitada de lado, do tamanho que a simulação usa: X = dos dedos para a palma, Z = da beira de baixo para o alto, origem na beira"""
    n, m = 26, 28; s = np.linspace(-1, 1, n); a = 2 * np.pi * np.arange(m) / m; V = []
    for k in s:
        u = .5 * (k + 1); r = .0016 + .0040 * u ** .8; alto = .0070 + .0165 * np.sin(np.pi * np.clip(.16 + .62 * u, 0, 1)); fim = np.sqrt(np.clip(1 - np.clip((abs(k) - .86) / .14, 0, 1) ** 2, 0, 1)); y = r * np.cos(a) * fim; z = (.5 * alto + (.5 * alto) * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75 * (.35 + .65 * fim)); V.append(np.stack([np.full(m, k * 1.10), y, z], 1))
    V = np.concatenate(V); i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4); return objeto(nome, malha(nome, V, F, [mat]))


def poe_pinca(o, g, quadro):
    """a mesma posição das formas da simulação (puxa.pa)"""
    if g is None: M = Matrix.Translation((0, 0, -9.))
    else:
        l, sobe, _ = puxa.eixos(g); y = np.cross(sobe, l); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = l * puxa.MEIA[g['modo']], y, sobe, g['ponta']; M = Matrix(M.tolist())
    o.matrix_world = M; o.rotation_mode = 'QUATERNION'
    for c in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(c, frame=quadro)


def aponta(o, p, d, quadro):
    d = Vector(d).normalized(); o.matrix_world = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(); o.rotation_mode = 'QUATERNION'
    for c in ('location', 'rotation_quaternion'): o.keyframe_insert(c, frame=quadro)


def insumo(nome):
    """arquivo do release etapa1-insumos, baixado uma vez"""
    p = os.path.join(os.environ.get('PH', '/tmp'), nome)
    if not os.path.exists(p): subprocess.run(['gh', 'release', 'download', 'etapa1-insumos', '-p', nome, '-D', os.path.dirname(p)], check=True)
    return p


def bicho(npz, mat, quadros, so=''):
    """o corpo inteiro em cinza (peças do bloco CORPO), movido pelo arquivo do bloco ANDAR: `mundo` leva cada peça, contada a partir do pivô dela. `so` = começo dos nomes que entram"""
    Z, J = np.load(insumo('corpo_pecas_v1.npz'), allow_pickle=False), json.load(open(insumo('corpo_esqueleto_v9.json')))['pecas']; a = np.load(insumo(npz), allow_pickle=False); nomes = [str(n) for n in a['pecas']]; W, qps, t0 = a['mundo'], float(a['qps']), float(a['t0']) if 't0' in a else 0.; n_ = 0
    for peca in (str(n) for n in Z['nomes']):
        if peca not in nomes or not peca.startswith(so): continue
        o = objeto('bicho_' + peca, malha('bicho_' + peca, Z['V_' + peca].astype(float) - np.array(J[peca]['pivo']), Z['F_' + peca], [mat])); k = nomes.index(peca); o.rotation_mode = 'QUATERNION'; n_ += 1; antes = None
        for q in quadros:
            o.matrix_world = Matrix(W[int(np.clip(round((q / QPS - t0) * qps), 0, len(W) - 1)), k].astype(float).tolist())
            if antes is not None: o.rotation_quaternion.make_compatible(antes)
            antes = o.rotation_quaternion.copy()
            for c in ('location', 'rotation_quaternion'): o.keyframe_insert(c, frame=q)
        liso(o)
    print('BICHO', npz, n_, 'peças', flush=True)


def da_luz(commit):
    """as câmeras do bloco LUZ, do commit pedido: (cameras_a, cameras_demo)"""
    import importlib, urllib.request
    base = os.path.join(os.environ.get('PH', '/tmp'), 'luz_' + commit[:8])
    for a in ('luz/cameras_a.py', 'luz/cameras_demo.py', 'cena_a/tempo.json'):
        d = os.path.join(base, a); os.makedirs(os.path.dirname(d), exist_ok=True)
        if not os.path.exists(d): urllib.request.urlretrieve(f'https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/{commit}/video/etapa1/{a}', d)
    sys.path.insert(0, os.path.join(base, 'luz')); return importlib.import_module('cameras_a'), importlib.import_module('cameras_demo')


_centro = None


def segue(npz):
    """onde está o meio do casco, alisado: a câmera de P2 anda com ele"""
    global _centro; a = np.load(insumo(npz), allow_pickle=False); q, t0 = float(a['qps']), float(a['t0']) if 't0' in a else 0.; X = a['mundo'][:, [str(n) for n in a['pecas']].index('corpo'), :3, 3].astype(float); g = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); g /= g.sum()
    X = np.stack([np.convolve(np.pad(X[:, k], 12, 'edge'), g, 'valid') for k in range(3)], 1); _centro = lambda t: np.array([np.interp((t - t0) * q, np.arange(len(X)), X[:, k]) for k in range(3)])


def mira(o, L, nome, t):
    """põe a câmera da prova no lugar da câmera da LUZ na hora t (P3, P4 ou D2); devolve o acerto de exposição do plano"""
    m = L[1] if nome == 'D2' else L[0]; k = m.camera(nome, t, _centro); pos, d = Vector(k['pos']), (Vector(k['alvo']) - Vector(k['pos'])).normalized(); o.location = pos; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c = o.data; c.lens = k['mm']; c.dof.focus_distance = (Vector(k['foco']) - pos).dot(d); c.dof.aperture_fstop = k['abertura']; bpy.context.view_layer.update()
    e = m.TOM[nome]; return e(t) if callable(e) else e


def so_trouxa(cena, o):
    """prova da trouxa: tudo preto, só ela brilha. Cada ponto claro do quadro é trouxa à vista"""
    m, n = material('prova'); fecha(n, n('ShaderNodeEmission', entra={'Color': (1, 1, 1, 1), 'Strength': 1.}))
    for x in [o, *o.children_recursive]:
        if x.type == 'MESH': x.data.materials.clear(); x.data.materials.append(m)
    for l in [x for x in bpy.data.objects if x.type == 'LIGHT']: l.data.energy = 0
    for x in cena.world.node_tree.nodes:
        if x.type == 'BACKGROUND':
            for k in list(x.inputs['Strength'].links): cena.world.node_tree.links.remove(k)
            x.inputs['Strength'].default_value = 0
    c = cena.cycles; c.max_bounces = c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 0; c.use_denoising = False; cena.camera.data.dof.use_dof = False; cena.render.use_motion_blur = False; v = cena.view_settings; v.view_transform = 'Raw'; v.look = 'None'; v.exposure = 0


def marca_mexida(minimo=.008):
    """chamar antes de montar o chão: daqui em diante o atributo `umido` de cada grão vale 1 se ele anda neste instante (m/s), 0 se está parado"""
    import areia; velha = areia.planta
    def planta(nome, g, arvore): v = g.get('vel'); return velha(nome, dict(g, umido=np.zeros(len(g['pos']), np.float32) if v is None else (np.linalg.norm(v, axis=1) > minimo * areia.RASTRO).astype(np.float32)), arvore)
    areia.planta = planta


def tres_cores(cena, o):
    """máscara nos mesmos quadros do filme: vermelho = bicho, verde = grão em movimento, azul = trouxa à vista, preto = o resto"""
    so_trouxa(cena, o)
    for nome, cor in [('prova', (0, 0, 1, 1)), ('ferramenta', (1, 0, 0, 1))] + [(m.name, (0, 1, 0, 1)) for m in bpy.data.materials if m.name.startswith('grao_')]:
        m = bpy.data.materials.get(nome)
        if not m: continue
        m.node_tree.nodes.clear(); n = Nos(m.node_tree); e = n.no('ShaderNodeEmission', entra={'Color': cor, 'Strength': 1.})
        if nome.startswith('grao_'): n.liga(n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='umido'), e.inputs['Strength'])
        m.node_tree.links.new(e.outputs[0], n.no('ShaderNodeOutputMaterial').inputs['Surface'])


def liso(o):
    for c in o.animation_data.action.fcurves:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'


if __name__ == '__main__':
    A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]); caso, lente = A.get('caso', 'cobre'), A.get('lente', 'P4'); W, H = (int(v) for v in A.get('res', '1280x720').split('x'))
    de, ate = (int(round(float(A.get(k, v)) * QPS)) for k, v in (('de', 12.5), ('ate', 14.6))); todos = list(range(de, ate + 1, int(A.get('passo', 1)))); todos = [int(round(float(v) * QPS)) for v in A['tempos'].split(',')] if 'tempos' in A else todos; k, n = (int(v) for v in A.get('parte', '1/1').split('/')); quadros = todos[(k - 1) * len(todos) // n:k * len(todos) // n]; de, ate = quadros[0], quadros[-1]
    for c, v in (('reacao', 'CHAO_REACAO'), ('espera', 'CHAO_ESPERA'), ('molha', 'CHAO_MOLHA'), ('barro', 'CHAO_BARRO'), ('trouxa', 'CHAO_TROUXA')):
        if c in A: os.environ[v] = A[c]
    exec(A.get('troca', ''))          # as mesmas medidas trocadas no ensaio da areia (TROCA em buraco.py)
    bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; cena.render.fps = QPS; chao.usa('A'); palco.ajusta(cena, W, H, int(A.get('amostras', 24))); cena.render.use_motion_blur = True; cena.render.motion_blur_shutter = .5
    oc = palco.camera(cena, lente); L = da_luz(A['luz']) if 'luz' in A else None
    if L and 'corpo' in A: segue(A['corpo'])
    if L: A['expo'] = mira(oc, L, A['cam'], de / QPS); cz = oc.matrix_world.to_3x3() @ Vector((0, 0, 1)); A['lado'] = math.degrees(math.atan2(cz.y, cz.x)) - 225
    palco.luz(cena, float(A.get('lado', 70)), 2.4, compensa=float(A.get('expo', 0))); ev0 = cena.view_settings.exposure - float(A.get('expo', 0)); mat = cinza()
    if caso == 'pisa':
        os.environ['CHAO_SEM_REACAO'] = '1'; contatos, trilha = passeio(); chao.pisadas(contatos)
        for (lado, k), lista in trilha.items():
            o = haste(f'pata_{lado}_{k}', .0009, .0024, .030, mat)
            for q in range(de - 2, ate + 3): p = ponta(lista, q / QPS); aponta(o, p, (.25 * lado, .10 * (k - 1.5), 1), q)
            liso(o)
    elif 'corpo' in A: bicho(A['corpo'], mat, range(de - 2, ate + 3), A.get('so', ''))
    else:
        for quem in ('pinca_D', 'pinca_E') if A.get('pincas', '1') == '1' else ():
            o = pinca(quem, mat)
            for q in range(de - 2, ate + 3): poe_pinca(o, puxa.gesto(quem, q / QPS), q)
            liso(o)
        tab = {q: puxa.capsulas(q / QPS) for q in range(de - 2, ate + 3)}
        for k in range(2 * puxa.N_PA, puxa.N):
            r = next((K[k] for K in tab.values() if K[k, 6] > 0), None)
            if r is None: continue
            o = haste(f'pata_{k}', r[6], r[7], float(np.linalg.norm(r[3:6] - r[:3])) + r[6], mat)
            for q, K in tab.items(): c = K[k]; aponta(o, c[:3] if c[6] > 0 else (0, .1, .5), c[3:6] - c[:3] if c[6] > 0 else (0, 0, 1), q)
            liso(o)
    if A.get('mascara') == 'cores': marca_mexida()
    extra = {}
    if A.get('cam') == 'D2':          # a câmera viaja: sem o caminho inteiro o chão acha que ela está parada, não semeia o resto e não seca a areia
        for q in range(600, 892):
            mira(oc, L, 'D2', q / QPS)
            for d, k in ((oc, 'location'), (oc, 'rotation_euler'), (oc.data, 'lens'), (oc.data.dof, 'focus_distance'), (oc.data.dof, 'aperture_fstop')): (oc.data if d is oc.data.dof else d).keyframe_insert(('dof.' if d is oc.data.dof else '') + k, frame=q)
        extra = dict(quadros=[600] + list(range(684, 892, 12)))
    cena.frame_set(de); areia_ = chao.monta(cena, palco.DETALHE.get(lente, lente), de / QPS, coisas=A.get('coisas', '1') == '1', **extra)
    if 'mascara' in A: (tres_cores if A['mascara'] == 'cores' else so_trouxa)(cena, areia_.provisao)
    for q in quadros:
        if L:
            e = mira(oc, L, A['cam'], q / QPS)
            if 'mascara' not in A: cena.view_settings.exposure = ev0 + e
        t0 = time.time(); cena.frame_set(q); chao.atualiza(q / QPS); t1 = time.time(); cena.render.filepath = f"{os.environ['SAIDA']}/{A.get('nome', caso)}_{q:04d}.jpg"; bpy.ops.render.render(write_still=True); print('QUADRO', q, round(q / QPS, 2), 's, atualiza', round(t1 - t0, 1), 's, render', round(time.time() - t1, 1), 's', flush=True)
