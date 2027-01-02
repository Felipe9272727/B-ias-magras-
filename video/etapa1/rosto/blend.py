"""blend.py: o que mexe no Blender: malha a partir de conta, câmera com régua, materiais de olhar. Objeto no eixo do contrato (m)."""
import bpy, os, math, time, json
from mathutils import Vector, Matrix
from forma import *

# vivo: o bicho com a frente levantada, que é a posição do próprio escaneamento
VIVO = Matrix([list(R.T[i]) + [float(-(R.T @ t0)[i])] for i in range(3)] + [[0, 0, 0, 1]])

def abre_base():
    bpy.ops.wm.open_mainfile(filepath=f'{PH}/corpo_base_v0.blend'); sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name != 'krav_base': bpy.data.objects.remove(o)
    return sc, bpy.data.objects['krav_base']

def malha(nome, V, F, mats=(), M=None, UV=None, liso=True, atr=None, col=None):
    """V em metros (contrato); F triângulos ou quadriláteros; UV por canto (F,k,2) ou por ponto (V,2); atr {nome: (tipo, valores por ponto)}"""
    me = bpy.data.meshes.new(nome); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', np.asarray(F, np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), k, np.int32))
    if M is not None: me.polygons.foreach_set('material_index', np.asarray(M, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(F), liso)); me.update(calc_edges=True)
    if UV is not None: UV = np.asarray(UV); UV = UV[F] if UV.ndim == 2 else UV; me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV.astype(np.float32).ravel())
    for n, (t, v) in (atr or {}).items(): me.attributes.new(n, t, 'POINT').data.foreach_set({'FLOAT': 'value', 'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color'}[t], np.asarray(v, np.float32).ravel())
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(nome, me); (col or bpy.context.scene.collection).objects.link(o); return o

def simples(nome, cor=(.5, .5, .5), aspero=.6, emite=None, imagem=None):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = aspero; t = None
    if imagem: t = nt.nodes.new('ShaderNodeTexImage'); t.image = imagem; t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if emite: e = nt.nodes.new('ShaderNodeEmission'); nt.links.new((t or nt.nodes.new('ShaderNodeRGB')).outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m

def motor(am=24):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = am; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .015
    r.threads_mode = 'AUTO'; r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; return sc

def estudio(fundo=(.42, .46, .52), forca=.8, sois=(((-.55, -.7, .8), 3.0, (1, .95, .88)), ((.7, .6, .3), 1.0, (.8, .9, 1)))):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*fundo, 1); b.inputs[1].default_value = forca
    for d, e, k in sois: l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = k; l.angle = .03; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)

def foto(nome, alvo, de, largura, res=(1400, 950), orto=True, lente=100, am=None, cima=(0, 0, 1), f=0, foco=None):
    """alvo em unidades do arquivo, largura em mm; de = de onde se olha, eixo do arquivo"""
    sc = bpy.context.scene; c = sc.camera
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c
    a = Vector(np.asarray(alvo, float) * U / 1000); L = largura / 1000; d = Vector(de).normalized(); c.data.type = 'ORTHO' if orto else 'PERSP'; c.data.ortho_scale = L; c.data.lens = lente; c.data.sensor_width = 36; dist = .4 if orto else L * lente / 36
    x = Vector(cima).cross(d); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = d.cross(x); c.matrix_world = Matrix.Translation(a + d * dist) @ Matrix((x, y, d)).transposed().to_4x4(); c.data.clip_start = .002; c.data.clip_end = 100
    c.data.dof.use_dof = f > 0; c.data.dof.aperture_fstop = f or 8; c.data.dof.focus_distance = dist if foco is None else (Vector(np.asarray(foco, float) * U / 1000) - c.location).dot(-d)
    r = sc.render; r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100; r.filepath = os.path.join(SAIDA, nome + '.jpg'); a0 = sc.cycles.samples; sc.cycles.samples = am or a0; t = time.time(); bpy.ops.render.render(write_still=True); sc.cycles.samples = a0; diz('FOTO', nome, round(time.time() - t, 1), 's')
