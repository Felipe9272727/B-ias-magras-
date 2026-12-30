"""Pessoas da Microsoft Rocketbox (licença MIT) viram GLB leve + um arquivo com os gestos capturados. Uso: blender -b -P gente_blender.py -- <rocketbox> <saida> <elenco.json> [avatares|gestos|tudo]"""
import base64, json, math, subprocess, sys
from array import array
from pathlib import Path
import bpy
from mathutils import Matrix
A = sys.argv[sys.argv.index('--') + 1:]; RB, OUT, EL, MODO = Path(A[0]), Path(A[1]), json.loads(Path(A[2]).read_text()), (A[3] if len(A) > 3 else 'tudo')
OUT.mkdir(parents=True, exist_ok=True); TMP = Path('/tmp/tex'); TMP.mkdir(exist_ok=True)
def zera(): bpy.ops.wm.read_factory_settings(use_empty=True)
def fbx(p): bpy.ops.import_scene.fbx(filepath=str(p), use_anim=True, ignore_leaf_bones=False, automatic_bone_orientation=False)
def converte(tga, lado, alfa=False):
    s = TMP / (tga.stem + ('.png' if alfa else '.jpg'))
    if not s.exists(): subprocess.run(['convert', str(tga), '-auto-orient', '-resize', f'{lado}x{lado}', *([] if alfa else ['-alpha', 'off', '-quality', '88']), str(s)], check=True)
    return s
def material(m, pasta, lado):
    """refaz o material só com cor e relevo; o nome diz o que é: corpo, cabeca, cabelo ou equipo"""
    im = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image] if m.use_nodes else []; nomes = [Path(i.filepath.replace('\\', '/')).name for i in im]; cor = next((n for n in nomes if 'color' in n.lower()), None) or (nomes[0] if nomes else None)
    arq = next((t for t in pasta.iterdir() if cor and t.name.lower() == cor.lower()), None); chave = (cor or m.name).lower(); tipo = 'cabelo' if 'opacity' in chave or 'hair' in chave else 'cabeca' if 'head' in chave else 'corpo' if 'body' in chave else 'equipo'
    if not arq: arq = next((t for t in pasta.iterdir() if any(p in t.name.lower() for p in {'cabelo': ['opacity_color'], 'cabeca': ['head_color'], 'corpo': ['body_color'], 'equipo': ['equipment_color', 'color']}[tipo])), None)
    print('    material', m.name, nomes, '->', tipo, arq.name if arq else None); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); s = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], s.inputs[0]); b.inputs['Roughness'].default_value = 0.8; m.name = tipo
    if arq:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(converte(arq, lado if tipo != 'cabelo' else min(lado, 1024), tipo == 'cabelo'))); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if tipo == 'cabelo': nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        rel = next((x for x in pasta.iterdir() if x.name.lower() == arq.name.lower().replace('color', 'normal')), None)
        if rel: n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(converte(rel, lado))); n.image.colorspace_settings.name = 'Non-Color'; k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs['Color'], k.inputs['Color']); nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
