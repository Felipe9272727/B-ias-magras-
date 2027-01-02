"""Veste o corpo em peças: abre corpo_krav_vN.blend, prepara a pele em cada peso (perto, medio, multidao) e guarda pele_krav_vN.blend no mesmo formato, para krav.carrega ler igual.
    blender -b -P veste.py -- <entrada.blend> <esqueleto.json> <saida.blend>"""
import bpy, sys, os, json, time
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pele, bruto as B
ent, jes, sai = sys.argv[sys.argv.index('--') + 1:][:3]; PESO = os.environ.get('PESOS', 'perto').split(','); esq = json.load(open(jes)); PH = os.environ['PH']
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(ent) as (de, pa): pa.objects = [o for o in de.objects if o.startswith('krav:')]; pa.meshes = [m for m in de.meshes if m.split('@')[-1] in PESO]
OB = {pele.nome_de(o): o for o in pa.objects if o}; pesos = sorted({m.name.split('@')[1] for m in pa.meshes if m and '@' in m.name}); print('PEÇAS', len(OB), 'pesos', pesos)
for o in OB.values(): bpy.context.scene.collection.objects.link(o); o.parent = None; p = esq['pecas'].get(pele.nome_de(o)) or {}; o.matrix_world = Matrix.Translation(p.get('pivo') or esq['pecas'].get(nome_pai := pele.nome_de(o).replace('dobra_', ''), {}).get('pivo', (0, 0, 0)))
for w in pesos:
    t = time.time()
    for n, o in OB.items():
        m = bpy.data.meshes.get(f'{n}@{w}'); o.hide_render = m is None
        if m: o.data = m
    bpy.context.view_layer.update(); P = {n: o for n, o in OB.items() if not o.hide_render}
    pele.prepara(P, None, pele.pontas_do_esqueleto(esq), cima=B.gira((0, .45, .89)), palma=B.PALMA, juntas=pele.juntas_do_esqueleto(esq))
    fora = pele.krav_casca(P, 0, areia=0., cerda=None, grao_solto=False); print('PESO', w, 'pronto em', round(time.time() - t, 1), 's', sum(len(o.data.polygons) for o in P.values()), 'faces', flush=True)
if os.environ.get('FOTO', '1') == '1': t = time.time(); pele.assa(P); print('ASSADO em', round(time.time() - t, 1), 's', flush=True)
for m in bpy.data.meshes: m.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=sai, compress=True); print('SALVO', sai, os.path.getsize(sai) // 1024, 'KB')
