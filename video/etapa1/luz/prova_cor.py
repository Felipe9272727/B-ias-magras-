"""prova_cor.py: o mesmo corpo na luz da folha do bloco CORPO e na luz do filme, lado a lado, para achar quem lava a cor.   blender -b -P prova_cor.py -- <corpo.blend>"""
import os, subprocess, sys
import bpy, numpy as np
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); PH, SA = os.environ['PH'], os.environ['SAIDA']; sys.path[:0] = [AQUI, PH + '/blocos/video/etapa1/corpo']
import luz, krav, cameras_a
arq = sys.argv[sys.argv.index('--') + 1]; nome = PH + '/' + arq
if not os.path.exists(nome): subprocess.run(['curl', '-fsSL', '--retry', '4', '-o', nome, 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/' + arq], check=True)
bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.context.scene; P = krav.carrega(nome, 'perto'); print('PECAS', len(P))
for i in bpy.data.images: print('IMAGEM', i.name, tuple(i.size), 'espaco', i.colorspace_settings.name, 'float', i.is_float)
for m in bpy.data.materials:
    for n in m.node_tree.nodes if m.use_nodes else ():
        if n.type == 'BSDF_PRINCIPLED': print('MATERIAL', m.name, {k: n.inputs[k].is_linked or (tuple(round(v, 3) for v in n.inputs[k].default_value) if k == 'Base Color' else round(n.inputs[k].default_value, 3)) for k in ('Base Color', 'Metallic', 'Roughness', 'Specular IOR Level')})


def tinta(nome, cor, rug=1., brilho=0.):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = brilho; return m
def placa(x, y, z, lado, mat): bpy.ops.mesh.primitive_plane_add(size=lado, location=(x, y, z)); bpy.context.object.data.materials.append(mat)
placa(0, 0, -.04, 3, tinta('chao', (.11, .105, .095), .9, .3))
for x, v in ((-.035, .05), (0, .18), (.035, .90)): placa(x, -.095, -.0395, .03, tinta('cartao', (v, v, v)))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.collection.objects.link(cam); c.camera = cam; cam.data.lens = 60; cam.data.sensor_width = 24.89; cam.location = (-.12, -.33, .24); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector((0, -.01, -.005)) - cam.location).to_track_quat('-Z', 'Y')
c.render.engine = 'CYCLES'; c.cycles.samples = 32; c.cycles.use_denoising = True; c.render.resolution_x, c.render.resolution_y = 660, 440; c.render.image_settings.file_format = 'JPEG'; c.render.image_settings.quality = 94; feitos = []


def foto(nome, ve, look, exp):
    v = c.view_settings; v.look = 'None'; v.view_transform = ve; v.look = look; v.exposure = exp; a = f'{SA}/{nome}.jpg'; c.render.filepath = a; bpy.ops.render.render(write_still=True); feitos.append(a)
    i = bpy.data.images.load(a); p = np.empty(660 * 440 * 4, np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i); p = p.reshape(440, 660, 4)[::-1, :, :3] * 255; print('FOTO %-40s exposicao %.2f  casco %s  tela mediana %.0f' % (nome, exp, p[150:190, 310:350].mean((0, 1)).round(0), np.median(p)), flush=True)


for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
w = bpy.data.worlds.new('m'); c.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .6, .66, 1); b.inputs[1].default_value = .8; s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); c.collection.objects.link(s); s.data.energy = 2.2; s.data.angle = .1; s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = Vector((.5, .7, -1.)).to_track_quat('-Z', 'Y')
M, A = 'AgX - Medium High Contrast', 'AgX - High Contrast'
foto('1_folha_do_CORPO_Standard', 'Standard', 'None', 0.); foto('2_luz_do_CORPO_com_AgX', 'AgX', M, 0.)
K = cameras_a.LUZ; L = luz.ceu(c, K['hdri'], K['azimute'], K['pontos'], K['compensa']); e = L['exposicao']; foto('3_filme_sem_rebate', 'AgX', M, e); luz.rebate(c, L, list(P.values()), K['rebate'])
foto('4_filme_como_esta', 'AgX', M, e); foto('5_filme_com_Standard', 'Standard', 'None', e); foto('6_AgX_medio_menos_1', 'AgX', M, e - 1); foto('7_AgX_alto_menos_0.6', 'AgX', A, e - .6); foto('8_AgX_alto_menos_1', 'AgX', A, e - 1)
for i in bpy.data.images:
    if i.name.startswith('krav') or 'puresky' not in i.name and i.size[0] >= 1024: i.colorspace_settings.name = 'Non-Color'
foto('9_errado_foto_lida_como_dado', 'AgX', M, e); subprocess.run(['python3', AQUI + '/folha.py', SA + '/prova_cor.jpg', '3', '2000'] + feitos, check=True)
