"""enxuga.py: a cena só com o que a câmera do plano enxerga, no detalhe que ela enxerga. Serve para caber na máquina do Colab (12,9 GB, sem troca).
Peça longe da vista sai (com folga de três vezes o tamanho dela, para a sombra continuar entrando no quadro); malha com mais de um triângulo por pixel é reduzida;
foto que ninguém usa mais sai da memória. Nada é sorteado: mesma conta em qualquer máquina."""
import ctypes, time
import bpy
import numpy as np
from mathutils import Vector
from contas import Olho


def na_vista(pos, percurso, folga=.03):
    """grãos que aparecem em algum momento do plano, com `folga` metros de sobra em volta"""
    sim = np.zeros(len(pos), bool)
    for c in percurso: o = Olho(c); q = (pos - o.pos.astype(np.float32)) @ o.R.astype(np.float32); d = -q[:, 2]; sim |= (d > -folga) & (np.abs(q[:, 0]) < o.tx * np.maximum(d, 0) + folga) & (np.abs(q[:, 1]) < o.ty * np.maximum(d, 0) + folga)
    return sim


def _vista(o, olhos):
    """(aparece?, pixels que a caixa da peça ocupa no momento em que fica maior)"""
    P = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); m = P.mean(0); raio = float(np.linalg.norm(P - m, axis=1).max()); sim, px = raio > 60, 0.
    for e in olhos:
        q = (m - e.pos) @ e.R; d = -q[2]; fx, fy = ((abs(q[i]) - t * max(d, 0)) / (1 + t * t) ** .5 for i, t in ((0, e.tx), (1, e.ty)))
        if d < -raio or max(fx, fy) > 3 * raio + .05: continue
        sim = True; x, y, z = e.tela(P)
        if z.min() < .02: px = max(px, e.W * e.H); continue
        x, y = np.clip(x, 0, e.W), np.clip(y, 0, e.H); px = max(px, float(np.ptp(x) * np.ptp(y)))
    return sim, px


