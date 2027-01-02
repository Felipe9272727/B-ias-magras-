# vitrine: olha o material livre antes de escolher.  uso: vitrine.py ceus | vitrine.py modelos <grupo>
import bpy, sys, os, math, json, subprocess, time
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; PH = os.environ['PH']; SAIDA = os.environ['SAIDA']; SOLTAS = PH + '/soltas'; os.makedirs(SOLTAS, exist_ok=True)
TV1 = 'https://huggingface.co/datasets/YiboZhang2001/TexVerse-1K/resolve/main/glbs/glbs_1k/'
def baixa(u, f):
    f = os.path.join(PH, f); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): subprocess.run(['curl', '-fsSL', '--retry', '4', '-A', 'estudo-3d/1.0', '-o', f, u], check=True)
    return f
def ph(nome, res='1k'):
    d = json.load(open(baixa(f'https://api.polyhaven.com/files/{nome}', f'{nome}/f.json')))['gltf'][res]['gltf']
    f = baixa(d['url'], f'{nome}/{nome}.gltf')
    for k, v in d['include'].items(): baixa(v['url'], f'{nome}/{k}')
    return f
GRUPOS = {
 'rochas': [('basalto_tronco 5ce50746', TV1 + '000-061/5ce5074605e042389b470b2d6df9e09f_1024.glb'), ('afloramento 7cfd1e21', TV1 + '000-064/7cfd1e2118c54a5da3dcb0e324eefec8_1024.glb'),
   ('lava2 6a9917c1', TV1 + '000-062/6a9917c19022477384f6bcca9fe09d57_1024.glb'), ('porosa 4212b4b7', TV1 + '000-013/4212b4b751ac4d09b54af480ee602300_1024.glb'),
   ('escoria ca10712b', TV1 + '000-040/ca10712b3548412b9d57f52cd5127661_1024.glb'), ('matacao 17d7471a', TV1 + '000-053/17d7471a920e4931be5cad7c9c5f3233_1024.glb'),
   ('takapuna 381a2ce6', TV1 + '000-057/381a2ce68c7240c9b5a996d00cd2cfd3_1024.glb'), ('pahoehoe c637fee7', TV1 + '000-072/c637fee756af4ad093b44e83741c40c1_1024.glb'),
   ('seixo 72a33024', TV1 + '000-063/72a33024835845e38e6d22fe9e03547a_1024.glb'), ('campo 923fcade', TV1 + '000-029/923fcaded6f646b09a7abb935bc82893_1024.glb')],
 'rochas_ph': [(n, 'ph:' + n) for n in ('coast_rocks_01', 'coast_rocks_02', 'coast_rocks_03', 'coast_rocks_05', 'coast_land_rocks_02', 'coast_land_rocks_03', 'coast_land_rocks_04', 'sand_rocks_small_01', 'boulder_01', 'rock_07', 'rock_09', 'moon_rock_01', 'moon_rock_05')],
 'algas': [('kelp_na_areia c9b5ef07', 'acervo:c9b5ef07'), ('monte 4c7e247f', 'acervo:4c7e247f'), ('tapete ed57fa7a', 'acervo:ed57fa7a'), ('kelp_seco 748c4f5f', 'acervo:748c4f5f'), ('fios 7dd0dad1', 'acervo:7dd0dad1')],
 'plantas': [(n, 'ph:' + n) for n in ('crystalline_iceplant', 'wild_rooibos_bush', 'searsia_lucida', 'shrub_02', 'shrub_04', 'leipoldtia_schultzei', 'didelta_spinosa', 'grass_medium_02', 'grass_bermuda_01', 'dry_branches_medium_01', 'dead_quiver_branch_01', 'bark_debris_01')],
 'conchas': [('lambis', 'ph:lambis_shell')] + [(n, 'acervo:si_' + i) for n, i in (('craca_cacho', '660dea65'), ('craca', 'dab07af4'), ('craca_clara', '693a86cf'), ('mexilhao_craca', 'f87e3c52'), ('cacos', 'a31855b6'), ('leque', 'eec586cd'), ('vieira', '5dbe459a'), ('torcida', '2bc117dd'), ('ostra', '9fee6d66'), ('caramujo_esp', '86d47c75'), ('caramujo_alto', '2c285b92'), ('caurim', '002a4762'), ('coral_osso', '585af949'), ('coral_graveto', 'f5420444'))],
}
def importa(link):
    antes = set(bpy.data.objects)
    if link.startswith('ph:'): f = ph(link[3:])
    elif link.startswith('acervo:'):
        k = link[7:]; L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'acervo.json'))); x = next(a for a in L if a['id'].startswith(k))
        f = baixa(x.get('link_leve') or x['link_download'], k + '/m.glb')
    else: f = baixa(link, link.split('/')[-1])
    bpy.ops.import_scene.gltf(filepath=f); N = [o for o in bpy.data.objects if o not in antes]; return [o for o in N if o.type == 'MESH'], N
