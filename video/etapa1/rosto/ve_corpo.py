"""ve_corpo.py: o corpo_base_v0 sem o pedaço que o rosto substitui, para as olhadas e provas."""
import bpy, os
import numpy as np
PH, SAIDA = os.environ.get('PH', '.'), os.environ.get('SAIDA', '.')
def onde(n): return f'{SAIDA}/{n}' if os.path.exists(f'{SAIDA}/{n}') else f'{PH}/{n}'
def corpo(ver):
    import bmesh
    with bpy.data.libraries.load(f'{PH}/corpo_base_v0.blend') as (a, b): b.objects = ['krav_base']
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data; fora = np.load(onde(f'rosto_recorte_{ver}.npz'))['apaga'].astype(bool); pelo = np.zeros(len(me.polygons), np.int32); me.attributes['pelo'].data.foreach_get('value', pelo); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(fora | (pelo != 0))], context='FACES'); bm.to_mesh(me); bm.free(); me.attributes.remove(me.attributes['pelo']); return o