def aplica_escala(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
def avatar(e, primeiro):
    zera(); base = RB / 'Assets/Avatars' / e['pasta']; nome = base.name; fbx(next((base / 'Export').glob(f'{nome}.fbx'))); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); malhas = [o for o in bpy.data.objects if o.type == 'MESH']
    print('==', e['id'], nome, [(o.name, len(o.data.vertices), [m.name for m in o.data.materials]) for o in malhas])
    boas = [o for o in malhas if 'hipoly' in o.name.lower()] or [max(malhas, key=lambda o: len(o.data.vertices))]
    for o in list(bpy.data.objects):
        if o is not arm and o not in boas: bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    if arm.animation_data: arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis = Matrix()
    for m in {m for o in boas for m in o.data.materials if m}: material(m, base / 'Textures', e.get('lado', 1024))
    aplica_escala([arm, *boas]); print('   ossos', len(arm.data.bones), 'altura', round(max((o.matrix_world @ v.co).z for o in boas for v in o.data.vertices), 3), 'escala', tuple(arm.scale))
    if primeiro:
        for b in arm.data.bones: h = arm.matrix_world @ b.head_local; print('   osso', b.name, '<', b.parent.name if b.parent else '-', [round(x, 3) for x in h])
    bpy.ops.object.select_all(action='DESELECT')
    for o in (arm, *boas): o.select_set(True)
    s = OUT / f"{e['id']}.glb"; bpy.ops.export_scene.gltf(filepath=str(s), export_format='GLB', use_selection=True, export_yup=True, export_skins=True, export_animations=False, export_morph=False, export_image_format='AUTO', export_tangents=False); print('   glb', round(s.stat().st_size / 1e6, 2), 'MB')
    # retrato para conferir
    c = bpy.context.scene; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.collection.objects.link(cam); c.camera = cam; cam.data.lens = 70; cam.location = (1.6, -5.2, 1.35); cam.rotation_euler = (math.radians(85.5), 0, math.radians(17)); c.world = bpy.data.worlds.new('w'); c.world.use_nodes = True; c.world.node_tree.nodes['Background'].inputs[0].default_value = (0.32, 0.34, 0.4, 1)
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = 420; l.data.size = 2; l.location = (2.5, -3, 3.4); l.rotation_euler = (math.radians(50), 0, math.radians(38)); c.collection.objects.link(l); c.render.engine = 'CYCLES'; c.cycles.samples = 12; c.cycles.use_denoising = False; c.render.resolution_x, c.render.resolution_y = 360, 640; c.render.filepath = str(OUT / 'retratos' / f"{e['id']}.png"); bpy.ops.render.render(write_still=True)
BASE = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
def gesto(g, primeiro):
    zera(); p = RB / 'Assets/Animations' / g['arq']; fbx(p); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ac = arm.animation_data.action; a, b = (int(round(x)) for x in ac.frame_range); fps = bpy.context.scene.render.fps; passo = 2 if fps > 20 else 1; ini = a + int(g.get('de', 0) * fps); fim = min(b, a + int(g['ate'] * fps)) if 'ate' in g else b; esc = arm.matrix_world.to_scale()[0]; rot = arm.matrix_world.to_3x3().normalized().to_4x4()
    ossos = [x.name for x in arm.pose.bones if 'Nub' not in x.name and not any(k in x.name for k in ('Eye', 'Lip', 'Jaw', 'Tongue', 'Cheek', 'brow', 'Brow', 'Nose', 'Mouth'))]
    if primeiro: print('   gesto', g['id'], 'fps', fps, 'quadros', a, b, 'escala', esc, 'ossos', len(ossos), ossos[:80])
    Q, T = array('h'), array('f')
    for f in range(ini, fim + 1, passo):
        bpy.context.scene.frame_set(f); W = arm.matrix_world.copy()   # a bacia do Biped anda no objeto Bip01, que e o proprio armature: por isso a matriz e lida a cada quadro
        for n in ossos:
            x = arm.pose.bones[n]; m = x.parent.matrix.inverted_safe() @ x.matrix if x.parent else BASE @ W @ x.matrix; q = m.normalized().to_quaternion(); Q.extend(int(round(max(-1, min(1, v)) * 32767)) for v in (q.x, q.y, q.z, q.w))
        r = arm.pose.bones[ossos[0]]; v = (BASE @ W @ r.matrix).to_translation(); T.extend([v.x, v.y, v.z])
    n = len(T) // 3; print('  ', g['id'], n, 'amostras', round(n * passo / fps, 1), 's', 'bacia', [round(v, 3) for v in T[:3]], [round(v, 3) for v in T[-3:]]); return dict(id=g['id'], fps=fps / passo, n=n, ossos=ossos, q=base64.b64encode(Q.tobytes()).decode(), t=[round(x, 4) for x in T])
if MODO in ('tudo', 'avatares'):
    for i, e in enumerate(EL['avatares']): avatar(e, i == 0)
if MODO in ('tudo', 'gestos'):
    J = []
    for i, g in enumerate(EL['gestos']):
        try: J.append(gesto(g, i == 0))
        except Exception as x: print('  FALHOU', g['id'], x)
    s = OUT / 'gestos.json'; s.write_text(json.dumps(J, separators=(',', ':'))); print('gestos', len(J), round(s.stat().st_size / 1e6, 2), 'MB')
