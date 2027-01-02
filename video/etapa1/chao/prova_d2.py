"""A subida do fim da demo (plano D2 do bloco LUZ) só com o chão: malha contra grãos a 3 m da cova, e a beira da área de grãos.
Uso: prova_d2.py -- [fase=0,1] [mancha=1] [quadros=736,770,811,892] [res=1920x1080] [coisas=0]"""
import bpy, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, palco, areia, graos
from nos import material, fecha, malha, objeto
from mathutils import Vector

A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]); S = os.environ['SAIDA']; W, H = (int(v) for v in A.get('res', '1920x1080').split('x')); QUADROS = [int(v) for v in A.get('quadros', '736,770,811,892').split(',') if v]


def _calma(u, r=.30):
    u = min(max(u, 0.), 1.); v = 1. / (1. - r); s = lambda q: q ** 3 - q ** 4 / 2
    return v * r * s(u / r) if u < r else 1. - v * r * s((1 - u) / r) if u > 1 - r else v * (r / 2 + u - r)


def d2(t):
    """a mesma conta de luz/cameras_demo.py (7cd9556): lugar, graus para baixo, giro, lente, foco, abertura"""
    k = _calma((t - 22.8) / 6.9); e = (3.2 ** k - 1) / 2.2; return (-.0404 + .46 * e, -.2470 - 2.62 * e, .1782 + 1.62 * e), 31. + (14. - 31.) * k, -8. + 18. * k, 35. * (18. / 35.) ** k, .305 * (5. / .305) ** k, 16 - 8 * k


bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; chao.usa('A'); palco.ajusta(cena, W, H, int(A.get('amostras', 32))); cena.render.fps = 30; cena.frame_end = 1000
c = bpy.data.cameras.new('cam'); o = objeto('cam', c); cena.camera = o; c.sensor_width = 24.89; c.clip_start = .002; c.clip_end = 1e4; c.dof.use_dof = True
for q in range(601, 893, 3):
    p, desce, gira, mm, f, ab = d2((q - 1) / 30); i, g = math.radians(desce), math.radians(90 + gira); d = Vector((math.cos(i) * math.cos(g), math.cos(i) * math.sin(g), -math.sin(i))); o.location = p; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; c.dof.focus_distance = f; c.dof.aperture_fstop = ab
    for w in ('location', 'rotation_euler'): o.keyframe_insert(w, frame=q)
    c.keyframe_insert('lens', frame=q); c.dof.keyframe_insert('focus_distance', frame=q); c.dof.keyframe_insert('aperture_fstop', frame=q)
cena.frame_set(601); palco.luz(cena, 37.); t0 = time.time(); ar = areia.monta(cena, 'aberta', 20., quadros=list(range(601, 893, 15)) + [892], coisas=A.get('coisas', '0') == '1', provisao=False); print('MONTOU', round(time.time() - t0, 1), 's', flush=True)
if 'rocha_1' in bpy.data.objects:          # no filme o bloco LUZ põe esta pedra em outro lugar (PEDRA_MUDA em cena_a.py)
    r = bpy.data.objects['rocha_1']; r.location = (-.125, .840, r.location.z + float(chao.altura(-.125, .840)) - float(chao.altura(.360, .430)))
for n, (dx, dy) in dict(ramo_0=(.55, -.10), ramo_2=(-.70, -.05)).items():          # RAMO_MUDA, também do cena_a.py da LUZ
    r = bpy.data.objects.get(n)
    if r: v = np.empty(len(r.data.vertices) * 3); r.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)[::97]; r.location = (dx, dy, float(np.median(chao.altura(v[:, 0] + dx, v[:, 1] + dy) - chao.altura(v[:, 0], v[:, 1]))))
X0, X1, Y0, Y1 = -.45, .15, 2.75, 3.15; G = None
if A.get('mancha', '1') == '1':
    partes = [graos.sorteia(k, (x, x + .1, y, y + .1)) for k in ('grosso', 'fino', 'graudo') for x in np.arange(X0, X1 - .01, .1) for y in np.arange(Y0, Y1 - .01, .1)]; g = graos.junta(partes); G = areia.planta('mancha', g, areia.arvore_instancias(ar.col)); print('MANCHA', len(g['tom']), 'graos', flush=True)


