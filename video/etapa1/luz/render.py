# render.py: o renderizador único da Etapa 1. O mesmo comando vale no GitHub (processador) e no Colab (placa).
#   blender -b --python-exit-code 7 -P video/etapa1/luz/render.py -- cena=luz/cena_prova.py mov=luz/boneco.py quadros=P3:30
# Tudo é chave=valor; o que ele não conhece segue para a cena (op). Caminho relativo conta a partir de video/etapa1/.
#   cena       .py com monta(cena, op) e, se quiser: atualiza(cena, t) antes de cada quadro; plano(cena, nome, quadros, percurso) quando a câmera troca
#              quadros = 17 quadros espalhados pelo plano INTEIRO, percurso = a câmera em cada um: sorteie os grãos por eles, nunca pelo quadro atual
#   mov        .npz do contrato (arquivo, nome do insumo no release ou .py com gera())
#   cameras    .py com LUZ, PLANOS e camera(nome, t, corpo)
#   quadros    319 | 1-600 | 1-600:10 | P3 | P3:15 | s2-4 (segundos) | misture com vírgula.   Contagem do contrato: quadro = 1 + tempo x qps
#   plano      força uma câmera (ex.: R) em todos os quadros
#   qps=30 res=1920x1080 amostras=64 desfoque=180 (graus do obturador; 0 desliga) gpu=auto|1|0 limpeza=auto|cpu persistente=1
#   janela=x0,y0,x1,y1   só este pedaço do quadro, em pontos do quadro inteiro contados do alto à esquerda (prova em movimento a 1:1 sem render inteiro)
#   passo=2/3        este processo faz um quadro em cada três, a partir do segundo (vários processos na mesma placa)
#   pedaco=3/10      esta máquina faz a 3ª de 10 partes   passes=profundidade,vetor   formato=png|jpg|exr   conferir=1 (ficha inteira por quadro, para comparar duas máquinas) | leve (só câmera e pontas das patas)   vista=1 (céu aberto? câmera tapada?)
#   variacoes=desfoque:0,parados:0    depois do pedido, refaz os 2 últimos quadros mudando uma coisa por vez (desfoque, persistente, amostras, limpeza, parados, vivos) e mede o tempo: diz o que pesa
#   folga=3   mede a distância do bicho às bordas no plano inteiro, a cada 3 quadros, e sai (obrigatório para toda câmera nova)
#   contas=1  mede quanto a pata firme desliza (mm e px)   so_contas=1  mede e sai sem renderizar
#   revela=.4,.8  salva também com a exposição mudada, sem renderizar de novo
#   azimute= pontos= compensa= rebate= hdri=    troca a luz da sequência (só para teste)
import hashlib, importlib.util, json, math, os, platform, resource, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import bpy
import numpy as np
from mathutils import Vector
import luz
from contas import caminho

PH, SAIDA = os.environ.get('PH', '.'), os.environ.get('SAIDA', '.')
op = dict(cena='luz/cena_prova.py', mov='luz/boneco.py', cameras='luz/cameras_a.py', quadros='319', plano='', qps='30', res='1920x1080', amostras='64', desfoque='180', gpu='auto', limpeza='auto', persistente='1',
          pedaco='1/1', passes='', formato='png', conferir='0', limiar='.01', saida=SAIDA, prefixo='q', refaz='0')
op.update(a.split('=', 1) for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if '=' in a)          # sem '=' é opção do próprio Cycles (--cycles-print-stats)
T0 = time.time()
def diz(*a): print('[%6.1f]' % (time.time() - T0), *a, flush=True)


def acha(nome):
    for p in (nome, f'{RAIZ}/{nome}', f'{PH}/{nome}'):
        if os.path.exists(p): return p
    p = f'{PH}/{nome}'; x = f'{p}.{os.getpid()}'; subprocess.run(['curl', '-fsSL', '--retry', '4', '-o', x, f'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/{nome}'], check=True); os.replace(x, p); return p


def modulo(nome):
    p = acha(nome); sys.path.insert(0, os.path.dirname(p)); e = importlib.util.spec_from_file_location(os.path.basename(p)[:-3], p); m = importlib.util.module_from_spec(e); sys.modules.setdefault(e.name, m); e.loader.exec_module(m); return m


def blocos():
    p = f'{AQUI}/blocos.txt'; return [l.strip() for l in open(p) if l.strip() and l[0] != '#'] if os.path.exists(p) else []


