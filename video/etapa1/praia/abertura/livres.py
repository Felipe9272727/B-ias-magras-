"""Plantas e arvores livres do Poly Haven (CC0), direto do .blend deles; ficam guardadas em $PH/ph."""
import json, os, subprocess
import numpy as np, bpy
PH = os.environ.get('PH', '.') + '/ph'


def baixa(u, f):
    f = f'{PH}/{f}'; os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): subprocess.run(['curl', '-fsSL', '--retry', '4', '-A', 'estudo-3d/1.0', '-o', f + '.p', u], check=True); os.replace(f + '.p', f)
    return f
def traz(nome, maximo=900000, res='1k', so=None):
    """malhas do modelo, uma por planta: entre as versoes de detalhe, a mais fina que nao passa de `maximo` triangulos. Base na origem, +Z para cima"""
    d = json.load(open(baixa(f'https://api.polyhaven.com/files/{nome}', f'{nome}/f.json')))['blend'][res]['blend']; f = baixa(d['url'], f'{nome}/{nome}.blend'); [baixa(v['url'], f'{nome}/{k}') for k, v in d.get('include', {}).items()]
    with bpy.data.libraries.load(f) as (de, para): para.objects = de.objects
    O = [o for o in para.objects if o and o.type == 'MESH']; G = {}
    for o in O: o.name.find('LOD') >= 0 or print('   sem LOD:', o.name, flush=True); G.setdefault(o.name.split('_LOD')[0], []).append((sum(len(p.vertices) - 2 for p in o.data.polygons), o))
    R = []
    for k in sorted(G):
        if so and k != so: continue
        L = sorted(G[k], key=lambda a: a[0]); ok = [a for a in L if a[0] <= maximo] or L[:1]; n, o = ok[-1]; me = o.data; M = o.matrix_basis.to_3x3().to_4x4(); me.transform(M); me.update(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); x, _, z = v.reshape(-1, 3).T; o.parent and print('   filho de', o.parent.name, o.parent.type, flush=True); [print('   modificador', q.type, flush=True) for q in o.modifiers]; print('LIVRE', k, [a[0] for a in L], 'uso', n, 'z %.2f a %.2f x %.2f a %.2f' % (z.min(), z.max(), x.min(), x.max()), flush=True); me.name = k; R.append((me, float(z.max())))
    return R
def na_bruma(me, ar, feitos, clareia=1.):
    """poe o ar do lugar no fim de cada material da planta"""
    from pincel import Mat, V
    for mat in me.materials:
        if not mat or mat.name in feitos or not mat.use_nodes: continue
        feitos.add(mat.name); m = Mat.de(mat); s = next((n for n in mat.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
        if s and s.inputs[0].links: m.poe(s.inputs[0], ar.nevoa(m, V(m, s.inputs[0].links[0].from_socket)))