def enxuga(cena, percurso, fica=(), W=1920, H=1080, lado_foto=2048):
    """fica: malhas que mudam a cada quadro (mar, lâmina, areia). Só para processo de um plano só: o que sai não volta"""
    t0 = time.time(); olhos = [Olho(c, W, H) for c in percurso]; bpy.context.view_layer.update(); tam = {}; saiu = faces = 0; usos = {}
    for o in [o for o in cena.objects if o.type == 'MESH' and not o.hide_render and not o.children and not o.parent and o.data not in fica and not o.modifiers and tuple(o.users_collection) == (cena.collection,) and not o.name.startswith(('krav', 'chao', 'grao', 'areia', 'provisao'))]:
        sim, px = _vista(o, olhos)
        if not sim: saiu += 1; bpy.data.objects.remove(o); continue
        tam[o.data.name] = max(tam.get(o.data.name, 0), px); usos.setdefault(o.data.name, []).append(o)
    for nome, px in tam.items():
        me = bpy.data.meshes[nome]; n, quer = len(me.polygons), max(px, 400)
        if n < 1.6 * quer or n < 4000: continue
        o = bpy.data.objects.new('_reduz', me); cena.collection.objects.link(o); m = o.modifiers.new('reduz', 'DECIMATE'); m.ratio = quer / n; g = bpy.context.evaluated_depsgraph_get(); novo = bpy.data.meshes.new_from_object(o.evaluated_get(g), preserve_all_data_layers=True, depsgraph=g); bpy.data.objects.remove(o)
        for u in usos[nome]: u.data = novo
        faces += n - len(novo.polygons)
    soltas = [o for o in bpy.data.objects if o.type == 'MESH' and not o.users_collection and not o.parent and not o.children]; tintas = {m for o in soltas for m in o.data.materials if m}; n_soltas = len(soltas); [bpy.data.objects.remove(o) for o in soltas]                # as peças-modelo da praia: as cópias já estão no lugar
    [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if m.users == 0 and m not in fica]; [bpy.data.materials.remove(m) for m in tintas if m.users == 0]; [bpy.data.images.remove(i) for i in list(bpy.data.images) if i.users == 0 and i.size[0] >= 1024]; k = 0          # nunca a faxina geral: a praia guarda tintas que ainda usa
    for i in bpy.data.images:
        if i.size[0] and not i.is_float and not i.name.startswith('krav') and max(i.size) > lado_foto: f = lado_foto / max(i.size); i.scale(max(int(i.size[0] * f), 1), max(int(i.size[1] * f), 1)); k += 1
    try: ctypes.CDLL('libc.so.6').malloc_trim(0)
    except Exception: pass
    print('ENXUGA %d peças fora da vista, %d peças-modelo, %d mil triângulos a menos, %d fotos reduzidas; ficam %d mil triângulos e %.2f GB de foto; %.1f s' % (saiu, n_soltas, faces // 1000, k, sum(len(m.polygons) for m in bpy.data.meshes) // 1000, sum(i.size[0] * i.size[1] * (16 if i.is_float else 4) for i in bpy.data.images) / 2 ** 30, time.time() - t0), flush=True)
    print('MAIORES', sorted(((len(m.polygons) // 1000, m.users, m.name) for m in bpy.data.meshes), reverse=True)[:12], flush=True)


def recorta(nome, percurso, W=1920, H=1080, sobra=1.12, volta=6., miolo=(0., .05)):
    """malha grande e parada (areia, serra): saem as faces que nenhum instante do plano enxerga. Fica tudo a menos de `volta` metros do bicho (sombra e luz que bate no chão e volta) e uma sobra em volta do quadro"""
    o = bpy.data.objects.get(nome)
    if not o or o.hide_render or not len(o.data.polygons): return
    a = o.data; nv, nf = len(a.vertices), len(a.polygons); k = len(a.loops) // nf
    if len(a.loops) != nf * k or k not in (3, 4): print('RECORTA', nome, 'não é grade, fica inteira', flush=True); return
    P = np.empty(nv * 3, np.float32); a.vertices.foreach_get('co', P); P = P.reshape(-1, 3); M = np.array(o.matrix_world); G = P @ M[:3, :3].T.astype(np.float32) + M[:3, 3].astype(np.float32); ve = np.hypot(G[:, 0] - miolo[0], G[:, 1] - miolo[1]) < volta
    for c in percurso:
        e = Olho(c, W, H); q = (G - e.pos.astype(np.float32)) @ e.R.astype(np.float32); d = -q[:, 2]; ve |= (d > 0) & (np.abs(q[:, 0]) < e.tx * sobra * d + .3) & (np.abs(q[:, 1]) < e.ty * sobra * d + .3)
    L = np.empty(nf * k, np.int32); a.loops.foreach_get('vertex_index', L); L = L.reshape(-1, k); f = ve[L].any(1)
    if f.mean() > .9: print('RECORTA %s: quase tudo aparece, fica inteira' % nome, flush=True); return
    usa = np.zeros(nv, bool); usa[L[f].ravel()] = True; novo = np.cumsum(usa, dtype=np.int32) - 1; L2 = novo[L[f]]; b = bpy.data.meshes.new(nome + '_recorte'); b.vertices.add(int(usa.sum())); b.vertices.foreach_set('co', P[usa].ravel()); b.loops.add(L2.size); b.loops.foreach_set('vertex_index', L2.ravel()); b.polygons.add(len(L2)); b.polygons.foreach_set('loop_start', np.arange(0, L2.size, k, dtype=np.int32)); b.update(calc_edges=True)
    liso = np.empty(nf, bool); a.polygons.foreach_get('use_smooth', liso); b.polygons.foreach_set('use_smooth', liso[f])
    if len(a.materials) > 1: m = np.empty(nf, np.int32); a.polygons.foreach_get('material_index', m); b.polygons.foreach_set('material_index', m[f])
    for m in a.materials: b.materials.append(m)
    for t in a.attributes:
        if t.domain != 'POINT' or t.name == 'position' or t.name.startswith('.'): continue
        campo, n, tipo = {'FLOAT': ('value', 1, np.float32), 'INT': ('value', 1, np.int32), 'BOOLEAN': ('value', 1, bool), 'FLOAT_VECTOR': ('vector', 3, np.float32), 'FLOAT_COLOR': ('color', 4, np.float32), 'FLOAT2': ('vector', 2, np.float32)}.get(t.data_type, (None, 0, None))
        if not campo: print('RECORTA', nome, 'perdeu o dado', t.name, t.data_type, flush=True); continue
        v = np.empty(nv * n, tipo); t.data.foreach_get(campo, v); b.attributes.new(t.name, t.data_type, 'POINT').data.foreach_set(campo, v.reshape(nv, n)[usa].ravel())
    o.data = b; b.update()
    if a.users == 0: bpy.data.meshes.remove(a)
    print('RECORTA %s: %d mil faces -> %d mil' % (nome, nf // 1000, len(L2) // 1000), flush=True)