def insumos():
    """impressão digital de cada arquivo pesado que entrou na cena: se um bloco regravar um insumo com o mesmo nome, a conferência acusa"""
    return {n: hashlib.sha256(open(f'{PH}/{n}', 'rb').read()).hexdigest()[:12] for n in sorted(os.listdir(PH)) if n.endswith(('.npz', '.npy', '.blend', '.hdr', '.glb'))}


def marca(nome):
    return hashlib.sha256(open(acha(nome), 'rb').read()).hexdigest()[:12]


# ---------- movimento: as matrizes do arquivo viram chaves de animação de verdade (é isso que faz o desfoque existir) ----------
def quat(R):
    """matrizes de giro -> quaternions (w, x, y, z), com o sinal seguindo o quadro anterior"""
    m = R.astype(np.float64); d = np.stack([m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2], m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], m[:, 1, 1] - m[:, 0, 0] - m[:, 2, 2], m[:, 2, 2] - m[:, 0, 0] - m[:, 1, 1]], 1)
    k = d.argmax(1); s = 2 * np.sqrt(np.maximum(d[np.arange(len(m)), k] + 1, 1e-12)); a, b, c = m[:, 2, 1] - m[:, 1, 2], m[:, 0, 2] - m[:, 2, 0], m[:, 1, 0] - m[:, 0, 1]; e, f, g = m[:, 0, 1] + m[:, 1, 0], m[:, 0, 2] + m[:, 2, 0], m[:, 1, 2] + m[:, 2, 1]
    op4 = [np.stack(v, 1) for v in ((s * s / 4, a, b, c), (a, s * s / 4, e, f), (b, e, s * s / 4, g), (c, f, g, s * s / 4))]; q = np.choose(k[:, None], op4) / s[:, None]
    q /= np.linalg.norm(q, axis=1, keepdims=True); sinal = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)]); return q * sinal[:, None]


def chaves(dono, caminho, quando, dados):
    """grava chaves retas (lineares) de uma vez"""
    dono.animation_data_create(); ac = dono.animation_data.action or bpy.data.actions.new(dono.name); dono.animation_data.action = ac; dados = np.asarray(dados, float).reshape(len(quando), -1)
    for i in range(dados.shape[1]):
        c = ac.fcurves.new(caminho, index=i) if dados.shape[1] > 1 else ac.fcurves.new(caminho); k = c.keyframe_points; k.add(len(quando))
        k.foreach_set('co', np.stack([quando, dados[:, i]], 1).astype(np.float32).ravel()); k.foreach_set('interpolation', np.full(len(quando), 1, np.int32)); c.extrapolation = 'LINEAR'; c.update()


def le_movimento(nome):
    if not nome: return None
    if nome.endswith('.py'): d = modulo(nome).gera()
    else: d = np.load(acha(nome), allow_pickle=False)
    usa, sei = ('qps', 'pecas', 'mundo', 'ponta', 'apoio', 'recolhe', 'mira', 'rosto_eventos', 'rosto_semente', 'antena'), ('carga', 'peso', 'corpo', 'pisadas', 'serie_pinca', 'info', 'faixa', 'graus', 'convencao')      # as que o render usa, e as que ele conhece e não precisa
    novas = [k for k in d if k not in usa + sei]
    if novas: diz('AVISO série do movimento que o render NÃO conhece e vai ignorar:', novas)
    d = {k: d[k] for k in usa if k in d}; d['pecas'] = [str(p) for p in d['pecas']]; d['qps'] = float(d['qps']); R = d['mundo'][:, :, :3, :3].astype(np.float64)
    erro = np.abs(np.einsum('abji,abjk->abik', R, R) - np.eye(3)).max((0, 2, 3)); det = np.linalg.det(R).min(0)
    ruins = [p for p, e, x in zip(d['pecas'], erro, det) if e > 2e-3 or x < 0]
    if ruins: diz('AVISO peça com escala ou espelho (proibido no contrato):', ruins)
    return d


def aplica_movimento(d, qps):
    passo = qps / d['qps']; quando = np.arange(len(d['mundo'])) * passo; faltam = []
    for i, p in enumerate(d['pecas']):
        o = bpy.data.objects.get(p)
        if not o: faltam.append(p); continue
        o.parent = None; o.rotation_mode = 'QUATERNION'; o.scale = (1, 1, 1); M = d['mundo'][:, i]; chaves(o, 'location', quando, M[:, :3, 3]); chaves(o, 'rotation_quaternion', quando, quat(M[:, :3, :3]))
    if faltam: diz('AVISO peças do movimento que não existem na cena:', faltam)
    if passo > 1.001: diz('AVISO movimento gravado a %g e render a %g: os quadros do meio são linha reta entre poses' % (d['qps'], qps))