if A[0] == 'ceus':
    nomes = 'syferfontein_18d_clear_puresky syferfontein_6d_clear_puresky kloofendal_43d_clear_puresky kloofendal_28d_misty_puresky kloofendal_38d_partly_cloudy_puresky qwantani_late_afternoon_puresky qwantani_afternoon_puresky qwantani_mid_morning_puresky qwantani_morning_puresky qwantani_puresky lonely_road_afternoon_puresky drakensberg_solitary_mountain_puresky autumn_field_puresky rustig_koppie_puresky mpumalanga_veld_puresky quarry_01_puresky table_mountain_1_puresky table_mountain_2_puresky rocky_ridge_puresky pizzo_pernice_puresky noordhoek_sunset alkantstrand_sunset simons_town_rocks salt_rock_beach_sunrise'.split()
    rel = []
    for n in nomes:
        try: f = baixa(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/1k/{n}_1k.exr', n + '.exr')
        except Exception as e: print('FALTA', n, e); continue
        im = bpy.data.images.load(f); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)[::-1, :, :3]  # linha 0 = zenite
        el = np.pi / 2 - (np.arange(h) + .5) / h * np.pi; dw = np.cos(el) * (np.pi / h) * (2 * np.pi / w); L = p @ np.array([.2126, .7152, .0722])
        y, x = np.unravel_index(np.argmax(L), L.shape); cima = el > 0; cosi = (dw * np.maximum(np.sin(el), 0))[:, None, None]
        corte = 12.0; fora = np.maximum(p - corte, 0) * (L[:, :, None] > corte); E_sol = (fora * cosi).sum((0, 1)); E_ceu = ((p - fora) * cosi).sum((0, 1))
        hor = p[(el > 0) & (el < math.radians(3))].reshape(-1, 3).mean(0); zen = p[el > math.radians(70)].reshape(-1, 3).mean(0)
        az = (x + .5) / w * 360; alt = math.degrees(el[y]); e = lambda v: [round(float(a), 2) for a in v]
        print(f'{n:40s} sol alt {alt:5.1f} coluna {az:5.1f} max {L.max():9.0f} | E sol {e(E_sol)} E ceu {e(E_ceu)} razao {float(E_sol.sum()/E_ceu.sum()):.2f} | horizonte {e(hor)} zenite {e(zen)}')
        g = float(.5 / np.median(L[cima])); q = np.clip((p * g), 0, 1); q = np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055); q = np.roll(q, w // 2 - x, 1)[: int(h * .62)]
        rel.append((n, alt, (q * 255).astype(np.uint8)))
    np.savez_compressed(SOLTAS + '/ceus.npz', nomes=[r[0] for r in rel], alt=[r[1] for r in rel], img=np.stack([r[2] for r in rel]))
else:
    c = bpy.context.scene; r = c.render; r.engine = 'CYCLES'; c.cycles.device = 'CPU'; c.cycles.samples = 16; c.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 560, 400
    c.view_settings.view_transform = 'AgX'; c.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    w = bpy.data.worlds.new('w'); c.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .62, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); s.data.energy = 4; s.data.angle = .01; s.rotation_euler = (math.radians(58), 0, math.radians(-50)); c.collection.objects.link(s)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 50; c.collection.objects.link(cam); c.camera = cam; cam.data.clip_end = 1e4
    for nome, link in GRUPOS[A[1]]:
        t0 = time.time()
        try: M, N = importa(link)
        except Exception as e: print('FALHOU', nome, str(e)[:200]); continue
        bpy.context.view_layer.update(); P = np.array([(o.matrix_world @ Vector(b))[:] for o in M for b in o.bound_box]); lo, hi = P.min(0), P.max(0); ct = Vector((lo + hi) / 2); tam = float(max(hi - lo)); tri = sum(len(p.vertices) - 2 for o in M for p in o.data.polygons)
        mats = {m.name: [(n.image.name, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image] for o in M for m in o.data.materials if m and m.use_nodes}
        print(f'{nome:28s} dims {[round(float(v),3) for v in hi-lo]} tri {tri} pecas {len(M)} baixa {time.time()-t0:.0f}s', str(mats)[:300])
        for k, (az, al) in enumerate(((35, 22), (215, 22), (0, 80))):
            d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(al)), -math.cos(math.radians(az)) * math.cos(math.radians(al)), math.sin(math.radians(al)))); cam.location = ct + d * tam * 1.75; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = tam * .01
            r.filepath = f'{SOLTAS}/{nome.replace(" ","_")}_{k}.jpg'; bpy.ops.render.render(write_still=True)
        for o in N:
            try: bpy.data.objects.remove(o)
            except ReferenceError: pass
        bpy.ops.outliner.orphans_purge(do_recursive=True)
