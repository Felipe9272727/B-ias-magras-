# luz.py: céu, sol, lente, ar e tom de uma sequência. 1 unidade do Blender = 1 metro de verdade. Blender 4.2.3.
# Regra da casa: tudo aqui sai da foto do céu e dos números pedidos. Nada olha o quadro, a câmera, o pedaço nem a máquina;
# por isso a luz é a mesma na sequência inteira, não importa quem renderizou qual parte.
import math, os, urllib.request
import bpy
import numpy as np
from mathutils import Vector

PH = os.environ.get('PH', '.')
LUMA = np.array([.2126, .7152, .0722])
SENSOR = 24.89          # mm: largura do Super 35, o sensor das câmeras de documentário
CORTE = 6.0             # brilho máximo que sobra na foto do céu: tira o disco do sol (quem faz o sol é a lâmpada)


def baixa_ceu(nome, tam='4k', pasta=PH):
    """foto do céu do Poly Haven (CC0); só baixa se ainda não está na pasta"""
    p = f'{pasta}/{nome}_{tam}.hdr'
    if not os.path.exists(p):
        u = f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{tam}/{nome}_{tam}.hdr'
        for tenta in range(4):
            try:
                d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'render/1.0'}), timeout=120).read(); break
            except Exception as e:
                print('ceu: tentativa', tenta, e, flush=True); d = None
        x = f'{p}.{os.getpid()}'; open(x, 'wb').write(d); os.replace(x, p)                          # dois processos na mesma máquina: cada um no seu rascunho
    return p