# ---------- câmeras ----------
def inteiro(mod, nome, L, qps):
    """primeiro e último quadro do plano inteiro, não só dos pedidos nesta máquina"""
    return next(((int(round(a * qps)), int(round(b * qps)) - 1) for n, a, b in mod.PLANOS if n == nome), (min(L), max(L)))


def cria_cameras(cena, mod, usados, qps, corpo):
    """uma câmera por plano, com chave em cada quadro e uma sobra de cada lado: o corte nunca borra um plano no outro"""
    cams = {}
    for nome, L in usados.items():
        o = bpy.data.objects.new('CAM_' + nome, bpy.data.cameras.new('CAM_' + nome)); cena.collection.objects.link(o); i, j = inteiro(mod, nome, L, qps); K = np.arange(min(i, min(L)) - 1, max(j, max(L)) + 2); loc, rot, mm, foc, ab = [], [], [], [], []
        for f in K:
            d = mod.camera(nome, f / qps, corpo); p, a = Vector(d['pos']), Vector(d['alvo']); q = (a - p).to_track_quat('-Z', 'Y')
            if rot and q.dot(rot[-1]) < 0: q.negate()
            o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.matrix_world = o.matrix_basis.copy(); foc.append(luz.lente(o, d['foco'], d['abertura'], d['mm'], d.get('sensor', luz.SENSOR))); loc.append(p); rot.append(q.copy()); mm.append(d['mm']); ab.append(d['abertura'])
        chaves(o, 'location', K, loc); chaves(o, 'rotation_quaternion', K, [list(q) for q in rot])
        for c, v in (('lens', mm), ('dof.focus_distance', foc), ('dof.aperture_fstop', ab)): chaves(o.data, c, K, v)
        s = float(np.mean(foc)); N = ab[0]; f0 = mm[0]; sen = o.data.sensor_width; px = cena.render.resolution_x
        diz('CAMERA %s: %g mm f/%g, foco a %.3f m, quadro de %.1f cm de largura no foco; borrão em px: 1 cm atrás %.1f, 3 cm atrás %.1f, 3 cm na frente %.1f, horizonte %.1f' % (nome, f0, N, s, 100 * s * sen / f0, *(luz.borrao(f0, N, s, s + x, px, sen) for x in (.01, .03, -.03, 1e4))))
        cams[nome] = o
    return cams


def confere_vista(cena, cams, usados, foco, sol):
    """a câmera está fora do chão? tem alguma coisa tapando o que ela deveria ver? o sol chega no ponto de foco?"""
    for nome, L in usados.items():
        for f in sorted({min(L), max(L)}):
            cena.frame_set(f); dep = bpy.context.evaluated_depsgraph_get(); M = cams[nome].matrix_world; p = M.translation.copy(); alvo = Vector(foco(nome, f)); d = alvo - p
            bate, onde, _, _, ob, _ = cena.ray_cast(dep, p, d.normalized(), distance=d.length * .93); baixo = cena.ray_cast(dep, p, Vector((0, 0, -1)), distance=5); luz_ok = cena.ray_cast(dep, alvo + Vector(sol) * .006 + Vector((0, 0, .003)), Vector(sol), distance=5e4)
            diz('VISTA %s quadro %d: %s; altura da câmera sobre o chão %s; sol no ponto de foco: %s' % (nome, f + 1, 'TAPADA por %s a %.0f%% do caminho' % (ob.name, 100 * (onde - p).length / d.length) if bate else 'livre', '%.1f cm' % (100 * (p.z - baixo[1].z)) if baixo[0] else 'CÂMERA DEBAIXO DO CHÃO', 'na sombra de ' + luz_ok[4].name if luz_ok[0] else 'chega'))


