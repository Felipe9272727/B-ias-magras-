"""Estúdio de praia para provar a pele: céu de foto, um sol só tirado da própria foto, exposição pelo cartão cinza, areia e lente em metros."""
import bpy, os, math, subprocess
import numpy as np
from mathutils import Vector
from pele import Nos
PH = os.environ.get('PH', '/tmp')
#            céu                              pontos de sol, tem sol, compensação
LUZ = {'baixo': ('syferfontein_18d_clear_puresky', 2.3, 1, 0.), 'meiodia': ('qwantani_noon_puresky', 2.6, 1, 0.), 'sombra': ('kloofendal_43d_clear_puresky', 0, 0, .35), 'dourado': ('syferfontein_6d_clear_puresky', 2., 1, 0.)}


def baixa(nome, url):
    a = f'{PH}/{nome}'
    if not os.path.exists(a): subprocess.run(['curl', '-fsSL', '--retry', '5', '-o', a, url], check=True)
    return a


def luz(nome, az_sol):
    """az_sol: de onde vem o sol, em graus no plano do chão (0 = +X, -90 = da câmera que fica em -Y)"""
    sc = bpy.context.scene; ceu, pontos, tem, comp = LUZ[nome]; im = bpy.data.images.load(baixa(ceu + '.hdr', f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/{ceu}_2k.hdr')); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[..., :3]; lu = a @ np.array([.2126, .7152, .0722], np.float32)
    th = (np.arange(H) + .5) / H * math.pi - math.pi / 2; j0, i0 = np.unravel_index(lu.argmax(), lu.shape); jj, ii = np.nonzero(lu > lu.max() * .3); w = lu[jj, ii]; p = (np.abs(jj - j0) < H / 60) & (np.abs(ii - i0) < W / 60); J, I = (jj[p] * w[p]).sum() / w[p].sum(), (ii[p] * w[p]).sum() / w[p].sum(); alt = (J + .5) / H * math.pi - math.pi / 2; az = math.pi - (I + .5) / W * 2 * math.pi
    lim = float(np.median(lu[H // 2:])) * 9; dO = np.cos(th) * (math.pi / H) * (2 * math.pi / W); cima = th > 0; E = float((np.minimum(lu, lim) * (np.sin(th) * dO)[:, None])[cima].sum()); cr = a[max(0, j0 - 2):j0 + 3, max(0, i0 - 2):i0 + 3].reshape(-1, 3).mean(0); cr = cr / cr.max()
    wo = bpy.data.worlds.new('ceu'); sc.world = wo; wo.use_nodes = True; nt = wo.node_tree; nt.nodes.clear(); n = Nos(nt); alvo = math.radians(az_sol); tc = n.novo('TexCoord'); mp = n.novo('Mapping'); n.poe(mp.inputs[0], tc.outputs['Generated']); mp.inputs['Rotation'].default_value = (0, 0, az - alvo); t = n.novo('TexEnvironment', image=im); n.poe(t.inputs[0], mp.outputs[0]); b = n.novo('Background'); n.poe(b.inputs[0], n.vet('MINIMUM', t.outputs[0], (lim,) * 3)); o = n.novo('OutputWorld'); n.poe(o.inputs[0], b.outputs[0])
    d = Vector((math.cos(alvo) * math.cos(alt), math.sin(alvo) * math.cos(alt), math.sin(alt))); forca = (2 ** pontos - 1) * E / math.sin(alt) if tem else 0
    if tem: l = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); l.data.angle = .0093; l.data.energy = forca; l.data.color = tuple(1 + .8 * (float(v) - 1) for v in cr); l.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
    else:   # sombra aberta: um paredão de pedra atrás tapa o lado do sol e metade do céu
        me = bpy.data.meshes.new('parede'); me.from_pydata([(-3, 1.3, -1), (3, 1.3, -1), (3, 1.0, 2.6), (-3, 1.0, 2.6)], [], [(0, 1, 2, 3)]); M = bpy.data.materials.new('parede'); M.use_nodes = True; q = M.node_tree.nodes['Principled BSDF'].inputs; q['Base Color'].default_value = (.07, .063, .058, 1); q['Roughness'].default_value = .9; me.materials.append(M); sc.collection.objects.link(bpy.data.objects.new('parede', me)); E *= .62
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = math.log2(math.pi / (E + forca * math.sin(alt))) + comp; print('LUZ', nome, 'sol a', round(math.degrees(alt), 1), 'graus; céu no chão', round(E, 3), 'sol no chão', round(forca * math.sin(alt), 3), 'exposição', round(sc.view_settings.exposure, 2), flush=True)


def cartao(alvo=118):
    """acerta a exposição: um cartão de 18% deitado no sol tem que sair com este valor de 8 bits, medido no arquivo"""
    sc = bpy.context.scene; r = sc.render; guarda = [(o, o.hide_render) for o in sc.objects]; velho = (sc.camera, r.resolution_x, r.resolution_y, r.filepath, sc.cycles.samples, sc.cycles.use_denoising)
    for o, _ in guarda: o.hide_render = o.type != 'LIGHT'
    me = bpy.data.meshes.new('cartao'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); M = bpy.data.materials.new('cartao'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); d = n.novo('BsdfDiffuse'); n.poe(d.inputs[0], (.18, .18, .18)); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], d.outputs[0]); me.materials.append(M); q = bpy.data.objects.new('cartao', me); sc.collection.objects.link(q)
    k = bpy.data.objects.new('cam_cartao', bpy.data.cameras.new('cam_cartao')); k.data.type = 'ORTHO'; k.data.ortho_scale = .5; k.location = (0, 0, 2); sc.collection.objects.link(k); sc.camera = k; r.resolution_x = r.resolution_y = 24; sc.cycles.samples = 64; sc.cycles.use_denoising = False; r.filepath = PH + '/cartao.png'; v = sc.view_settings
    for _ in range(5):
        bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); a = np.empty(24 * 24 * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); m = float(a.reshape(-1, 4)[:, :3].mean()) * 255; print('CARTAO', round(m, 1), 'exposição', round(v.exposure, 3), flush=True)
        if abs(m - alvo) < 1: break
        v.exposure += (alvo - m) / 42
    bpy.data.objects.remove(q); bpy.data.objects.remove(k); [setattr(o, 'hide_render', h) for o, h in guarda]; sc.camera, r.resolution_x, r.resolution_y, r.filepath, sc.cycles.samples, sc.cycles.use_denoising = velho


def areia(z):
    """chão de areia vulcânica sal e pimenta, só para a luz rebater certo"""
    N = 420; u = np.linspace(-1, 1, N); l = np.sign(u) * np.abs(u) ** 2.2 * 3; X, Y = np.meshgrid(l, l, indexing='xy'); rg = np.random.default_rng(3); Z = np.zeros_like(X)
    for f, h in ((9, .0035), (23, .0016), (61, .0008), (140, .0005)):
        for _ in range(7): k = rg.normal(0, f, 2); Z += h * np.sin(k[0] * X + k[1] * Y + rg.uniform(0, 6.28)) / 2.6
    V = np.stack([X, Y, Z + z], -1).reshape(-1, 3); i = np.arange(N * N).reshape(N, N); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('chao'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F))
    M = bpy.data.materials.new('areia'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); mm = n.vet('SCALE', n.novo('NewGeometry').outputs['Position'], esc=1000.); d, a, b, _ = n.celula(mm, .62); r = n.novo('ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; el = r.color_ramp.elements
    for k, (x, c) in enumerate(((0, (.050, .047, .047)), (.46, (.120, .102, .086)), (.74, (.235, .195, .135)), (.91, (.56, .50, .42)))): e = el[k] if k < 2 else el.new(x); e.position = x; e.color = (*c, 1)
    n.poe(r.inputs[0], a); c = n.mix(1., r.outputs[0], n.mix(n.ruido(mm, 60, 5.), (.72, .71, .70), (1.25, 1.22, 1.18)), 'MULTIPLY'); bp = n.novo('Bump'); n.poe(bp.inputs['Strength'], 1.); n.poe(bp.inputs['Distance'], 1.); n.poe(bp.inputs['Height'], n.soma(n.vezes(n.nao(d), 2.6e-4), n.vezes(n.ruido(mm, 4., 5., .6), 9e-4)))
    s = n.novo('BsdfPrincipled'); n.poe(s.inputs['Base Color'], c); n.poe(s.inputs['Roughness'], .88); n.poe(s.inputs['Normal'], bp.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], s.outputs[0]); me.materials.append(M); o = bpy.data.objects.new('chao', me); bpy.context.scene.collection.objects.link(o); return o


def camera(alvo, de, largura, lente=100, abertura=11.):
    """alvo em metros; de = direção de onde se olha; largura do quadro no alvo, em metros"""
    sc = bpy.context.scene; c = sc.camera
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c
    d = Vector(de).normalized(); c.data.lens = lente; c.data.sensor_width = 36; dist = largura * lente / 36; c.location = Vector(alvo) + d * dist; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); c.data.clip_start = .005; c.data.clip_end = 100; c.data.dof.use_dof = abertura > 0; c.data.dof.aperture_fstop = abertura or 8; c.data.dof.aperture_blades = 7; c.data.dof.focus_distance = dist; return dist
