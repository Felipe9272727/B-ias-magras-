"""Cenário 3D do "Quem é o Humano?": estúdio escuro com uma MESA REDONDA para 10 jogadores.

Saídas (GLB, lidos pelo three.js no Remotion):
  video/remotion/public/humano/3d/sala.glb    estúdio + mesa + 10 cadeiras + placas J1..J10 (objetos 'placa_N')
  video/remotion/public/humano/3d/boneco.glb  um jogador anônimo (manequim de capuz) em peças com pivô:
      boneco (raiz, no assento) > tronco > cabeca (pivô no pescoço) > visor (emissivo, recebe a cor no three.js)
                                 > braco_L / braco_R (pivô no ombro)
Coordenadas Blender: Z para cima, mesa no centro (0, 0). Lugar N (1..10) no ângulo 90° - (N-1)*36°, raio 2.55 m,
de frente para o centro.
Uso: blender -b -P humano/blender/mesa.py [-- --previa]   (a prévia renderiza previa.png com Eevee)
"""
import bpy, math, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, '..', '..', 'video', 'remotion', 'public', 'humano', '3d'))
os.makedirs(SAIDA, exist_ok=True)
N_LUG = 10
R_LUG = 2.55
R_MESA = 1.75
H_MESA = 0.78


def lin(c):
    return tuple(x ** 2.2 for x in c)


def mat(nome, cor, rough=0.55, emit=0.0, metal=0.0):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(cor), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(cor), 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


def ativo():
    return bpy.context.active_object


def acabar(o, m, nome, liso=True, grupo=None):
    o.name = nome
    if o.type == 'MESH':
        o.data.materials.clear(); o.data.materials.append(m)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        if liso:
            bpy.ops.object.shade_smooth()
        else:
            bpy.ops.object.shade_flat()
    if grupo is not None:
        grupo.append(o)
    return o


