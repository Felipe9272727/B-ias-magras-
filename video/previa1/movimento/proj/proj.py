"""teste D. Embrulha uma cena pronta para o render.py (env CENA_BASE) e troca so o necessario.
MODO=ancora   quadro-chave simples, sem borrao, e o mapa de pecas (indice) e de profundidade
MODO=projeta  a imagem da IA (PASTA_TEX/p###.png, uma por peca) volta na geometria pela camera do quadro-chave; cada peca do bicho leva a sua projecao presa nela. Agua segue com o material 3D
MODO=normal   nada muda (comparacao)"""
import importlib, json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix
BASE = os.environ['CENA_BASE']; MODO = os.environ.get('MODO', 'normal'); REF = int(os.environ.get('REF', 75)); TEX = os.environ.get('PASTA_TEX', ''); sys.path.insert(0, os.path.dirname(BASE)); B = importlib.import_module(os.path.basename(BASE)[:-3]); T = {}
if os.environ['PLANO'] == 'k0_taru_perto': B.FOCO['k0_taru_perto'] = dict(em=(0., -.05), qual='k0', fino=.0018, longe=1.4); B.pinta = lambda *a, **k: None          # o Taru com a pele dele, sem tinta de povo
AGUA = tuple(os.environ.get('AGUA', 'agua,mar,onda,espuma,bolha,respingo,filme').split(','))
def monta(cena, op): T['op'] = op; return B.monta(cena, op)
def atualiza(cena, t): B.atualiza(cena, t)
def eh_agua(o): return any(o.name.lower().startswith(a) or any(s.material and s.material.name.lower().startswith(a) for s in o.material_slots) for a in AGUA)


def classes(cena):
    """indice de cada objeto: 1 = tudo o que esta parado, 2 = agua, 10 em diante = uma peca do bicho e o que anda preso nela"""
    K = {}; pecas = [bpy.data.objects[p] for p in T['op'].get('_pecas', []) if p in bpy.data.objects and p != 'provisao']
    for i, p in enumerate(pecas):
        for o in [p] + list(p.children_recursive):
            if o.name not in K or o is p: K[o.name] = 10 + i
    for o in cena.objects:
        if o.name not in K: K[o.name] = 2 if eh_agua(o) else 1
        o.pass_index = K[o.name]
    return K, pecas


def saidas(cena, pares, pasta):
    cena.render.use_compositing = True; cena.use_nodes = True; n = cena.node_tree; n.nodes.clear(); rl = n.nodes.new('CompositorNodeRLayers'); c = n.nodes.new('CompositorNodeComposite'); n.links.new(rl.outputs['Image'], c.inputs['Image']); a = n.nodes.new('CompositorNodeOutputFile'); a.base_path = pasta; a.format.file_format = 'OPEN_EXR'; a.format.color_depth = '32'; a.format.exr_codec = 'ZIP'; a.file_slots.clear()
    for nome, sai in pares: a.file_slots.new(nome + '_'); n.links.new(rl.outputs[sai], a.inputs[-1])


def material(nome, img, empty, f, asp, velho=None):
    """cor pronta pela camera do quadro-chave. empty = a camera do quadro-chave presa na peca"""
    m = bpy.data.materials.new(nome); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); tc.object = empty; s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0])
    def conta(op, a, b):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    z = conta('MULTIPLY', s.outputs['Z'], -1.); u = conta('ADD', conta('MULTIPLY', conta('DIVIDE', s.outputs['X'], z), f), .5); v = conta('ADD', conta('MULTIPLY', conta('DIVIDE', s.outputs['Y'], z), f * asp), .5); c = N.new('ShaderNodeCombineXYZ'); L.new(u, c.inputs[0]); L.new(v, c.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = img; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; L.new(c.outputs[0], t.inputs[0])
    g = N.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; L.new(t.outputs['Color'], g.inputs[0]); e = N.new('ShaderNodeEmission'); L.new(g.outputs[0], e.inputs[0]); e.inputs[1].default_value = float(os.environ.get('BRILHO', .6)); o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs['Surface'])
    for nome_, val in (('cor', t.outputs['Color']), ('peso', None)):
        a = N.new('ShaderNodeOutputAOV'); a.aov_name = nome_
        if val: L.new(val, a.inputs['Color'])
        else: a.inputs['Value'].default_value = 1.
    return m