def foto(nome): cena.render.filepath = f'{S}/{nome}.jpg'; bpy.ops.render.render(write_still=True)


def mede():
    """média e contraste dentro da mancha (encolhida 8 cm), linear"""
    from bpy_extras.object_utils import world_to_camera_view as na_tela
    r = cena.render; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = arq = f'{S}/m.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(arq); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(arq); a = a.reshape(H, W, 4)[..., :3]; r.image_settings.file_format = 'JPEG'
    Q = [(X0 + .08, Y0 + .08), (X1 - .08, Y0 + .08), (X1 - .08, Y1 - .08), (X0 + .08, Y1 - .08)]; p = np.array([[*na_tela(cena, cena.camera, Vector((x, y, float(chao.altura(x, y)))))][:2] for x, y in Q]) * (W, H); yy, xx = np.mgrid[:H, :W]; den = np.ones((H, W), bool)
    for k in range(4): u, w = p[k], p[(k + 1) % 4]; den &= (w[0] - u[0]) * (yy - u[1]) - (w[1] - u[1]) * (xx - u[0]) > 0
    v = a[den]; l = v @ np.array([.2126, .7152, .0722]); return v.mean(0), float(l.std() / l.mean()), int(den.sum())


if A.get('linha'):          # de onde vem a beira reta ao lado da cova no fim da subida: o mesmo recorte com uma camada desligada por vez
    r = cena.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = *(float(v) / 1920 for v in A.get('lados', '600,1500').split(',')), 0., float(A.get('alto', 200)) / 1080; cena.frame_set(int(A.get('quadro', 892))); fixo = {n: bpy.data.objects.get(n) for n in ('graos_parados', 'graos_em_cima', 'graos_vivos', 'graos_po')}; print('CAMADAS', [o.name for o in bpy.data.objects if 'gra' in o.name or 'chao' in o.name], flush=True)
    foto('tudo')
    if A['linha'] == 'so': raise SystemExit
    g = bpy.data.objects['graos_parados']; g.hide_render = True; foto('sem_graos'); g.hide_render = False; ms = [o.data for o in (bpy.data.objects['chao'], bpy.data.objects.get('chao_vivo')) if o]; antes = []
    for me in ms: v = np.empty(len(me.vertices), np.float32); me.attributes['perto'].data.foreach_get('value', v); antes.append(v); me.attributes['perto'].data.foreach_set('value', 0 * v); me.update()
    foto('sem_po'); g.hide_render = True; foto('sem_os_dois'); g.hide_render = False
    for me, v in zip(ms, antes): me.attributes['perto'].data.foreach_set('value', v); me.update()
    for o in bpy.data.objects:
        if o.name.startswith('chao'): o.hide_render = True
    foto('so_graos'); raise SystemExit
for fase in [float(v) for v in A.get('fase', '1').split(',')]:
    if 'fase' in A: areia.liga_fase(cena, quanto=fase)          # sem `fase`, vale o que a areia faz sozinha
    cena.frame_set(892)
    if G:
        R = {}
        for nome, some in (('graos', False), ('malha', True)): G.hide_render = some; R[nome] = mede()
        print('MANCHA fase %.0f' % fase, 'graos', np.round(R['graos'][0], 4), 'contraste %.3f' % R['graos'][1], 'malha', np.round(R['malha'][0], 4), 'contraste %.3f' % R['malha'][1], 'malha/graos', np.round(R['malha'][0] / R['graos'][0], 3), 'contraste %.2f' % (R['malha'][1] / R['graos'][1]), R['graos'][2], 'pixels', flush=True); G.hide_render = False; foto(f'mancha_f{fase:.0f}'); G.hide_render = True
    for q in QUADROS: cena.frame_set(q); t0 = time.time(); foto(f'd2_f{fase:.0f}_{q:04d}'); print('QUADRO', q, round(time.time() - t0, 1), 's', flush=True)