def confere_ceu(cena, sol):
    """a exposição supõe chão aberto: quanto do céu e do sol o chão do palco enxerga de verdade? (pega poço, parede e morro na frente do sol)"""
    dep = bpy.context.evaluated_depsgraph_get(); livre = tot = 0; ao_sol = []
    for x, y in ((-.25, .0), (.0, -.12), (.25, .0), (.12, .3), (-.1, .3)):
        b = cena.ray_cast(dep, Vector((x, y, 50)), Vector((0, 0, -1))); p = (b[1] if b[0] else Vector((x, y, 0))) + Vector((0, 0, .06)); ao_sol.append(not cena.ray_cast(dep, p, Vector(sol), distance=5e4)[0])
        for i in range(6):
            for j in range(12):                                          # raios com o peso da luz que bate no chão (seno da altura)
                r, a = math.sqrt((i + .5) / 6), 2 * math.pi * (j + .5 * (i % 2)) / 12; d = Vector((r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r))); tot += 1; livre += not cena.ray_cast(dep, p, d, distance=5e4)[0]
    diz('CEU ABERTO no palco: %.0f%% do céu, sol em %d de %d pontos%s' % (100 * livre / tot, sum(ao_sol), len(ao_sol), '' if livre > .85 * tot and sum(ao_sol) >= 3 else '   AVISO: o palco está no escuro, a exposição vai sair errada'))


# ---------- render ----------
def liga_placa(c):
    if op['gpu'] == '0': return ''
    pf = bpy.context.preferences.addons['cycles'].preferences
    for tipo in {'optix': ('OPTIX',), 'cuda': ('CUDA',)}.get(op['gpu'], ('OPTIX', 'CUDA')):
        try: pf.compute_device_type = tipo; pf.get_devices()
        except TypeError: continue
        if any(d.type == tipo for d in pf.devices):
            for d in pf.devices: d.use = d.type == tipo
            c.device = 'GPU'; return tipo + ' ' + ', '.join(d.name for d in pf.devices if d.use)
    if op['gpu'] not in ('auto', '0'): raise SystemExit('pediram placa e não achei nenhuma')
    return ''


def ajusta(cena):
    r, c = cena.render, cena.cycles; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = (int(v) for v in op['res'].split('x')); r.resolution_percentage = 100; r.fps = int(round(float(op['qps']))); J = [int(v) for v in op.get('janela', '').split(',') if v]
    if J: r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = J[0] / r.resolution_x, J[2] / r.resolution_x, 1 - J[3] / r.resolution_y, 1 - J[1] / r.resolution_y
    placa = liga_placa(c)
    c.samples = int(op['amostras']); c.use_adaptive_sampling = True; c.adaptive_threshold = float(op['limiar']); c.adaptive_min_samples = min(16, c.samples); c.seed = int(op.get('semente', 0)); c.use_animated_seed = True                       # ruído novo a cada quadro, igual em toda máquina
    c.use_denoising = op['limpeza'] != 'nao'; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.denoising_use_gpu = bool(placa) and op['limpeza'] != 'cpu'
    c.sample_clamp_indirect = 3; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.use_auto_tile = False
    g = float(op['desfoque']); r.use_motion_blur = g > 0; r.motion_blur_shutter = max(g, 1) / 360; r.motion_blur_position = 'CENTER'; r.use_persistent_data = op['persistente'] == '1'; r.use_compositing = r.use_sequencer = False; r.dither_intensity = 1; luz.tom(cena)
    i = r.image_settings; i.color_mode = 'RGB'
    if op['formato'] == 'jpg': i.file_format = 'JPEG'; i.quality = 93
    elif op['formato'] == 'exr': i.file_format = 'OPEN_EXR'; i.color_depth = '16'; i.exr_codec = 'DWAA'
    else: i.file_format = 'PNG'; i.color_depth = '8'; i.compression = int(op.get('aperta_png', 30))                     # aperta_png=0: os mesmos pontos, arquivo maior, gravação mais rápida
    return placa