def troca_material(o, m):
    """devolve o que nao deu para trocar (material dentro de nos de geometria ou de fios)"""
    falta = []
    if o.type in ('MESH', 'CURVE', 'CURVES', 'POINTCLOUD'):
        if not o.material_slots: o.data.materials.append(None)
        for s in o.material_slots: s.link = 'OBJECT'; s.material = m
    for x in getattr(o, 'modifiers', []):
        if x.type == 'NODES' and x.node_group and any(n.type == 'SET_MATERIAL' for n in x.node_group.nodes):
            g = x.node_group = x.node_group.copy()
            for n in g.nodes:
                if n.type == 'SET_MATERIAL':
                    for l in list(n.inputs['Material'].links): g.links.remove(l)
                    n.inputs['Material'].default_value = m
    return falta


def plano(cena, nome, quadros, percurso):
    B.plano(cena, nome, quadros, percurso); K, pecas = classes(cena); vl = cena.view_layers[0]; S = T['op']['saida']; json.dump(dict(classes=K, pecas=[p.name for p in pecas]), open(f'{S}/classes.json', 'w'))
    for o in sorted(cena.objects, key=lambda o: K[o.name]): print('OBJ', K[o.name], o.type, o.name, [s.material.name for s in o.material_slots if s.material][:3], [x.type for x in getattr(o, 'modifiers', [])][:3], o.hide_render, flush=True)
    if MODO == 'normal': return
    agora = cena.frame_current; cena.frame_set(REF); cam = bpy.data.objects['CAM_' + nome]; dep = bpy.context.evaluated_depsgraph_get(); CM = cam.evaluated_get(dep).matrix_world.copy(); lente = cam.evaluated_get(dep).data.lens; f = lente / cam.data.sensor_width; r = cena.render; asp = r.resolution_x / r.resolution_y; print('CAMERA do quadro-chave', REF + 1, 'lente', lente, 'sensor', cam.data.sensor_width, flush=True)
    if MODO == 'ancora': vl.use_pass_object_index = vl.use_pass_z = True; cam.data.dof.use_dof = False; r.use_motion_blur = False; saidas(cena, [('indice', 'IndexOB'), ('fundo', 'Depth')], S); cena.frame_set(agora); return
    for nome_, tipo in (('cor', 'COLOR'), ('peso', 'VALUE')): a = vl.aovs.add(); a.name = nome_; a.type = tipo
    saidas(cena, [('cor', 'cor'), ('peso', 'peso')], S); W = {p.name: p.evaluated_get(dep).matrix_world.copy() for p in pecas}; feitos = {}
    def mat_de(k):
        if k in feitos: return feitos[k]
        e = bpy.data.objects.new(f'PROJ_{k}', None); cena.collection.objects.link(e); e.hide_render = True
        if k >= 10: p = pecas[k - 10]; e.parent = p; e.matrix_parent_inverse = Matrix(); e.matrix_basis = W[p.name].inverted() @ CM
        else: e.matrix_world = CM
        a = f'{TEX}/p{k:03d}.png'; img = bpy.data.images.load(a if os.path.exists(a) else f'{TEX}/p001.png'); img.colorspace_settings.name = 'Non-Color'; feitos[k] = material(f'PROJ_{k}', img, e, f, asp); return feitos[k]
    for o in list(cena.objects):
        k = K.get(o.name, 0)
        if k in (0, 2) or o.type in ('EMPTY', 'CAMERA', 'LIGHT'): continue
        troca_material(o, mat_de(k))
    # ceu: uma cupula enorme que so a camera ve
    if os.environ.get('CEU', '1') == '1':
        import bmesh
        me = bpy.data.meshes.new('cupula'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=32, radius=9e4); b.to_mesh(me); b.free(); o = bpy.data.objects.new('cupula', me); cena.collection.objects.link(o); o.location = CM.translation; me.materials.append(mat_de(0)); cam.data.clip_end = max(cam.data.clip_end, 2e5)
        for v in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(o, v, False)
    c = cena.cycles; c.max_bounces = 3; c.diffuse_bounces = 1; c.use_denoising = os.environ['PLANO'] == 'm_costa'; cena.frame_set(agora); print('PROJETA', len(feitos), 'projecoes', flush=True)
