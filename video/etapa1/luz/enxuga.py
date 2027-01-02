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