def lista(pedido, planos, qps):
    L = []
    for p in pedido.split(','):
        p, _, salto = p.partition(':'); salto = int(salto or 1); nome = {n: (a, b) for n, a, b in planos}
        if p in nome: a, b = (round(v * qps) for v in nome[p]); b -= 1
        elif p[0] == 's': v = [float(x) for x in p[1:].split('-')]; a, b = round(v[0] * qps), round(v[-1] * qps) - (len(v) > 1)
        else: v = [int(x) - 1 for x in p.split('-')]; a, b = v[0], v[-1]                          # por dentro a conta começa em 0 (tempo = f / qps); para fora, em 1
        L += range(a, b + 1, salto)
    L = sorted(set(L)); i, n = (int(v) for v in op['pedaco'].split('/')); L = L[len(L) * (i - 1) // n:len(L) * i // n]; i, n = (int(v) for v in op.get('passo', '1/1').split('/')); return L[i - 1::n]


def ficha(cena, f, dados, arq, seg, mov=None, t=0):
    """tudo o que tem que ser igual em duas máquinas, mais os tons da imagem"""
    dep = bpy.context.evaluated_depsgraph_get(); arr = lambda M: [round(float(v), 7) for l in M for v in l]; d = dict(dados, quadro=f + 1, segundos=round(seg, 2)); cam = cena.camera.evaluated_get(dep)
    d['camera'] = dict(nome=cam.name, matriz=arr(cam.matrix_world), mm=round(cam.data.lens, 5), foco=round(cam.data.dof.focus_distance, 6), abertura=round(cam.data.dof.aperture_fstop, 4)); d['pecas'] = {p: arr(bpy.data.objects[p].evaluated_get(dep).matrix_world) for p in op['_pecas'] if p in bpy.data.objects}
    n, soma, am = 0, np.zeros(3), []; inteira = op['conferir'] == '1'
    for it in dep.object_instances if inteira else ():
        if it.is_instance:
            p = it.matrix_world.translation; soma += p; n += 1
            if n % 997 == 1 and len(am) < 400: am.append([round(v, 6) for v in p])
    d['pedras'] = dict(total=n, centro=[round(float(v), 6) for v in soma / max(n, 1)], amostra=am); ch = bpy.data.objects.get('chao') if inteira else None
    if ch: m = ch.evaluated_get(dep).data; k = max(1, len(m.vertices) // 300); d['chao'] = [[round(v, 6) for v in m.vertices[q].co] for q in range(0, len(m.vertices), k)]
    if mov and 'ponta' in mov: d['pontas_px'] = pontas_na_tela(cena, mov, t, dep)
    if op['formato'] != 'exr':
        im = bpy.data.images.load(arq); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[::-1, :, :3]; bpy.data.images.remove(im); b = a[:H // 18 * 18, :W // 32 * 32].reshape(18, H // 18, 32, W // 32, 3).mean((1, 3)); g = a @ luz.LUMA.astype(np.float32)
        d['tela'] = (b * 255).round(2).tolist(); d['tons'] = dict(preto=round(float(np.percentile(g, 1)) * 255), mediana=round(float(np.median(g)) * 255), branco=round(float(np.percentile(g, 99)) * 255), contraste=round(float(g.std()) * 255, 1))
    json.dump(d, open(f'{op["saida"]}/ficha_{f + 1:05d}.json', 'w')); return d.get('tons')


def revela(cena, arq):
    """revela=-1,-.5A : salva a mesma imagem também com a exposição mudada em tantos pontos; A no fim = curva de alto contraste, S = sem curva (não renderiza de novo)"""
    v = cena.view_settings; e = v.exposure; antes = v.view_transform, v.look
    for k in [x for x in op.get('revela', '').split(',') if x]:
        v.look = 'None'; v.view_transform = 'Standard' if k[-1] == 'S' else 'AgX'; v.look = {'A': 'AgX - High Contrast', 'S': 'None'}.get(k[-1], antes[1]); v.exposure = e + float(k.rstrip('AS')); raiz, ext = os.path.splitext(arq); bpy.data.images['Render Result'].save_render(f'{raiz}_e{k}{ext}', scene=cena)
    v.look = 'None'; v.view_transform = antes[0]; v.look = antes[1]; v.exposure = e


def pontas_na_tela(cena, mov, t, dep):
    """onde cada ponta de pata cai na tela (px) e se a câmera enxerga"""
    k = t * mov['qps']; i = min(int(k), len(mov['ponta']) - 1); j = min(i + 1, len(mov['ponta']) - 1); P = mov['ponta'][i] * (1 - (k - i)) + mov['ponta'][j] * (k - i); cam = cena.camera.evaluated_get(dep); M = cam.matrix_world; V = M.inverted(); W, H = cena.render.resolution_x, cena.render.resolution_y; F = W * cam.data.lens / cam.data.sensor_width; sai = []
    for p in P:
        p = Vector([float(v) for v in p]); q = V @ p; d = p - M.translation; bate = cena.ray_cast(dep, M.translation, d.normalized(), distance=d.length - .004)[0]; x, y = W / 2 + F * q.x / -q.z, H / 2 - F * q.y / -q.z; sai.append([round(x, 3), round(y, 3), int(not bate and q.z < 0 and 0 < x < W and 0 < y < H)])
    return sai


def conta_apoio(cena, mov, quadros, qps, cams, do_plano):
    """critério 4 da mesa: pata firme desliza no máximo 1 mm no chão e 2 px na tela, de um quadro para o outro e no apoio inteiro"""
    if 'apoio' not in mov: return
    pior = dict(mm=(0, ''), px=(0, ''), apoio=(0, '')); ini = {}
    for f in quadros:
        cena.camera = cams[do_plano(f)]; cena.frame_set(f); dep = bpy.context.evaluated_depsgraph_get(); tela = pontas_na_tela(cena, mov, f / qps, dep); k = min(int(round(f / qps * mov['qps'])), len(mov['ponta']) - 1); P, A = mov['ponta'][k], mov['apoio'][k]
        for n in range(8):
            if not A[n]: ini.pop(n, None); continue
            if n in ini and ini[n][3] == f - 1:
                p0, px0, pi, _ = ini[n]; mm = 1000 * float(np.linalg.norm(P[n] - p0)); px = math.dist(tela[n][:2], px0) if do_plano(f) != 'P2' else 0; ap = 1000 * float(np.linalg.norm(P[n] - pi)); nome = 'pata %s quadro %d' % (('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')[n], f + 1)
                for c, v in (('mm', mm), ('px', px), ('apoio', ap)): pior[c] = max(pior[c], (v, nome))
                ini[n] = (P[n], tela[n][:2], pi, f)
            else: ini[n] = (P[n], tela[n][:2], P[n], f)
    diz('APOIO pata firme: desliza no máximo %.3f mm por quadro (%s), %.3f mm no apoio inteiro (%s), %.2f px na tela com câmera parada (%s)' % (*pior['mm'], *pior['apoio'], *pior['px']))


def conta_folga(cena, cams_mod, qps, corpo, nomes, passo):
    """a menor distância do bicho a cada borda, no plano INTEIRO (em 1920x1080). Três fotos por plano não bastam: em P1 ele já saiu do quadro no meio sem ninguém ver"""
    from contas import Olho
    pecas = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(a.name in nomes for a in [o] + pais(o)): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); pecas.append((o, v[::max(1, len(v) // 400)]))
    for n, a, b in cams_mod.PLANOS:
        pior = {}
        for f in range(int(round(a * qps)), int(round(b * qps)), passo):
            cena.frame_set(f); olho = Olho(cams_mod.camera(n, f / qps, corpo))
            for o, v in pecas:
                M = np.array(o.matrix_world); x, y, _ = olho.tela(v @ M[:3, :3].T + M[:3, 3])
                for lado, d in (('esquerda', x.min()), ('direita', 1920 - x.max()), ('cima', y.min()), ('baixo', 1080 - y.max())): pior[lado] = min(pior.get(lado, (1e9,)), (float(d), o.name, f + 1))
        for lado, (d, o, q) in pior.items(): diz('FOLGA', n, lado, '%d px' % d, o, 'quadro', q, 'SAI DO QUADRO' if d < 0 else '')


def pais(o):
    L = []
    while o.parent: o = o.parent; L.append(o)
    return L


def tom_do_plano(cams_mod, n, t):
    """exposição do plano n no instante t, em pontos: um número por plano, ou uma função de t quando ela muda dentro do plano (a D2)"""
    v = getattr(cams_mod, 'TOM', {}).get(n, 0.); return v(t) if callable(v) else v


def principal():
    if op.get('pronto'): import pronto; P = modulo(op['cameras']).PLANOS; q = lista(op['quadros'], P, float(op['qps'])); op['pronto'] = pronto.acha(op, op['plano'] or next((n for n, a, b in P if q and a <= (q[0] + 1e-6) / float(op['qps']) < b), ''), q)
    if op.get('pronto'): bpy.ops.wm.read_factory_settings(use_empty=True); cena = pronto.abre(op['pronto']); placa = ajusta(cena); os.makedirs(op['saida'], exist_ok=True); diz('PLACA ' + placa if placa else 'processador'); pronto.desenha(cena, op, lista(op['quadros'], modulo(op['cameras']).PLANOS, float(op['qps'])), diz); return
    bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; qps = float(op['qps']); cams_mod = modulo(op['cameras']); placa = ajusta(cena); os.makedirs(op['saida'], exist_ok=True)
    if op.get('congela'): import pronto; op['_blocos'] = blocos(); regras_antes = pronto.regras(cena)
    if op.get('espia') == '1' and not op.get('pronto'): import pronto; pronto.Espia('RENDER')
    mov = le_movimento(op['mov']); op['_pecas'] = mov['pecas'] if mov else ['corpo']; op['_mov'] = acha(op['mov']) if op['mov'] else ''; mod = modulo(op['cena']); op['_planos'] = sorted({op['plano'] or next((n for n, a, b in cams_mod.PLANOS if a <= (f + 1e-6) / qps < b), '') for f in lista(op['quadros'], cams_mod.PLANOS, qps)}); op['_sem_costa'] = list(getattr(cams_mod, 'SEM_COSTA', ())); op['_graos'] = dict(getattr(cams_mod, 'GRAOS', {})); pedido = mod.monta(cena, op) or {}
    if mov and pedido.get('mexe'): mov = pedido['mexe'](mov); op['_pecas'] = mov['pecas']                     # a cena pode juntar peças ao movimento (o rosto, que anda preso ao corpo)
    pl = dict(getattr(cams_mod, 'LUZ', {})); pl.update({k: float(op[k]) for k in ('azimute', 'pontos', 'compensa', 'rebate') if op.get(k)}); pl.update({k: op[k] for k in ('hdri',) if op.get(k)}); pl.update(pedido.get('luz', {})); reb = pl.pop('rebate', 0); L = luz.ceu(cena, **pl); diz('LUZ', {k: v for k, v in L.items() if k != 'horizonte'})
    bicho = [o for o in bpy.data.objects if any(a.name in op['_pecas'] and a.name != 'provisao' for a in [o] + pais(o))]; L['rebate'] = luz.rebate(cena, L, bicho, reb); diz('REBATE só na casca:', L['rebate'])
    if pedido.get('nevoa'): diz('NEVOA', luz.nevoa([bpy.data.objects[n] for n in pedido['nevoa'] if n in bpy.data.objects], L, float(op.get('alcance', 120e3))))
    if mov: aplica_movimento(mov, qps)
    esq = f'{PH}/krav_esqueleto.json'; corpo = caminho(mov, esq if os.path.exists(esq) else None); quadros = lista(op['quadros'], cams_mod.PLANOS, qps); do_plano = lambda f: op['plano'] or next((n for n, a, b in cams_mod.PLANOS if a <= (f + 1e-6) / qps < b), cams_mod.PLANOS[-1][0]); usados = {}
    for f in quadros: usados.setdefault(do_plano(f), []).append(f)
    if op.get('folga') and mov: conta_folga(cena, cams_mod, qps, corpo, op['_pecas'], int(op['folga'])); return
    cams = cria_cameras(cena, cams_mod, usados, qps, corpo)

    def troca(f):
        """põe a câmera do quadro; quando o plano muda, a cena recebe os quadros e o percurso da câmera no plano INTEIRO (nunca só os deste pedaço)"""
        n = do_plano(f); cena.camera = cams[n]; cena.frame_set(f); cena.view_settings.exposure = L['exposicao'] + tom_do_plano(cams_mod, n, f / qps) * (op.get('tom', '1') == '1')      # a luz é uma só; o acerto fixo de cada plano é o do colorista
        if n != troca.antes and hasattr(mod, 'plano'):
            i, j = inteiro(cams_mod, n, usados[n], qps); Q = sorted({int(round(v)) for v in np.linspace(i, j, 17)}) if (i, j) != (min(usados[n]), min(usados[n])) else [i]; mod.plano(cena, n, Q, [dict(cams_mod.camera(n, q / qps, corpo), t=q / qps) for q in Q]); cena.frame_set(f)
        troca.antes = n
        if hasattr(mod, 'atualiza'): mod.atualiza(cena, f / qps)
    troca.antes = None; t1 = time.time()
    if op.get('perfil') in ('monta', 'tudo'): import cProfile, pstats; c = cProfile.Profile(); c.runcall(troca, quadros[0]); p = pstats.Stats(c); p.sort_stats('cumulative').print_stats(45); p.sort_stats('tottime').print_stats(25)
    else: troca(quadros[0])
    diz('CENA PRONTA: plano montado em %.1f s' % (time.time() - t1))
    if op.get('congela'): pronto.congela(cena, op, quadros, troca, do_plano(quadros[0]), regras_antes, qps, getattr(mod, 'TEM', {})); return
    if op['conferir'] == '1' or op.get('vista') == '1': confere_ceu(cena, L['direcao']); confere_vista(cena, cams, usados, lambda n, f: cams_mod.camera(n, f / qps, corpo)['foco'], L['direcao']); troca(quadros[0])
    if op.get('contas') == '1' and mov: conta_apoio(cena, mov, quadros, qps, cams, do_plano)
    if op.get('so_contas') == '1': return
    dados = dict(maquina=platform.processor() or platform.machine(), placa=placa, blender=bpy.app.version_string, luz=L, blocos=blocos(), insumos=insumos(), marcas={k: marca(op[k]) for k in ('cena', 'cameras', 'mov') if op[k]} | {'luz.py': marca('luz/luz.py'), 'render.py': marca('luz/render.py')}, res=op['res'], amostras=op['amostras'], qps=qps)
    json.dump(dict(dados, pedido={k: v for k, v in op.items()}), open(f'{op["saida"]}/pedido.json', 'w'), indent=1); diz('PRONTO para', len(quadros), 'quadros;', 'PLACA ' + placa if placa else 'processador', '; limpeza na placa:', cena.cycles.denoising_use_gpu, '; persistente:', cena.render.use_persistent_data); tempos = []; ext = {'jpg': 'jpg', 'exr': 'exr'}.get(op['formato'], 'png')
    S = op.get('sinal', ''); avisa = lambda x: S and open(f'{S}_{x}', 'w').close(); avisa('pronto')       # medida com vários processos: avisa que está montado e só faz o quadro k quando o placa.py cria <sinal>_vai<k>
    for k, f in enumerate(quadros):
        while S and not os.path.exists(f'{S}_vai{k}'): time.sleep(.05)
        arq = f'{op["saida"]}/{op["prefixo"]}{f + 1:05d}.{ext}'
        if os.path.exists(arq) and op['refaz'] != '1': continue
        t0 = time.time()                                                                                 # o tempo do quadro conta também a areia andando no processador
        if op.get('perfil') in ('1', 'tudo') and tempos: import cProfile, pstats; c = cProfile.Profile(); c.runcall(troca, f); pstats.Stats(c).sort_stats('cumulative').print_stats(28)
        else: troca(f)
        t1 = time.time(); cena.render.filepath = arq
        try: bpy.ops.render.render(write_still=True)
        except RuntimeError: os.path.exists(arq) and os.remove(arq); raise                               # placa sem memória: o quadro estragado não fica no disco, e quem chamou refaz com menos processos
        s = time.time() - t0; tempos.append(s); avisa(f'fim{k}')
        revela(cena, arq); tons = ficha(cena, f, dados, arq, s, mov, f / qps) if op['conferir'] != '0' else ''; diz('QUADRO', f + 1, do_plano(f), '%.2f s' % s, '(areia %.1f)' % (t1 - t0), 'memória no pico %.1f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20), tons or '')
    if len(tempos) > 1: diz('MEDIDA %s %s amostras %s: %.2f s por quadro (sem contar o primeiro, que levou %.1f); pior %.2f' % (op.get('nome', ''), op['res'], op['amostras'], np.mean(tempos[1:]), tempos[0], max(tempos[1:])))
    for v in [x for x in op.get('variacoes', '').split(',') if x]:
        nome, _, val = v.partition(':'); r, c = cena.render, cena.cycles; antes = (r.use_motion_blur, r.use_persistent_data, c.samples, c.use_denoising); some = [o for o in bpy.data.objects if {'parados': o.name in ('graos_parados', 'graos_juntos', 'graos_em_cima'), 'vivos': o.name == 'graos_vivos', 'graos': o.name.startswith('graos_')}.get(nome, False)]
        if nome == 'desfoque': r.use_motion_blur = val != '0'
        if nome == 'persistente': r.use_persistent_data = val != '0'
        if nome == 'amostras': c.samples = int(val)
        if nome == 'limpeza': c.use_denoising = val != '0'
        for o in some: o.hide_render = True
        tt = []
        for f in quadros[-3:]: troca(f); r.filepath = f'{op["saida"]}/_variacao'; t1 = time.time(); bpy.ops.render.render(write_still=False); tt.append(time.time() - t1)
        for o in some: o.hide_render = False
        r.use_motion_blur, r.use_persistent_data, c.samples, c.use_denoising = antes; diz('VARIACAO %s %s: %.2f s por quadro (primeiro %.2f)' % (op.get('nome', ''), v, np.mean(tt[1:] or tt), tt[0]))
    if op['passes']:                                                                                     # em separado: com desfoque ligado o Cycles joga fora o passe de vetor
        r, c, v = cena.render, cena.cycles, cena.view_layers[0]; v.use_pass_z = 'profundidade' in op['passes']; v.use_pass_vector = 'vetor' in op['passes']; r.use_motion_blur = False; c.use_denoising = False; c.samples = 8; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; r.image_settings.exr_codec = 'ZIP'
        for o in cams.values(): o.data.dof.use_dof = False
        for f in quadros:
            troca(f); r.filepath = f'{op["saida"]}/passes_{f + 1:05d}.exr'; bpy.ops.render.render(write_still=True)
        diz('PASSES gravados')


principal()