def mede_ceu(img, corte=CORTE):
    """acha o sol na própria foto e soma a luz que chega num chão plano: a do céu (sem o sol) e a do sol"""
    W, H = img.size
    a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(H, W, 4)[..., :3]
    alt = (np.arange(H) + .5) / H * math.pi - math.pi / 2            # a linha 0 da imagem é a de baixo
    az = math.pi - (np.arange(W) + .5) / W * 2 * math.pi
    area = np.cos(alt) * (math.pi / H) * (2 * math.pi / W)           # ângulo sólido de um ponto de cada linha
    no_chao = area * np.sin(alt).clip(0)
    resto = np.minimum(a, corte)
    ceu = np.einsum('ijk,i->k', resto.astype(np.float64), no_chao)
    sol = np.einsum('ijk,i->k', (a - resto).astype(np.float64), no_chao)
    lu = a @ LUMA.astype(np.float32); j, i = np.unravel_index(int(lu.argmax()), lu.shape)
    dire = lambda jj, ii: np.stack([np.cos(alt[jj]) * np.cos(az[ii]), np.cos(alt[jj]) * np.sin(az[ii]), np.sin(alt[jj])], -1)
    topo = dire(j, i); faixa = slice(max(0, j - H // 60), j + H // 60 + 1)          # centro do clarão: média das direções muito claras
    jj, ii = np.nonzero(lu[faixa] > .3 * lu[j, i]); jj += faixa.start; d = dire(jj, ii); ok = d @ topo > math.cos(math.radians(3))
    s = (d[ok] * (lu[jj, ii][ok] * area[jj[ok]])[:, None]).sum(0); s /= np.linalg.norm(s)
    # cor do horizonte (1 a 4 graus) em 36 fatias: é a cor do ar que tinge o que está longe
    lin = (alt > math.radians(1)) & (alt < math.radians(4)); f = resto[lin].mean(0)
    hor = [f[(np.degrees(az) % 360 // 10).astype(int) == k].mean(0).tolist() for k in range(36)]
    return dict(azimute=math.atan2(s[1], s[0]), altura=math.asin(s[2]), ceu=ceu, sol=sol, horizonte=hor)


def ceu(cena, hdri='autumn_field_puresky', azimute=205.0, pontos=2.5, compensa=0.0, tam='4k', corte=CORTE):
    """Monta o céu e UM sol, e acerta a exposição.
    azimute: de onde vem o sol, em graus no plano do chão (0 = +X, 90 = +Y, 180 = -X, 270 = lado da câmera).
    pontos: quantos pontos a sombra do sol no chão fica abaixo do chão ao sol (2 a 3 = dia limpo).
    Exposição: o que um fotômetro no chão mandaria; um cartão cinza de 18% ao sol sai com 18% de brilho.
    Devolve um dicionário com tudo o que foi decidido (é o que a conferência compara entre máquinas)."""
    img = bpy.data.images.load(baixa_ceu(hdri, tam), check_existing=True)
    m = mede_ceu(img, corte); az = math.radians(azimute); alt = m['altura']
    w = bpy.data.worlds.get('CEU') or bpy.data.worlds.new('CEU'); cena.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    co, mp, tx = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexEnvironment')
    mi, bg, sai = n.new('ShaderNodeMixRGB'), n.new('ShaderNodeBackground'), n.new('ShaderNodeOutputWorld')
    giro = m['azimute'] - az; mp.inputs['Rotation'].default_value[2] = giro; tx.image = img
    mi.blend_type = 'DARKEN'; mi.inputs[0].default_value = 1; mi.inputs[2].default_value = (corte, corte, corte, 1)
    for a, b in ((co.outputs['Generated'], mp.inputs[0]), (mp.outputs[0], tx.inputs[0]), (tx.outputs[0], mi.inputs[1]), (mi.outputs[0], bg.inputs[0]), (bg.outputs[0], sai.inputs[0])): l.new(a, b)
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)      # um sol só
    cor = m['sol'] / m['sol'].max(); luz_ceu = float(m['ceu'] @ LUMA)
    forca = (2 ** pontos - 1) * luz_ceu / (math.sin(alt) * float(cor @ LUMA))
    L = bpy.data.lights.new('SOL', 'SUN'); L.energy = forca; L.color = cor; L.angle = math.radians(.53); s = bpy.data.objects.new('SOL', L); cena.collection.objects.link(s)
    d = Vector((math.cos(az) * math.cos(alt), math.sin(az) * math.cos(alt), math.sin(alt)))
    s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = d.to_track_quat('Z', 'Y')
    cena.view_settings.exposure = math.log2(math.pi / (luz_ceu * 2 ** pontos)) + compensa
    hor = np.array(m['horizonte']); hor = [hor[int(((k * 10 + 5) + math.degrees(giro)) % 360 // 10)].round(4).tolist() for k in range(36)]
    return dict(hdri=hdri, azimute=round(azimute % 360, 4), altura=round(math.degrees(alt), 4), pontos=pontos, pontos_da_foto=round(math.log2(1 + float(m['sol'] @ LUMA) / luz_ceu), 3),
                forca=round(forca, 5), cor=[round(float(v), 4) for v in cor], luz_do_ceu=round(luz_ceu, 5), exposicao=round(cena.view_settings.exposure, 5),
                direcao=[round(v, 6) for v in d], horizonte=hor)


def rebate(cena, L, objetos, pontos=.7, areia=(.92, 1., 1.08)):
    """Preenchimento só na casca: levanta o lado escuro do bicho em uns `pontos`, sem clarear a sombra dele no chão. Duas luzes muito largas e sem brilho,
    ligadas apenas aos `objetos`: a areia ao sol devolvendo luz por baixo (60%) e o céu do lado oposto ao sol (40%). Como o rebatedor de um fotógrafo.
    Não fazem sombra que se veja: só o próprio bicho tapa a luz. Saem da mesma foto do céu, então são iguais em qualquer máquina."""
    for o in [o for o in bpy.data.objects if o.name.startswith('REBATE')]: bpy.data.objects.remove(o)
    objetos = [o for o in objetos if o.type in ('MESH', 'CURVES', 'CURVE', 'POINTCLOUD')]
    if not objetos or pontos <= 0: return {}
    c = bpy.data.collections.get('BICHO_LUZ') or bpy.data.collections.new('BICHO_LUZ'); [c.objects.unlink(o) for o in list(c.objects)]; [c.objects.link(o) for o in objetos if o.name not in c.objects]
    chao = L['luz_do_ceu'] * 2 ** L['pontos']; escuro = .5 * L['luz_do_ceu'] + .06 * chao; soma = (2 ** pontos - 1) * escuro                # luz que o lado escuro já recebe: meio céu e a areia escura
    s = Vector(L['direcao']); lado = Vector((-s.x, -s.y, 0)).normalized(); cs = np.array(L['cor']); ca = np.array(areia); hor = np.array(L['horizonte']).mean(0); hor = hor / hor.max()
    for nome, parte, d, ang, cor in (('REBATE_CHAO', .6, (Vector((0, 0, -1)) + lado * .35).normalized(), 150, (cs * .8 + .2) / ca), ('REBATE_CEU', .4, (lado + Vector((0, 0, .9))).normalized(), 110, hor)):
        cor = cor / cor.max(); l = bpy.data.lights.new(nome, 'SUN'); l.energy = soma * parte / float(cor @ LUMA); l.color = cor; l.angle = math.radians(ang); o = bpy.data.objects.new(nome, l); cena.collection.objects.link(o)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.visible_glossy = False; o.light_linking.receiver_collection = c; o.light_linking.blocker_collection = c
    return dict(pontos=pontos, soma=round(soma, 4), pecas=len(objetos))


def tom(cena, visual='AgX - High Contrast'):
    """curva de filme: preto de verdade, branco que não estoura"""
    v = cena.view_settings; cena.display_settings.display_device = 'sRGB'; v.view_transform = 'AgX'; v.look = visual; v.gamma = 1


def lente(cam, foco, abertura_real, mm=None, sensor=SENSOR):
    """foco: distância em metros, ponto (x, y, z) ou objeto. abertura_real: o número f gravado na lente, sem fator nenhum.
    Devolve a distância de foco (medida no eixo da lente, como o Blender mede)."""
    d = cam.data; d.type = 'PERSP'; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = sensor; d.clip_start, d.clip_end = .004, 1e5
    if mm: d.lens = mm
    if not isinstance(foco, (int, float)):
        p = foco.matrix_world.translation if hasattr(foco, 'matrix_world') else Vector(foco); M = cam.matrix_world; foco = (p - M.translation).dot(-M.col[2].to_3d().normalized())
    q = d.dof; q.use_dof = True; q.focus_object = None; q.focus_distance = foco; q.aperture_fstop = abertura_real; q.aperture_blades = 7; q.aperture_rotation = .3; q.aperture_ratio = 1
    return foco


def borrao(mm, abertura, foco, distancia, largura_px=1920, sensor=SENSOR):
    """tamanho em pixels do borrão de um ponto que está a `distancia` metros, com o foco em `foco` metros"""
    return (mm / abertura) * abs(distancia - foco) / distancia * (mm / 1000 / foco) / sensor * largura_px


def nevoa(objetos, luz, alcance=120e3):
    """ar entre a câmera e o que está longe (mar, pedras, vulcão): mistura a cor do horizonte da própria foto conforme a distância.
    alcance: distância, em metros, em que o contraste cai a 2% (praia com ar limpo: 60 a 150 km). Não mexe no céu nem no que está perto."""
    g = 3.912 / alcance; ar = .0116e-3                                                            # por metro; ar = parte azulada do ar limpo no verde
    k = [max(g - ar, 0) * f + ar * r for f, r in ((.95, .66), (1, 1), (1.09, 1.96))]              # vermelho, verde, azul
    feitos = set()
    for o in objetos:
        for s in o.material_slots:
            m = s.material
            if not m or m.name in feitos or not m.use_nodes: continue
            feitos.add(m.name); n, l = m.node_tree.nodes, m.node_tree.links
            sai = next(x for x in n if x.type == 'OUTPUT_MATERIAL' and x.is_active_output); velho = sai.inputs['Surface'].links[0].from_socket
            m.cycles.emission_sampling = 'NONE'; cd = n.new('ShaderNodeCameraData'); canais = []
            b = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8); az = math.degrees(math.atan2(b.y, b.x)) % 360
            cor = luz['horizonte'][int(az // 10) % 36]                                            # cor do horizonte na direção do objeto
            for ki, c in zip(k, cor):                                                             # quanto do ar entra em cada cor
                e = n.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = -ki; l.new(cd.outputs['View Distance'], e.inputs[0])
                x = n.new('ShaderNodeMath'); x.operation = 'EXPONENT'; l.new(e.outputs[0], x.inputs[0])
                u = n.new('ShaderNodeMath'); u.operation = 'SUBTRACT'; u.inputs[0].default_value = 1; l.new(x.outputs[0], u.inputs[1])
                v = n.new('ShaderNodeMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = c; l.new(u.outputs[0], v.inputs[0]); canais.append((u, v))
            jn = n.new('ShaderNodeCombineColor')
            for i, (u, v) in enumerate(canais): l.new(v.outputs[0], jn.inputs[i])
            preto = n.new('ShaderNodeEmission'); preto.inputs['Strength'].default_value = 0
            mx = n.new('ShaderNodeMixShader'); l.new(canais[1][0].outputs[0], mx.inputs[0]); l.new(velho, mx.inputs[1]); l.new(preto.outputs[0], mx.inputs[2])
            em = n.new('ShaderNodeEmission'); l.new(jn.outputs[0], em.inputs[0]); so = n.new('ShaderNodeAddShader'); l.new(mx.outputs[0], so.inputs[0]); l.new(em.outputs[0], so.inputs[1])
            l.new(so.outputs[0], sai.inputs['Surface'])
    return sorted(feitos)