def bevel(o, w, seg=4):
    md = o.modifiers.new('b', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'


def cil(nome, loc, r, h, m, grupo, v=64, bev=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = ativo()
    if bev:
        bevel(o, bev)
    return acabar(o, m, nome, grupo=grupo)


def caixa(nome, loc, tam, m, grupo, bev=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = ativo(); o.scale = [t / 2 for t in tam]
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        bevel(o, min(bev, min(tam) / 2.05))
    return acabar(o, m, nome, grupo=grupo)


def esfera(nome, loc, r, m, grupo, esc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = ativo(); o.scale = esc
    bpy.ops.object.transform_apply(scale=True)
    return acabar(o, m, nome, grupo=grupo)


def limpar():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    for col in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
        for x in list(col):
            col.remove(x)


def exportar(objs, arq):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive:
            c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(SAIDA, arq), export_format='GLB', use_selection=True,
                              export_apply=True, export_lights=False, export_cameras=False)
    print('[mesa] exportado', arq)


def pai(c, p):
    bpy.context.view_layer.update()
    c.parent = p
    c.matrix_parent_inverse = p.matrix_world.inverted()
    return c


def ang_lugar(n):
    return math.radians(90 - (n - 1) * 360 / N_LUG)


# =================================================================== SALA
limpar()
S = []
M = {
    'piso': mat('piso', (0.06, 0.07, 0.10), rough=0.35),
    'palco': mat('palco', (0.10, 0.11, 0.16), rough=0.3, metal=0.3),
    'aro': mat('aro_neon', (0.20, 0.85, 1.0), emit=6.0),
    'aro_r': mat('aro_neon_roxo', (0.62, 0.30, 1.0), emit=5.0),
    'mesa': mat('mesa_tampo', (0.05, 0.05, 0.07), rough=0.18, metal=0.2),
    'mesa_pe': mat('mesa_pe', (0.12, 0.12, 0.15), rough=0.4, metal=0.6),
    'feltro': mat('mesa_feltro', (0.08, 0.16, 0.22), rough=0.8),
    'cadeira': mat('cadeira', (0.14, 0.14, 0.18), rough=0.5),
    'estofado': mat('estofado', (0.30, 0.06, 0.08), rough=0.85),
    'parede': mat('parede', (0.035, 0.04, 0.06), rough=0.9),
    'faixa': mat('faixa_luz', (0.20, 0.85, 1.0), emit=2.5),
    'placa': mat('placa', (0.04, 0.05, 0.07), rough=0.3),
    'placa_txt': mat('placa_txt', (1.0, 0.85, 0.35), emit=4.0),
    'holo': mat('holo_base', (0.20, 0.85, 1.0), emit=3.0),
    'lustre': mat('lustre', (0.9, 0.9, 1.0), emit=8.0),
}

# piso e palco circular com aro de neon
cil('piso', (0, 0, -0.01), 14, 0.02, M['piso'], S, v=96)
cil('palco', (0, 0, 0.06), 4.2, 0.12, M['palco'], S, v=128, bev=0.03)
bpy.ops.mesh.primitive_torus_add(major_radius=4.2, minor_radius=0.025, location=(0, 0, 0.125), major_segments=160)
acabar(ativo(), M['aro'], 'aro_palco', grupo=S)
bpy.ops.mesh.primitive_torus_add(major_radius=3.3, minor_radius=0.012, location=(0, 0, 0.125), major_segments=160)
acabar(ativo(), M['aro_r'], 'aro_palco2', grupo=S)

# mesa: tampo escuro brilhante, feltro no meio, aro de neon na borda, pé central, base holográfica
cil('mesa_tampo', (0, 0, H_MESA), R_MESA, 0.07, M['mesa'], S, v=128, bev=0.025)
cil('mesa_feltro', (0, 0, H_MESA + 0.036), R_MESA - 0.32, 0.004, M['feltro'], S, v=128)
bpy.ops.mesh.primitive_torus_add(major_radius=R_MESA, minor_radius=0.018, location=(0, 0, H_MESA), major_segments=160)
acabar(ativo(), M['aro'], 'mesa_aro', grupo=S)
cil('mesa_pe', (0, 0, (H_MESA) / 2 + 0.06), 0.28, H_MESA - 0.1, M['mesa_pe'], S, v=48, bev=0.02)
cil('mesa_base', (0, 0, 0.16), 0.75, 0.06, M['mesa_pe'], S, v=64, bev=0.02)
cil('holo_base', (0, 0, H_MESA + 0.06), 0.34, 0.05, M['palco'], S, v=64, bev=0.01)
bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.012, location=(0, 0, H_MESA + 0.085), major_segments=96)
acabar(ativo(), M['holo'], 'holo_aro', grupo=S)

# cadeiras e placas
for n in range(1, N_LUG + 1):
    a = ang_lugar(n)
    cx, cy = R_LUG * math.cos(a), R_LUG * math.sin(a)
    rot = a + math.pi / 2  # encosto para fora
    # assento
    cil(f'cadeira_assento_{n}', (cx, cy, 0.50), 0.30, 0.08, M['estofado'], S, v=40, bev=0.03)
    cil(f'cadeira_pe_{n}', (cx, cy, 0.30), 0.05, 0.36, M['mesa_pe'], S, v=16)
    cil(f'cadeira_base_{n}', (cx, cy, 0.135), 0.24, 0.03, M['mesa_pe'], S, v=32, bev=0.01)
    # encosto alto atrás do jogador (afastado do centro)
    bx, by = (R_LUG + 0.27) * math.cos(a), (R_LUG + 0.27) * math.sin(a)
    caixa(f'cadeira_encosto_{n}', (bx, by, 0.98), (0.56, 0.09, 0.95), M['cadeira'], S, bev=0.04, rot=(0, 0, rot))
    caixa(f'cadeira_estofo_{n}', ((R_LUG + 0.215) * math.cos(a), (R_LUG + 0.215) * math.sin(a), 0.98), (0.46, 0.03, 0.80),
          M['estofado'], S, bev=0.012, rot=(0, 0, rot))
    # faixa de luz no topo do encosto (o three.js troca a cor quando o jogador fala)
    caixa(f'luz_{n}', ((R_LUG + 0.27) * math.cos(a), (R_LUG + 0.27) * math.sin(a), 1.47), (0.50, 0.10, 0.025),
          mat(f'luz_mat_{n}', (0.20, 0.85, 1.0), emit=3.0), S, bev=0.008, rot=(0, 0, rot))
    # placa com o número, em pé sobre a mesa, virada para fora (para o jogador e a câmera)
    px, py = (R_MESA - 0.22) * math.cos(a), (R_MESA - 0.22) * math.sin(a)
    caixa(f'placa_{n}', (px, py, H_MESA + 0.12), (0.30, 0.03, 0.15), M['placa'], S, bev=0.01, rot=(math.radians(-12), 0, rot))
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = ativo(); t.data.body = f'J{n}'; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.size = 0.10
    t.data.extrude = 0.004
    t.rotation_euler = (math.radians(90 - 12), 0, rot + math.pi)
    t.location = ((R_MESA - 0.22 + 0.018) * math.cos(a), (R_MESA - 0.22 + 0.018) * math.sin(a), H_MESA + 0.12)
    bpy.ops.object.convert(target='MESH')
    acabar(ativo(), M['placa_txt'], f'placa_txt_{n}', liso=False, grupo=S)

# parede cilíndrica escura com faixas verticais de luz
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=9.0, depth=7, location=(0, 0, 3.5), end_fill_type='NOTHING')
o = ativo(); o.data.flip_normals() if hasattr(o.data, 'flip_normals') else None
acabar(o, M['parede'], 'parede', grupo=S)
for k in range(24):
    a = k * 2 * math.pi / 24
    caixa(f'faixa_{k}', (8.9 * math.cos(a), 8.9 * math.sin(a), 3.0), (0.06, 0.06, 4.5), M['faixa'], S, bev=0.0, rot=(0, 0, a))

# lustre: anel de luz sobre a mesa
bpy.ops.mesh.primitive_torus_add(major_radius=1.3, minor_radius=0.03, location=(0, 0, 3.4), major_segments=128)
acabar(ativo(), M['lustre'], 'lustre', grupo=S)

exportar(S, 'sala.glb')

# =================================================================== BONECO (jogador anônimo)
limpar()
Bn = []
MB = {
    'roupa': mat('roupa', (0.16, 0.17, 0.22), rough=0.8),
    'capuz': mat('capuz', (0.10, 0.10, 0.14), rough=0.9),
    'pele': mat('mascara', (0.85, 0.86, 0.90), rough=0.25),
    'visor': mat('visor', (0.20, 0.85, 1.0), emit=4.0),
    'luva': mat('luva', (0.08, 0.08, 0.10), rough=0.6),
}
# raiz no chão do assento (o three.js põe em cima da cadeira); +Y do Blender = frente (para a mesa)
bpy.ops.object.empty_add(location=(0, 0, 0)); raiz = ativo(); raiz.name = 'boneco'
# tronco: cápsula achatada (sentado: começa no assento, z=0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=0.5, location=(0, 0, 0.36))
tr = ativo(); tr.scale = (0.40, 0.30, 0.62); bpy.ops.object.transform_apply(scale=True)
acabar(tr, MB['roupa'], 'tronco'); pai(tr, raiz)
# cabeça: pivô no pescoço (z=0.70)
bpy.ops.object.empty_add(location=(0, 0, 0.70)); cab = ativo(); cab.name = 'cabeca'; pai(cab, tr)
pai(esfera('cranio', (0, 0, 0.86), 0.17, MB['pele'], None, esc=(0.92, 0.95, 1.08)), cab)
# capuz: esfera maior aberta na frente (corte por boolean simples: escala e deslocamento)
cz = esfera('capuz', (0, -0.035, 0.88), 0.215, MB['capuz'], None, esc=(1.0, 1.05, 1.08))
bpy.ops.object.select_all(action='DESELECT'); cz.select_set(True); bpy.context.view_layer.objects.active = cz
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in cz.data.vertices:
    v.select = v.co.y > 0.10 and abs(v.co.z - 0.0) < 0.17  # frente do capuz (em coordenadas locais após apply)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
md = cz.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.015
bpy.ops.object.modifier_apply(modifier='s')
pai(cz, cab)
# visor: faixa emissiva no lugar dos olhos (cor do jogador no three.js)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.158, depth=0.045, location=(0, 0, 0.885))
vz = ativo(); vz.scale = (1.0, 1.0, 1.0); bpy.ops.object.transform_apply(scale=True)
# só a metade da frente
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in vz.data.vertices:
    v.select = v.co.y < 0.03
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
acabar(vz, MB['visor'], 'visor'); pai(vz, cab)
# braços: pivô no ombro, pendurados e um pouco à frente (mãos perto da mesa)
for lado, sx in (('L', 1), ('R', -1)):
    bpy.ops.object.empty_add(location=(sx * 0.21, 0, 0.60)); om = ativo(); om.name = f'braco_{lado}'; pai(om, tr)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.055, depth=0.42, location=(sx * 0.23, 0.145, 0.46),
                                        rotation=(math.radians(46), 0, 0))  # do ombro (y 0, z 0.60) até a mão (y 0.29, z 0.32)
    b = ativo(); bevel(b, 0.03); acabar(b, MB['roupa'], f'manga_{lado}'); pai(b, om)
    pai(esfera(f'mao_{lado}', (sx * 0.23, 0.29, 0.32), 0.06, MB['luva'], None), om)
Bn.append(raiz)
exportar(Bn, 'boneco.glb')

# =================================================================== PRÉVIA (opcional)
if '--previa' in sys.argv:
    bpy.ops.import_scene.gltf(filepath=os.path.join(SAIDA, 'sala.glb'))
    for n in range(1, N_LUG + 1):
        bpy.ops.import_scene.gltf(filepath=os.path.join(SAIDA, 'boneco.glb'))
        r = [o for o in bpy.context.selected_objects if o.parent is None][0]
        a = ang_lugar(n)
        r.location = (R_LUG * math.cos(a), R_LUG * math.sin(a), 0.54)
        r.rotation_euler = (0, 0, a + math.pi / 2)
    bpy.ops.object.camera_add(location=(0, -6.2, 3.4), rotation=(math.radians(64), 0, 0))
    bpy.context.scene.camera = ativo()
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 4)); ativo().data.energy = 900; ativo().data.size = 3
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.01, 0.012, 0.02, 1)
    sc.render.filepath = os.path.join(SAIDA, 'previa.png')
    bpy.ops.render.render(write_still=True)
    print('[mesa] previa.png')
