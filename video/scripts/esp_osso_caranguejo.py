#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rig procedural para o caranguejo escaneado.
Blender 4.2.3, execução em background.

blender -b -P caranguejo.py -- entrada.glb saida.glb pasta_fotos

Dependências: bpy, bmesh, mathutils, numpy e biblioteca padrão.
Não requer SciPy, complementos externos ou conexão com a internet.

Convenções
    +Z = cima
    -Y = frente
    -X = lado da pinça grande

A anatomia é inferida da superfície. As verificações geométricas
interrompem o processamento quando faltam evidências suficientes.
"""

import os

# Evita multiplicação excessiva de threads em máquinas pequenas.
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import sys
import math
import json
import heapq
import struct
import traceback
from pathlib import Path
from collections import deque
from dataclasses import dataclass, field

import bpy
import bmesh
import numpy as np

from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


# ============================================================
# CONFIGURAÇÃO
# ============================================================

FPS = 30
THREADS = 4
SAMPLES = 24

DURACOES = {
    "parado": 120,
    "anda": 30,
    "larga": 60,
    "doente": 120,
    "vira": 45,
}

PI = math.pi
TAU = 2.0 * PI
EPS = 1.0e-10

EX = np.array([1.0, 0.0, 0.0], dtype=np.float64)
EY = np.array([0.0, 1.0, 0.0], dtype=np.float64)
EZ = np.array([0.0, 0.0, 1.0], dtype=np.float64)
ZERO = np.zeros(3, dtype=np.float64)
IDENT = np.eye(3, dtype=np.float64)

# Limites expressos na largura provisória do animal.
MERGE_REL = 0.000015
MIN_LIMB_LENGTH = 0.085
MAX_COMPONENT_BRIDGE = 0.035

# O relatório inclui o máximo absoluto e o percentil solicitado.
# Esticamentos extremos isolados são registrados separadamente.
STRETCH_WARNING = 1.45
STRETCH_ABORT = 99.0  # so avisa: quem decide sao as fotos

RENDER_VIEWS = {
    "parado": (0, 40, 80),
    "anda": (0, 10, 20),
    "larga": (0, 31, 49),
    "doente": (8, 62, 103),
    "vira": (0, 22, 45),
}


# ============================================================
# UTILITÁRIOS
# ============================================================

def log(*args):
    print("[CARANGUEJO]", *args, flush=True)


def require(condition, message):
    if not bool(condition):
        raise RuntimeError(message)


def finite(a, name):
    require(
        np.isfinite(a).all(),
        f"{name} contém NaN ou infinito."
    )


def vec(a):
    return Vector(tuple(float(x) for x in a))


def arr(v):
    return np.asarray(tuple(v), dtype=np.float64)


def mat(a):
    return Matrix(tuple(tuple(float(x) for x in row) for row in a))


def norm(v):
    return float(np.linalg.norm(v))


def unit(v, fallback=None):
    v = np.asarray(v, dtype=np.float64)
    n = norm(v)
    if n < EPS:
        if fallback is None:
            raise RuntimeError("Vetor de comprimento zero na construção do rig.")
        f = np.asarray(fallback, dtype=np.float64)
        return f / max(norm(f), EPS)
    return v / n


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, float(x)))


def smooth(x):
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def smooth_np(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def mix(a, b, t):
    return (1.0 - t) * a + t * b


def fmt(v):
    return "(" + ", ".join(f"{float(x):.6f}" for x in v) + ")"


def rotation(axis, angle):
    if abs(angle) < 1.0e-12:
        return IDENT.copy()
    q = Quaternion(vec(unit(axis)), float(angle))
    return np.asarray(q.to_matrix(), dtype=np.float64)


def rx(angle):
    return rotation(EX, angle)


def ry(angle):
    return rotation(EY, angle)


def rz(angle):
    return rotation(EZ, angle)


def align(a, b):
    """Rotação mínima que conduz a até b."""
    a = unit(a)
    b = unit(b)
    c = clamp(np.dot(a, b), -1.0, 1.0)

    if c > 0.999999999:
        return IDENT.copy()

    if c < -0.999999:
        axis = np.cross(a, EZ)
        if norm(axis) < 1.0e-7:
            axis = np.cross(a, EX)
        return rotation(axis, PI)

    axis = np.cross(a, b)
    return rotation(axis, math.acos(c))


def slerp_matrix(a, b, t):
    qa = mat(a).to_quaternion()
    qb = mat(b).to_quaternion()
    if qa.dot(qb) < 0.0:
        qb.negate()
    return np.asarray(
        qa.slerp(qb, clamp(t)).to_matrix(),
        dtype=np.float64
    )


def project_perp(v, axis):
    return v - np.dot(v, axis) * axis


def orthogonal(axis, preferred):
    p = project_perp(preferred, axis)
    if norm(p) < 1.0e-7:
        p = project_perp(EZ, axis)
    if norm(p) < 1.0e-7:
        p = project_perp(EX, axis)
    if norm(p) < 1.0e-7:
        p = project_perp(EY, axis)
    return unit(p)


def mesh_coords(mesh):
    a = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", a)
    return a.reshape((-1, 3)).astype(np.float64)


def mesh_edges(mesh):
    a = np.empty(len(mesh.edges) * 2, dtype=np.int32)
    mesh.edges.foreach_get("vertices", a)
    return a.reshape((-1, 2))


def set_mesh_coords(mesh, coords):
    finite(coords, "Coordenadas da malha")
    mesh.vertices.foreach_set(
        "co",
        np.ascontiguousarray(coords, dtype=np.float32).ravel()
    )
    mesh.update()


def activate(obj):
    if bpy.context.object is not None:
        if bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def check_operator(result, name):
    require("FINISHED" in result, f"Operação {name} falhou: {result}")


def operator_properties(operator):
    return {
        p.identifier: p
        for p in operator.get_rna_type().properties
    }


def parse_args():
    require(
        "--" in sys.argv,
        "Uso: blender -b -P script.py -- entrada.glb saida.glb pasta_fotos"
    )
    args = sys.argv[sys.argv.index("--") + 1:]
    require(len(args) == 3, "São necessários exatamente três argumentos.")

    source = Path(args[0]).expanduser().resolve()
    output = Path(args[1]).expanduser().resolve()
    photos = Path(args[2]).expanduser().resolve()

    require(source.is_file(), f"Arquivo inexistente: {source}")
    require(source.suffix.lower() == ".glb", "A entrada precisa ser GLB.")
    require(output.suffix.lower() == ".glb", "A saída precisa ser GLB.")
    require(source != output, "Entrada e saída precisam ser arquivos distintos.")

    output.parent.mkdir(parents=True, exist_ok=True)
    photos.mkdir(parents=True, exist_ok=True)

    return source, output, photos


# ============================================================
# IMPORTAÇÃO, MATERIAL E SOLDAGEM
# ============================================================

def clear_scene():
    if bpy.context.object is not None:
        if bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action, do_unlink=True)


def ensure_gltf():
    try:
        bpy.ops.import_scene.gltf.get_rna_type()
        bpy.ops.export_scene.gltf.get_rna_type()
    except Exception:
        try:
            bpy.ops.preferences.addon_enable(module="io_scene_gltf2")
        except Exception as exc:
            raise RuntimeError(
                "O importador/exportador glTF incluído no Blender "
                "não está disponível."
            ) from exc

    require(
        "filepath" in operator_properties(bpy.ops.import_scene.gltf),
        "Importador glTF incompatível."
    )


def image_nodes(obj):
    result = []
    for slot in obj.material_slots:
        material = slot.material
        if not material or not material.use_nodes:
            continue
        for node in material.node_tree.nodes:
            if node.type == "TEX_IMAGE" and node.image is not None:
                result.append(node.image)
    return result


def import_and_join(source):
    clear_scene()
    ensure_gltf()

    kwargs = {"filepath": str(source)}
    props = operator_properties(bpy.ops.import_scene.gltf)

    if "merge_vertices" in props:
        kwargs["merge_vertices"] = False
    if "import_pack_images" in props:
        kwargs["import_pack_images"] = True

    check_operator(
        bpy.ops.import_scene.gltf(**kwargs),
        "importação GLB"
    )

    bpy.context.view_layer.update()

    objects = [
        obj for obj in bpy.context.scene.objects
        if obj.type == "MESH" and len(obj.data.polygons) > 0
    ]
    require(objects, "O GLB não possui malhas trianguladas utilizáveis.")

    log("Malhas importadas:")
    for obj in objects:
        log(
            f"  {obj.name}: {len(obj.data.vertices)} vértices, "
            f"{len(obj.data.polygons)} faces"
        )

    # Capturar todas as matrizes antes de desfazer a hierarquia.
    world_matrices = {obj.name: obj.matrix_world.copy() for obj in objects}

    for obj in objects:
        require(
            not any(mod.type == "ARMATURE" for mod in obj.modifiers),
            f"{obj.name} possui skin anterior. Esperava-se um escaneamento estático."
        )
        require(
            obj.data.shape_keys is None,
            f"{obj.name} possui shape keys incompatíveis com a soldagem."
        )

        if obj.data.users > 1:
            obj.data = obj.data.copy()

        matrix = world_matrices[obj.name]
        obj.parent = None
        obj.animation_data_clear()
        obj.data.transform(matrix)

        if matrix.to_3x3().determinant() < 0.0:
            obj.data.flip_normals()

        obj.matrix_world = Matrix.Identity(4)
        obj.data.update()

    objects.sort(key=lambda x: len(x.data.polygons), reverse=True)
    active = objects[0]

    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = active

    if len(objects) > 1:
        check_operator(bpy.ops.object.join(), "união das malhas")

    active.name = "Caranguejo"
    active.data.name = "Caranguejo_Malha"

    for obj in list(bpy.data.objects):
        if obj != active:
            bpy.data.objects.remove(obj, do_unlink=True)

    for group in list(active.vertex_groups):
        active.vertex_groups.remove(group)

    mesh = active.data
    require(len(mesh.uv_layers) > 0, "A malha importada não possui UV.")
    require(image_nodes(active), "Nenhuma imagem de textura foi encontrada.")

    points = mesh_coords(mesh)
    finite(points, "Malha importada")
    size = np.ptp(points, axis=0)

    log("Caixa importada:", fmt(points.min(axis=0)), fmt(points.max(axis=0)))

    require(
        4.5 < size[0] < 8.0,
        "A largura importada não corresponde ao escaneamento descrito. "
        "Verifique a escala e a orientação do arquivo."
    )

    before = len(mesh.vertices)
    uv_names = [layer.name for layer in mesh.uv_layers]

    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)

        # BMesh сохраня os dados UV por loop, incluindo descontinuidades
        # entre os dois lados de uma costura.
        bmesh.ops.remove_doubles(
            bm,
            verts=list(bm.verts),
            dist=float(size[0] * MERGE_REL)
        )

        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")

        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()

    mesh.update()

    require(
        all(mesh.uv_layers.get(name) is not None for name in uv_names),
        "Uma camada UV foi perdida durante a soldagem."
    )
    require(
        len(mesh.uv_layers.active.data) == len(mesh.loops),
        "Quantidade de UVs por canto incompatível."
    )

    log(
        f"Soldagem: {before} -> {len(mesh.vertices)} vértices. "
        f"Tolerância {size[0] * MERGE_REL:.8f}"
    )

    return active


# ============================================================
# CONECTIVIDADE E CUBO DE CALIBRAÇÃO
# ============================================================

def components(n, edges):
    parent = np.arange(n, dtype=np.int32)
    rank = np.zeros(n, dtype=np.int8)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = int(parent[a])
        return a

    def union(a, b):
        a = find(a)
        b = find(b)
        if a == b:
            return
        if rank[a] < rank[b]:
            a, b = b, a
        parent[b] = a
        if rank[a] == rank[b]:
            rank[a] += 1

    for a, b in edges:
        union(int(a), int(b))

    roots = np.fromiter(
        (find(i) for i in range(n)),
        dtype=np.int32,
        count=n
    )

    unique, inverse, counts = np.unique(
        roots, return_inverse=True, return_counts=True
    )
    order = np.argsort(-counts)
    result = [np.flatnonzero(inverse == k) for k in order]

    return result


def remove_calibration(obj):
    mesh = obj.data
    points = mesh_coords(mesh)
    edges = mesh_edges(mesh)
    comps = components(len(points), edges)

    require(
        len(comps) >= 2,
        "O cubo de calibração não está separado topologicamente. "
        "Remoção automática cancelada para proteger o animal."
    )

    main = comps[0]
    main_points = points[main]
    main_max_x = float(main_points[:, 0].max())
    main_width = float(np.ptp(main_points[:, 0]))

    log(f"Componentes antes da remoção: {len(comps)}")
    for i, ids in enumerate(comps[:25]):
        p = points[ids]
        log(
            f"  componente {i}: {len(ids)} vértices, "
            f"mínimo {fmt(p.min(axis=0))}, máximo {fmt(p.max(axis=0))}"
        )

    require(
        main_max_x < 2.95 and main_width > 2.5,
        "A componente principal ocupa a região do cubo ou possui "
        "dimensão inesperada. Não é seguro recortar."
    )

    remove = []
    threshold = max(2.55, main_max_x + 0.035 * main_width)

    for ids in comps[1:]:
        p = points[ids]
        lo = p.min(axis=0)
        hi = p.max(axis=0)

        if (
            lo[0] > threshold
            and hi[0] <= 4.10
            and np.max(hi - lo) < 1.65
        ):
            remove.append(ids)

    require(
        len(remove) > 0,
        "Nenhuma componente isolada foi encontrada na posição "
        "esperada do cubo de calibração."
    )

    ids = np.concatenate(remove)
    p = points[ids]

    require(
        float(p[:, 0].min()) > main_max_x,
        "A região selecionada para remoção invade a caixa do animal."
    )

    log(
        f"Removendo {len(remove)} componentes de calibração, "
        f"{len(ids)} vértices, caixa {fmt(p.min(axis=0))} a {fmt(p.max(axis=0))}"
    )

    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        verts = [bm.verts[int(i)] for i in ids]
        bmesh.ops.delete(bm, geom=verts, context="VERTS")
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()

    mesh.update()
    points = mesh_coords(mesh)
    comps = components(len(points), mesh_edges(mesh))

    require(
        float(points[:, 0].max()) < 2.98,
        "Restaram vértices na região do cubo. Inspecione as componentes."
    )
    require(
        len(comps[0]) >= 0.80 * len(points),
        "A componente principal contém menos de 80% da superfície. "
        "A malha está fragmentada demais para a inferência anatômica."
    )
    require(
        len(mesh.polygons) > 20000,
        "A remoção do cubo deixou poucas faces para o escaneamento esperado."
    )

    # Eliminar slots realmente não utilizados sem reconstruir materiais.
    activate(obj)
    if bpy.ops.object.material_slot_remove_unused.poll():
        bpy.ops.object.material_slot_remove_unused()

    require(image_nodes(obj), "A textura do animal foi perdida.")
    for image in set(image_nodes(obj)):
        require(
            image.size[0] > 0 and image.size[1] > 0,
            f"Imagem de textura inválida: {image.name}"
        )
        log(f"Textura mantida: {image.name}, {tuple(image.size)}")

    log(
        f"Malha limpa: {len(points)} vértices, "
        f"{len(mesh.polygons)} faces, {len(comps)} componentes conexas."
    )

    return comps


# ============================================================
# GRAFO DE SUPERFÍCIE
# ============================================================

class SurfaceGraph:

    def __init__(self, points, edges, comps):
        self.p = points
        self.n = len(points)
        self.edges = edges
        self.adj = [[] for _ in range(self.n)]

        lengths = np.linalg.norm(
            points[edges[:, 1]] - points[edges[:, 0]], axis=1
        )

        require(
            np.isfinite(lengths).all() and np.all(lengths > 0.0),
            "Existem arestas degeneradas depois da soldagem."
        )

        self.median_edge = float(np.median(lengths))

        for (a, b), length in zip(edges, lengths):
            a, b = int(a), int(b)
            length = float(length)
            self.adj[a].append((b, length))
            self.adj[b].append((a, length))

        self.main_mask = np.zeros(self.n, dtype=bool)
        self.main_mask[comps[0]] = True

        # Pontes existem somente no grafo de análise.
        # Nenhuma face ou aresta artificial é adicionada à malha.
        if len(comps) > 1:
            tree = KDTree(len(comps[0]))
            for i in comps[0]:
                tree.insert(vec(points[i]), int(i))
            tree.balance()

            for number, ids in enumerate(comps[1:], 1):
                best = (float("inf"), None, None)

                for i in ids:
                    _, j, d = tree.find(vec(points[i]))
                    if d < best[0]:
                        best = (float(d), int(i), int(j))

                d, a, b = best
                require(
                    d < MAX_COMPONENT_BRIDGE,
                    f"Componente {number} separada por {d:.5f} larguras. "
                    "Pode ser parte do animal ou outro objeto. "
                    "Não é seguro atribuir pesos automaticamente."
                )

                cost = max(d, self.median_edge * 0.5)
                self.adj[a].append((b, cost))
                self.adj[b].append((a, cost))

                log(
                    f"Ponte virtual da componente {number}: "
                    f"{a} -> {b}, distância {d:.6f}"
                )

    def dijkstra(self, sources, allowed=None, predecessor=False,
                 max_dist=float("inf")):
        d = np.full(self.n, np.inf, dtype=np.float64)
        prev = np.full(self.n, -1, dtype=np.int32) if predecessor else None

        heap = []
        for i in sources:
            i = int(i)
            if allowed is not None and not allowed[i]:
                continue
            if d[i] != 0.0:
                d[i] = 0.0
                heap.append((0.0, i))

        require(heap, "Busca geodésica sem vértices de origem.")
        heapq.heapify(heap)

        while heap:
            du, u = heapq.heappop(heap)
            if du > d[u]:
                continue
            if du > max_dist:
                break

            for v, w in self.adj[u]:
                if allowed is not None and not allowed[v]:
                    continue

                nd = du + w
                if nd < d[v] and nd <= max_dist:
                    d[v] = nd
                    if predecessor:
                        prev[v] = u
                    heapq.heappush(heap, (nd, v))

        if predecessor:
            return d, prev
        return d

    def path(self, end, prev):
        result = []
        i = int(end)
        while i >= 0:
            result.append(i)
            require(
                len(result) <= self.n,
                "Ciclo inesperado no caminho geodésico."
            )
            i = int(prev[i])
        result.reverse()
        return np.asarray(result, dtype=np.int32)

    def flood(self, seed, allowed):
        seed = int(seed)
        if not allowed[seed]:
            return np.empty(0, dtype=np.int32)

        seen = {seed}
        queue = deque([seed])

        while queue:
            u = queue.popleft()
            for v, _ in self.adj[u]:
                if allowed[v] and v not in seen:
                    seen.add(v)
                    queue.append(v)

        return np.fromiter(seen, dtype=np.int32)

    def local_maxima(self, values):
        result = np.ones(self.n, dtype=bool)
        a = self.edges[:, 0]
        b = self.edges[:, 1]
        np.logical_and.at(result, a, values[a] >= values[b] - 1.0e-9)
        np.logical_and.at(result, b, values[b] >= values[a] - 1.0e-9)
        return result


# ============================================================
# LOCALIZAÇÃO DO CORPO
# ============================================================

def make_bvh(mesh, points):
    mesh.calc_loop_triangles()
    triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
    require(triangles, "A malha não possui triângulos para análise BVH.")

    return BVHTree.FromPolygons(
        [tuple(float(x) for x in p) for p in points],
        triangles,
        all_triangles=True,
        epsilon=0.0
    )


def ray_hit(tree, origin, direction, distance=3.0):
    hit, normal, index, dist = tree.ray_cast(
        vec(origin), vec(unit(direction)), float(distance)
    )
    if hit is None:
        return None
    return arr(hit), float(dist)


def estimate_body(mesh, p, graph):
    """
    Procura uma região interna espessa próxima do centro transversal.

    A distância à superfície é medida em coordenadas anisotrópicas
    para favorecer a carapaça achatada, em vez de uma pinça grossa.
    """
    factor = np.array([1.0, 1.20, 1.75])
    scaled = p * factor
    tree = make_bvh(mesh, scaled)
    regular = make_bvh(mesh, p)

    lo = scaled.min(axis=0)
    hi = scaled.max(axis=0)
    middle_x = (lo[0] + hi[0]) * 0.5

    best_score = -1.0
    best = None

    xs = np.linspace(middle_x - 0.105, middle_x + 0.105, 19)
    ys = np.linspace(lo[1], hi[1], 49)

    for x in xs:
        for y in ys:
            origin = np.array([x, y, lo[2] - 0.05])
            intersections = []

            for _ in range(32):
                result = ray_hit(tree, origin, EZ, 4.0)
                if result is None:
                    break

                hit, _ = result
                intersections.append(float(hit[2]))
                origin = hit + EZ * 0.000015

                if origin[2] > hi[2] + 0.01:
                    break

            if len(intersections) < 2:
                continue

            for k in range(0, len(intersections) - 1, 2):
                z0 = intersections[k]
                z1 = intersections[k + 1]

                if z1 - z0 < 0.055:
                    continue

                for f in (0.34, 0.50, 0.66):
                    candidate = np.array([x, y, mix(z0, z1, f)])
                    hit, normal, index, distance = tree.find_nearest(
                        vec(candidate)
                    )
                    if hit is None:
                        continue

                    score = (
                        float(distance)
                        - 0.15 * abs(x - middle_x)
                    )

                    if score > best_score:
                        best_score = score
                        best = candidate / factor

    require(
        best is not None and best_score > 0.040,
        "Não foi possível localizar um volume interno confiável "
        "para a carapaça."
    )

    center = best.copy()
    radii = np.zeros(3)

    # Refinamento limitado para não seguir o volume de um apêndice.
    for iteration in range(2):
        correction = np.zeros(3)
        for axis in range(3):
            directions = [EX, EY, EZ]
            axis_vector = directions[axis]
            others = [directions[i] for i in range(3) if i != axis]

            pos = []
            neg = []

            for a in (-0.018, 0.0, 0.018):
                for b in (-0.018, 0.0, 0.018):
                    origin = center + others[0] * a + others[1] * b
                    h1 = ray_hit(regular, origin, axis_vector)
                    h2 = ray_hit(regular, origin, -axis_vector)
                    if h1 is not None and h2 is not None:
                        pos.append(h1[1])
                        neg.append(h2[1])

            require(
                len(pos) >= 3,
                f"Não foi possível medir a carapaça no eixo {axis}."
            )

            a = float(np.median(pos))
            b = float(np.median(neg))
            radii[axis] = (a + b) * 0.5
            correction[axis] = np.clip((a - b) * 0.5, -0.018, 0.018)

        if iteration == 0:
            center += 0.70 * correction

    require(
        0.080 < radii[0] < 0.310
        and 0.040 < radii[1] < 0.280
        and 0.025 < radii[2] < 0.200,
        f"Dimensões de carapaça improváveis: {fmt(radii)}"
    )

    log("Centro corporal provisório:", fmt(center))
    log("Semieixos estimados:", fmt(radii))

    relative = p - center
    ell = np.linalg.norm(relative / radii, axis=1)

    # O primeiro encontro do raio com a casca deve ocorrer perto
    # do vértice candidato. Isso evita incluir uma pata que passa
    # sob a carapaça dentro de sua projeção elipsoidal.
    candidates = np.flatnonzero(
        (ell < 1.16) & graph.main_mask
    )

    visible = np.zeros(len(p), dtype=bool)
    tolerance = max(0.008, 2.0 * graph.median_edge)

    for i in candidates:
        diff = relative[i]
        d = norm(diff)
        if d < EPS:
            continue
        result = ray_hit(regular, center, diff, d + tolerance)
        if result is not None:
            visible[i] = abs(result[1] - d) <= tolerance

    core = visible & (ell < 1.095)

    require(
        np.count_nonzero(core) >= 100,
        "A região central visível da carapaça é insuficiente."
    )
    require(
        np.count_nonzero(core) < 0.75 * len(p),
        "A seleção do corpo absorveu uma proporção excessiva dos membros."
    )

    return center, radii, core, visible


# ============================================================
# IDENTIFICAÇÃO DOS APÊNDICES
# ============================================================

@dataclass
class Limb:
    kind: str
    side: int
    tip: int
    distal_distance: np.ndarray
    name: str = ""
    index: int = 0
    path: np.ndarray = None
    roots: np.ndarray = None
    distance: np.ndarray = None
    centerline: np.ndarray = None
    joints: np.ndarray = None
    lengths: np.ndarray = None
    seeds: np.ndarray = None
    bones: list = field(default_factory=list)
    finger: dict = None
    mask: np.ndarray = None
    tip_mask: np.ndarray = None
    hand_mask: np.ndarray = None
    contact_ids: np.ndarray = None
    preferred_foot: np.ndarray = None
    group: int = 0
    toe_pad: float = 0.0
    support_error: float = 0.0


def choose_extremities(graph, p, radii, core):
    d, prev = graph.dijkstra(
        np.flatnonzero(core), predecessor=True
    )
    finite(d, "Distâncias à carapaça")

    is_peak = graph.local_maxima(d)
    limbs = []

    # Os escores e limites espaciais são específicos deste exemplar.
    for side in (-1, 1):
        sx = side * p[:, 0]
        y = p[:, 1]
        z = p[:, 2]

        side_mask = (
            (sx > max(0.045, 0.43 * radii[0]))
            & graph.main_mask
            & (~core)
        )

        claw_mask = (
            side_mask
            & (z > -0.12 * radii[2])
            & (y < 0.65 * radii[1])
            & (d > 0.065)
        )

        require(
            np.count_nonzero(claw_mask) >= 20,
            f"Não foi encontrada uma pinça plausível no lado {side:+d}."
        )

        score = (
            1.20 * z
            - 0.45 * y
            + 0.23 * d
            + 0.07 * sx
        )
        claw_tip = int(np.argmax(np.where(claw_mask, score, -np.inf)))

        # Refinar em uma vizinhança geodésica, sem saltar de uma
        # extremidade da pinça para outra superfície próxima.
        local = graph.dijkstra([claw_tip], max_dist=0.065)
        refine_mask = claw_mask & np.isfinite(local)

        refined = (
            0.65 * d + 0.75 * z - 0.25 * y
        )
        claw_tip = int(
            np.argmax(np.where(refine_mask, refined, -np.inf))
        )

        claw_d = graph.dijkstra([claw_tip])
        claw = Limb("arm", side, claw_tip, claw_d)
        claw.path = graph.path(claw_tip, prev)

        require(
            d[claw_tip] > MIN_LIMB_LENGTH,
            f"Pinça {side:+d} curta demais para construir três ossos."
        )

        limbs.append(claw)

        prior = [claw]

        for leg_number in range(4):
            novelty = d.copy()

            # A parcela compartilhada dos caminhos é estimada a partir
            # das três distâncias geodésicas do triângulo de superfície.
            # A proximidade euclidiana, sozinha, não elimina um candidato.
            for other in prior:
                branch = 0.5 * (
                    d + other.distal_distance - d[other.tip]
                )
                novelty = np.minimum(novelty, np.maximum(branch, 0.0))

            valid = (
                side_mask
                & (sx > 0.55 * radii[0])
                & (z < 0.65 * radii[2])
                & (d > MIN_LIMB_LENGTH)
                & (novelty > 0.055)
                & (claw_d > 0.105)
            )

            peak_valid = valid & is_peak

            if not np.any(peak_valid):
                # Contato entre duas pontas pode substituir um máximo
                # local por uma região de distância quase constante.
                peak_valid = valid

            require(
                np.any(peak_valid),
                f"Não há evidência para a pata {leg_number + 1} "
                f"do lado {side:+d}. Possível fusão entre membros."
            )

            leg_score = (
                1.00 * novelty
                + 0.25 * d
                + 0.11 * sx
                - 0.28 * z
                - 0.90 * np.maximum(z, 0.0)
                - 0.35 * np.maximum(-y - 1.1 * radii[1], 0.0)
            )

            tip = int(
                np.argmax(np.where(peak_valid, leg_score, -np.inf))
            )

            dist = graph.dijkstra([tip])
            limb = Limb("leg", side, tip, dist)
            limb.path = graph.path(tip, prev)

            require(
                novelty[tip] >= 0.055,
                f"Ramificação insuficiente na pata {leg_number + 1} "
                f"do lado {side:+d}."
            )

            prior.append(limb)
            limbs.append(limb)

    require(len(limbs) == 10, "Não foram identificados os dez apêndices.")

    for limb in limbs:
        log(
            f"Extremidade {limb.kind} {limb.side:+d}: "
            f"{fmt(p[limb.tip])}, geodésica {d[limb.tip]:.5f}"
        )

    return limbs, d, prev


# ============================================================
# FAIXAS GEODÉSICAS E LINHAS CENTRAIS
# ============================================================

def connected_band(graph, distances, path, level, halfwidth, allowed):
    path_values = distances[path]
    anchor = int(path[np.argmin(np.abs(path_values - level))])

    mask = (
        allowed
        & np.isfinite(distances)
        & (np.abs(distances - level) <= halfwidth)
    )

    # Incluir o vértice efetivo do caminho quando a discretização
    # da superfície deixa a faixa sem ponto de referência.
    mask[anchor] = True

    return graph.flood(anchor, mask)


def smooth_line(line, passes=2):
    a = line.copy()
    for _ in range(passes):
        b = a.copy()
        b[1:-1] = (
            0.25 * a[:-2] + 0.50 * a[1:-1] + 0.25 * a[2:]
        )
        a = b
    return a


def resample_polyline(points, count):
    ds = np.linalg.norm(np.diff(points, axis=0), axis=1)
    s = np.concatenate(([0.0], np.cumsum(ds)))

    keep = np.concatenate(([True], np.diff(s) > 1.0e-8))
    points = points[keep]
    s = s[keep]

    require(len(s) >= 4 and s[-1] > 0.035, "Linha central degenerada.")

    target = np.linspace(0.0, s[-1], count)
    return np.column_stack([
        np.interp(target, s, points[:, k]) for k in range(3)
    ])


def fit_three_segments(line, kind):
    """
    Ajusta duas articulações interiores.

    O custo combina o erro de aproximação por três segmentos retos
    com a curvatura multiescala observada em cada articulação.
    """
    q = resample_polyline(line, 41)
    q = smooth_line(q, 2)
    n = len(q)

    curvature = np.zeros(n)
    for i in range(3, n - 3):
        a = unit(q[i] - q[i - 3], EX)
        b = unit(q[i + 3] - q[i], EX)
        curvature[i] = math.acos(clamp(np.dot(a, b), -1.0, 1.0))

    total = float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())

    def segment_error(i, j):
        a = q[i]
        b = q[j]
        u = b - a
        denom = float(np.dot(u, u))
        if denom < 1.0e-10:
            return 1.0e6

        points = q[i:j + 1]
        t = np.clip(((points - a) @ u) / denom, 0.0, 1.0)
        diff = points - (a + t[:, None] * u)
        return float(np.sum(diff * diff)) / max(total * total, EPS)

    best = None
    best_cost = float("inf")

    for i in range(5, 23):
        for j in range(i + 5, 36):
            lengths = (
                norm(q[i] - q[0]),
                norm(q[j] - q[i]),
                norm(q[-1] - q[j])
            )
            if min(lengths) < max(0.012, 0.065 * total):
                continue

            desired1 = 0.33 if kind == "leg" else 0.28
            desired2 = 0.67 if kind == "leg" else 0.58

            cost = (
                segment_error(0, i)
                + segment_error(i, j)
                + segment_error(j, n - 1)
                - 0.008 * (curvature[i] + curvature[j])
                + 0.020 * (
                    (i / (n - 1) - desired1) ** 2
                    + (j / (n - 1) - desired2) ** 2
                )
            )

            if cost < best_cost:
                best_cost = cost
                best = (i, j)

    require(
        best is not None,
        "Não foi possível ajustar três segmentos anatômicos à linha central."
    )

    i, j = best
    return np.vstack((q[0], q[i], q[j], q[-1]))


def extract_centerline(graph, p, limb, d_body, core):
    path = limb.path
    tip = limb.tip

    require(len(path) >= 5, "Caminho geodésico curto ou degenerado.")

    total = float(d_body[tip])
    halfwidth = max(0.006, 1.8 * graph.median_edge)

    root_level = min(0.030, 0.105 * total)

    # Restringir a faixa à vizinhança geodésica do caminho escolhido.
    excess = d_body + limb.distal_distance - total
    tolerance = 0.135 if limb.kind == "arm" else 0.078

    allowed = (
        (excess < tolerance)
        & (limb.side * p[:, 0] > -0.025)
        & (~core)
    )

    roots = connected_band(
        graph, d_body, path, root_level, halfwidth, allowed
    )

    if len(roots) < 3:
        roots = connected_band(
            graph, d_body, path, root_level,
            halfwidth * 1.8, allowed
        )

    require(
        len(roots) >= 2,
        f"Raiz anatômica insuficiente em {limb.kind} {limb.side:+d}."
    )

    # Segunda medição, agora a partir da raiz deste membro.
    # A região admissível exclui o núcleo da carapaça.
    corridor = (
        (~core)
        & (limb.side * p[:, 0] > -0.035)
        & (excess < tolerance * 1.9)
    )
    corridor[roots] = True
    corridor[path] = True

    distances, previous = graph.dijkstra(
        roots, allowed=corridor, predecessor=True
    )

    require(
        np.isfinite(distances[tip]),
        "Extremidade desconectada da raiz estimada."
    )

    path = graph.path(tip, previous)
    length = float(distances[tip])
    require(length > 0.060, "Membro muito curto depois da separação.")

    count = int(np.clip(round(length / 0.010), 15, 46))
    levels = np.linspace(0.0, length, count)
    half = max(1.55 * graph.median_edge, 0.65 * length / (count - 1))

    line = []
    seeds = []
    valid_bands = 0

    for k, level in enumerate(levels):
        index = int(path[np.argmin(np.abs(distances[path] - level))])

        radial_limit = 0.150 if limb.kind == "arm" else 0.075
        near_path = np.linalg.norm(p - p[index], axis=1) < radial_limit

        local_allowed = (
            corridor
            & near_path
            & (
                distances + limb.distal_distance
                < length + tolerance
            )
        )

        band = connected_band(
            graph, distances, path, level, half, local_allowed
        )

        if len(band) < 3:
            band = connected_band(
                graph, distances, path, level, half * 1.6, local_allowed
            )

        if len(band) >= 3:
            valid_bands += 1
            bp = p[band]
            median = np.median(bp, axis=0)
            rr = np.linalg.norm(bp - median, axis=1)

            if len(bp) > 12:
                keep = rr <= np.percentile(rr, 90.0)
                bp = bp[keep]
            center = bp.mean(axis=0)
        else:
            center = p[index].copy()

        line.append(center)

        if 0.13 * length < level < 0.98 * length:
            seeds.extend(int(i) for i in band)

    require(
        valid_bands >= max(5, int(0.38 * count)),
        f"Poucas faixas geodésicas válidas em {limb.kind} {limb.side:+d}."
    )

    line = np.asarray(line, dtype=np.float64)
    line[0] = p[roots].mean(axis=0)
    line[-1] = p[tip]

    line = smooth_line(line, 2)
    joints = fit_three_segments(line, limb.kind)

    # A extremidade anatômica é um vértice real da superfície.
    joints[-1] = p[tip]
    lengths = np.linalg.norm(np.diff(joints, axis=0), axis=1)

    require(
        np.all(lengths > 0.009),
        f"Segmento degenerado em {limb.kind} {limb.side:+d}."
    )

    seeds.extend(int(i) for i in path[len(path) // 5:])
    seeds.append(int(tip))

    limb.roots = roots
    limb.path = path
    limb.distance = distances
    limb.centerline = line
    limb.joints = joints
    limb.lengths = lengths
    limb.seeds = np.unique(np.asarray(seeds, dtype=np.int32))


def name_and_validate_limbs(limbs):
    for side in (-1, 1):
        suffix = "E" if side < 0 else "D"

        legs = [
            l for l in limbs if l.kind == "leg" and l.side == side
        ]
        arms = [
            l for l in limbs if l.kind == "arm" and l.side == side
        ]

        require(len(legs) == 4 and len(arms) == 1,
                "A distribuição lateral dos membros é inválida.")

        # A ordem das inserções corporais é mais estável do que
        # a ordem das pontas quando as patas estão cruzadas.
        legs.sort(
            key=lambda l: (
                0.65 * l.joints[0, 1] + 0.35 * l.joints[1, 1]
            )
        )

        for i, limb in enumerate(legs, 1):
            limb.index = i
            limb.name = f"pata_{suffix}_{i}"
            limb.group = (i - 1 + (1 if side > 0 else 0)) % 2
            limb.bones = [
                f"{limb.name}_coxa",
                f"{limb.name}_canela",
                f"{limb.name}_ponta",
            ]

        arm = arms[0]
        arm.name = f"pinca_{suffix}"
        arm.bones = [
            f"{arm.name}_braco",
            f"{arm.name}_antebraco",
            f"{arm.name}_mao",
        ]

        for i, first in enumerate(legs):
            for second in legs[i + 1:]:
                tip_distance = norm(first.joints[-1] - second.joints[-1])

                shared = np.intersect1d(first.seeds, second.seeds).size
                fraction = shared / max(
                    1, min(len(first.seeds), len(second.seeds))
                )

                require(
                    tip_distance > 0.014 and fraction < 0.62,
                    f"{first.name} e {second.name} parecem representar "
                    "o mesmo membro ou uma fusão sem separação segura."
                )

    for limb in limbs:
        log(
            f"{limb.name}: comprimentos "
            + ", ".join(f"{x:.5f}" for x in limb.lengths)
        )


# ============================================================
# SEPARAÇÃO GEODÉSICA DOS MEMBROS
# ============================================================

def classify_surface(graph, limbs, core, d_body):
    fields = [d_body]

    for limb in limbs:
        dist = graph.dijkstra(limb.seeds)
        fields.append(dist)

    fields = np.column_stack(fields)
    finite(fields, "Campos geodésicos de atribuição")

    # Pequeno viés a favor do corpo no entorno das inserções.
    fields[:, 0] *= 0.92
    fields[core, 0] = 0.0

    labels = np.argmin(fields, axis=1)
    labels[core] = 0

    for idx, limb in enumerate(limbs, 1):
        limb.mask = labels == idx
        count = np.count_nonzero(limb.mask)

        require(
            count >= 35,
            f"{limb.name} possui apenas {count} vértices atribuídos."
        )

        require(
            limb.mask[limb.tip],
            f"A extremidade de {limb.name} foi capturada por outro membro. "
            "Possível contato topológico."
        )

        log(f"{limb.name}: {count} vértices classificados.")

    return fields, labels


# ============================================================
# DETECÇÃO CONSERVADORA DE DEDO MÓVEL
# ============================================================

def detect_finger(graph, p, limb):
    if limb.kind != "arm":
        return

    d = limb.distance
    main_tip = limb.tip
    length = float(d[main_tip])
    allowed = limb.mask & np.isfinite(d)

    if np.count_nonzero(allowed) < 100:
        return

    best = None

    # Uma bifurcação verdadeira deve permanecer separada em mais
    # de uma seção distal, com superfície suficiente nas duas partes.
    for fraction in np.linspace(0.52, 0.82, 13):
        threshold = float(fraction * length)
        distal = allowed & (d >= threshold)

        if not distal[main_tip]:
            continue

        principal = graph.flood(main_tip, distal)
        if len(principal) < 12:
            continue

        remaining = distal.copy()
        remaining[principal] = False

        while np.any(remaining):
            seed = int(np.flatnonzero(remaining)[0])
            part = graph.flood(seed, remaining)
            remaining[part] = False

            if len(part) < 18:
                continue

            tip = int(part[np.argmax(d[part])])
            branch_length = float(d[tip] - threshold)
            main_length = float(d[main_tip] - threshold)
            separation = norm(p[tip] - p[main_tip])

            if branch_length < 0.028 or main_length < 0.028:
                continue
            if separation < 0.020 or separation > 0.175:
                continue

            base_band = part[d[part] < threshold + 0.014]
            if len(base_band) < 3:
                continue

            base = p[base_band].mean(axis=0)
            axis_vec = p[tip] - base
            finger_length = norm(axis_vec)

            if not 0.020 < finger_length < 0.145:
                continue

            # O dedo precisa estar próximo da mão, não do cotovelo.
            wrist = limb.joints[2]
            if norm(base - wrist) > 1.30 * limb.lengths[2] + 0.045:
                continue

            # Verificar persistência aumentando a cota geodésica.
            high = allowed & (d >= threshold + 0.010)
            if not high[tip] or not high[main_tip]:
                continue
            high_part = graph.flood(tip, high)

            if main_tip in high_part or len(high_part) < 8:
                continue

            # O extremo secundário deve representar uma fração
            # limitada da área da pinça.
            if len(part) > 0.48 * np.count_nonzero(limb.mask):
                continue

            score = (
                min(branch_length, main_length)
                + 0.20 * separation
                + 0.00002 * len(part)
            )

            if best is None or score > best["score"]:
                best = {
                    "score": score,
                    "base": base.copy(),
                    "tip": p[tip].copy(),
                    "tip_index": tip,
                    "ids": part.copy(),
                    "threshold": threshold,
                }

    if best is None:
        log(
            f"{limb.name}: bifurcação insegura. "
            "A pinça será movimentada como uma mão rígida."
        )
        return

    a = best["tip"] - best["base"]
    b = p[main_tip] - best["base"]
    axis = np.cross(a, b)

    if norm(axis) < 1.0e-5:
        log(f"{limb.name}: eixo do dedo indeterminado. Dedo omitido.")
        return

    axis = unit(axis)

    # O sentido positivo da abertura deve aumentar a separação.
    test = rotation(axis, 0.10) @ a
    if norm(test - b) < norm(a - b):
        axis = -axis

    best["axis"] = axis
    best["name"] = limb.name + "_dedo"
    limb.finger = best

    log(
        f"{limb.name}: dedo móvel detectado, "
        f"{len(best['ids'])} vértices, "
        f"comprimento {norm(a):.5f}."
    )


# ============================================================
# ESCALA E ORIGEM
# ============================================================

def normalize_anatomy(obj, points, limbs, radii):
    legs = [l for l in limbs if l.kind == "leg"]
    tip_x = np.array([l.joints[-1, 0] for l in legs])

    width = float(tip_x.max() - tip_x.min())

    require(
        0.50 < width < 1.25,
        f"Largura entre pontas incompatível: {width:.5f}."
    )

    scale = 1.0 / width
    p = points * scale

    for limb in limbs:
        limb.joints *= scale
        limb.centerline *= scale
        limb.lengths *= scale

        if limb.finger is not None:
            limb.finger["base"] *= scale
            limb.finger["tip"] *= scale

    radii = radii * scale

    # P está centrado no corpo. O deslocamento seguinte cria
    # as coordenadas de repouso do Blender.
    bind_height = -float(p[:, 2].min())
    center_bind = EZ * bind_height

    require(
        bind_height > 0.0 and np.isfinite(bind_height),
        "Não foi possível determinar o plano de repouso."
    )

    set_mesh_coords(obj.data, p + center_bind)
    obj.matrix_world = Matrix.Identity(4)

    measured = (
        max(l.joints[-1, 0] for l in legs)
        - min(l.joints[-1, 0] for l in legs)
    )
    require(abs(measured - 1.0) < 1.0e-7, "Erro na escala das patas.")

    log(f"Largura transversal entre pontas: {measured:.8f}")
    log("Centro corporal no repouso:", fmt(center_bind))
    log("Origem no chão:", fmt(ZERO))

    return p, radii, center_bind, scale


# ============================================================
# OSSOS
# ============================================================

def build_armature(obj, limbs, center_bind, radii):
    data = bpy.data.armatures.new("Caranguejo_Esqueleto")
    rig = bpy.data.objects.new("Caranguejo_Rig", data)
    bpy.context.scene.collection.objects.link(rig)
    rig.matrix_world = Matrix.Identity(4)
    rig.show_in_front = True

    activate(rig)
    check_operator(bpy.ops.object.mode_set(mode="EDIT"), "modo de edição")

    try:
        def add(name, head, tail, parent=None, connected=False, deform=True):
            require(
                norm(tail - head) > 0.002,
                f"Osso {name} possui comprimento insuficiente."
            )

            b = data.edit_bones.new(name)
            b.head = vec(head)
            b.tail = vec(tail)
            b.use_deform = deform

            if parent is not None:
                b.parent = parent
                b.use_connect = connected

            direction = unit(tail - head)
            roll_ref = EZ if abs(direction[2]) < 0.95 else EY
            b.align_roll(vec(roll_ref))
            return b

        root = add(
            "raiz", ZERO, EY * 0.075,
            deform=False
        )

        body = add(
            "corpo",
            center_bind,
            center_bind - EY * max(0.055, radii[1] * 0.80),
            parent=root
        )

        for limb in limbs:
            parent = body
            for i, name in enumerate(limb.bones):
                parent = add(
                    name,
                    limb.joints[i] + center_bind,
                    limb.joints[i + 1] + center_bind,
                    parent=parent,
                    connected=(i > 0)
                )

            if limb.finger is not None:
                f = limb.finger
                add(
                    f["name"],
                    f["base"] + center_bind,
                    f["tip"] + center_bind,
                    parent=parent,
                    connected=False
                )

    finally:
        bpy.ops.object.mode_set(mode="OBJECT")

    rest_rot = {}

    log("Juntas em coordenadas finais do Blender:")
    for b in data.bones:
        r = np.asarray(b.matrix_local.to_3x3(), dtype=np.float64)
        require(
            abs(np.linalg.det(r) - 1.0) < 0.001,
            f"Base de repouso inválida em {b.name}."
        )
        rest_rot[b.name] = r

        log(
            f"  {b.name:26s} "
            f"cabeça {fmt(b.head_local)}  cauda {fmt(b.tail_local)}"
        )

    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)

    obj.parent = rig
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_world = Matrix.Identity(4)

    modifier = obj.modifiers.new("Pele", "ARMATURE")
    modifier.object = rig
    modifier.use_vertex_groups = True
    modifier.use_bone_envelopes = False
    modifier.use_deform_preserve_volume = False

    bpy.context.view_layer.update()

    return rig, rest_rot


# ============================================================
# PESOS
# ============================================================

def nearest_chain_coordinate(points, joints):
    """
    Coordenada longitudinal no segmento mais próximo da cadeia.

    Usa a superfície já separada por distância geodésica. Assim,
    ossos de patas vizinhas não disputam pontos apenas por estarem
    próximos no espaço cartesiano.
    """
    best = np.full(len(points), np.inf)
    value = np.zeros(len(points))
    offset = 0.0
    lengths = []

    for i in range(3):
        a = joints[i]
        b = joints[i + 1]
        v = b - a
        length = norm(v)
        lengths.append(length)

        t = np.clip(((points - a) @ v) / (length * length), 0.0, 1.0)
        projection = a + t[:, None] * v
        d2 = np.sum((points - projection) ** 2, axis=1)

        use = d2 < best
        best[use] = d2[use]
        value[use] = offset + t[use] * length
        offset += length

    return value, np.asarray(lengths)


def compute_weights(obj, graph, p, limbs, fields, labels, scale):
    names = ["corpo"]
    for limb in limbs:
        names.extend(limb.bones)
        if limb.finger is not None:
            names.append(limb.finger["name"])

    index = {name: i for i, name in enumerate(names)}
    n = len(p)
    weights = np.zeros((n, len(names)), dtype=np.float64)

    # Softmax local da distância geodésica.
    distances = fields * scale
    nearest = distances.min(axis=1, keepdims=True)
    sigma = max(
        0.0045,
        min(0.011, 1.65 * graph.median_edge * scale)
    )

    memberships = np.exp(
        -np.clip((distances - nearest) / sigma, 0.0, 50.0)
    )
    memberships[distances - nearest > 4.5 * sigma] = 0.0
    memberships /= memberships.sum(axis=1, keepdims=True)

    weights[:, index["corpo"]] = memberships[:, 0]

    for k, limb in enumerate(limbs, 1):
        active = memberships[:, k] > 1.0e-7
        ids = np.flatnonzero(active)

        s, lengths = nearest_chain_coordinate(p[ids], limb.joints)

        # Corrige a coordenada longitudinal com a geodésica individual,
        # especialmente em canelas muito dobradas.
        droot = limb.distance[ids]
        dend = float(limb.distance[limb.tip])
        reliable = np.isfinite(droot)

        s_geo = np.zeros_like(s)
        s_geo[reliable] = (
            np.clip(droot[reliable] / max(dend, EPS), 0.0, 1.0)
            * lengths.sum()
        )

        blend = 0.20 if limb.kind == "leg" else 0.14
        s[reliable] = (
            (1.0 - blend) * s[reliable]
            + blend * s_geo[reliable]
        )

        joint1 = lengths[0]
        joint2 = lengths[0] + lengths[1]

        w1 = min(0.026, 0.24 * min(lengths[0], lengths[1]))
        w2 = min(0.026, 0.24 * min(lengths[1], lengths[2]))

        w1 = max(w1, 0.003)
        w2 = max(w2, 0.003)

        t1 = smooth_np((s - joint1 + w1) / (2.0 * w1))
        t2 = smooth_np((s - joint2 + w2) / (2.0 * w2))

        t2 = np.minimum(t2, t1)
        member = memberships[ids, k]

        weights[ids, index[limb.bones[0]]] += member * (1.0 - t1)
        weights[ids, index[limb.bones[1]]] += member * (t1 - t2)
        weights[ids, index[limb.bones[2]]] += member * t2

        if limb.finger is not None:
            f = limb.finger
            finger_ids = f["ids"]

            delta = (
                limb.distance[finger_ids] - f["threshold"]
            ) * scale

            factor = smooth_np(delta / 0.016)

            hand_idx = index[limb.bones[2]]
            finger_idx = index[f["name"]]
            transfer = weights[finger_ids, hand_idx] * factor

            weights[finger_ids, hand_idx] -= transfer
            weights[finger_ids, finger_idx] += transfer

            require(
                np.count_nonzero(transfer > 0.15) >= 3,
                f"A bifurcação de {limb.name} não está na região da mão."
            )

    # Suavização laplaciana conservadora pela conectividade REAL.
    # Não utiliza as pontes virtuais entre componentes.
    edges = graph.edges
    a = edges[:, 0]
    b = edges[:, 1]
    lengths = np.linalg.norm(p[a] - p[b], axis=1)

    conductance = 1.0 / np.maximum(
        lengths, 0.55 * np.median(lengths)
    )

    # Reduz a transferência por contatos entre regiões distais.
    cross = (labels[a] != labels[b]) & (labels[a] > 0) & (labels[b] > 0)
    conductance[cross] *= 0.10

    denom = (
        np.bincount(a, weights=conductance, minlength=n)
        + np.bincount(b, weights=conductance, minlength=n)
    )
    denom = np.maximum(denom, EPS)

    for _ in range(3):
        averaged = np.empty_like(weights)

        for column in range(weights.shape[1]):
            old = weights[:, column]
            summed = (
                np.bincount(
                    a, weights=conductance * old[b], minlength=n
                )
                + np.bincount(
                    b, weights=conductance * old[a], minlength=n
                )
            )
            averaged[:, column] = summed / denom

        weights = 0.64 * weights + 0.36 * averaged

    # Fixar a extremidade real de cada membro ao osso terminal.
    # As regiões mais próximas continuam suavizadas.
    for limb in limbs:
        terminal = index[limb.bones[2]]
        weights[limb.tip, :] = 0.0
        weights[limb.tip, terminal] = 1.0

    # Manter somente quatro influências.
    top = np.argpartition(weights, -4, axis=1)[:, -4:]
    keep = np.zeros_like(weights, dtype=bool)
    np.put_along_axis(keep, top, True, axis=1)

    weights[~keep] = 0.0
    weights[weights < 1.0e-5] = 0.0

    sums = weights.sum(axis=1)
    require(np.all(sums > EPS), "Existem vértices sem influência de ossos.")

    weights /= sums[:, None]

    finite(weights, "Pesos normalizados")
    require(np.min(weights) >= 0.0, "Pesos negativos.")
    require(
        np.max(np.count_nonzero(weights > 0.0, axis=1)) <= 4,
        "Mais de quatro influências em um vértice."
    )

    sums = weights.sum(axis=1)
    log(
        f"Pesos NumPy: mínimo {sums.min():.9f}, "
        f"máximo {sums.max():.9f}"
    )

    activate(obj)

    # A API de grupos aceita um peso por chamada. Agrupar pesos
    # praticamente idênticos reduz a quantidade de chamadas ao Blender.
    # A atribuição individual mantém a normalização calculada.
    groups = [obj.vertex_groups.new(name=name) for name in names]

    for j, group in enumerate(groups):
        ids = np.flatnonzero(weights[:, j] > 0.0)

        if len(ids) == 0:
            log(f"AVISO: grupo vazio {group.name}")
            continue

        full = ids[weights[ids, j] > 0.9999999]
        if len(full):
            group.add(full.tolist(), 1.0, "REPLACE")

        for i in ids[weights[ids, j] <= 0.9999999]:
            group.add([int(i)], float(weights[i, j]), "REPLACE")

    actual_sums = np.zeros(n, dtype=np.float64)
    max_count = 0

    for vertex in obj.data.vertices:
        actual_sums[vertex.index] = sum(g.weight for g in vertex.groups)
        max_count = max(max_count, len(vertex.groups))

    require(
        np.max(np.abs(actual_sums - 1.0)) < 2.0e-6,
        "A atribuição de grupos no Blender alterou a soma dos pesos."
    )
    require(max_count <= 4, "O Blender recebeu mais de quatro influências.")

    log(
        f"Pesos no Blender: soma mínima {actual_sums.min():.9f}, "
        f"máxima {actual_sums.max():.9f}, "
        f"máximo de influências {max_count}"
    )

    for limb in limbs:
        terminal_weight = weights[:, index[limb.bones[2]]]

        limb.tip_mask = (
            limb.mask
            & (terminal_weight > 0.85)
        )

        limb.hand_mask = limb.mask & (terminal_weight > 0.55)

        if limb.finger is not None:
            limb.hand_mask |= (
                weights[:, index[limb.finger["name"]]] > 0.55
            )

        if limb.kind == "leg":
            s, _ = nearest_chain_coordinate(p, limb.joints)
            distal = s > (
                limb.lengths[0] + limb.lengths[1]
                + 0.30 * limb.lengths[2]
            )

            limb.contact_ids = np.flatnonzero(
                limb.tip_mask & distal
            )

            if len(limb.contact_ids) < 2:
                limb.contact_ids = np.array(
                    [limb.tip], dtype=np.int32
                )

        require(
            np.count_nonzero(limb.tip_mask) >= 1,
            f"{limb.name} sem influência terminal."
        )

    return weights, names, index


# ============================================================
# CINEMÁTICA
# ============================================================

def solve_two_link(start, end, l1, l2, pole):
    delta = end - start
    d = norm(delta)

    direction = unit(delta, EX)

    lower = abs(l1 - l2) + 1.0e-6
    upper = l1 + l2 - 1.0e-6

    require(upper > lower, "Cadeia de dois segmentos degenerada.")

    d = clamp(d, lower, upper)
    end = start + direction * d

    x = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))

    bend = orthogonal(direction, pole)
    elbow = start + direction * x + bend * h

    return elbow, end


def solve_three_link(joints, start, goal, desired_terminal,
                     desired_pole, terminal_rotation=None):
    """
    IK de três segmentos sem alteração de comprimento.

    Primeiro escolhe a orientação do segmento distal dentro do cone
    alcançável. Depois resolve os dois segmentos proximais.
    """
    rest_vectors = np.diff(joints, axis=0)
    l1, l2, l3 = np.linalg.norm(rest_vectors, axis=1)

    direction = unit(goal - start, rest_vectors.sum(axis=0))
    original_d = norm(goal - start)

    maximum = float(l1 + l2 + l3) - 2.0e-5
    minimum = max(
        0.0001,
        float(2.0 * max(l1, l2, l3) - (l1 + l2 + l3)) + 2.0e-5
    )

    d = clamp(original_d, minimum, maximum)
    target = start + direction * d

    terminal = unit(desired_terminal, rest_vectors[2])

    lower = max(
        abs(l1 - l2) + 1.0e-5,
        abs(d - l3) + 1.0e-6
    )
    upper = min(
        l1 + l2 - 1.0e-5,
        d + l3 - 1.0e-6
    )

    if lower > upper:
        middle = 0.5 * (lower + upper)
        lower = middle
        upper = middle

    desired_length = norm(target - l3 * terminal - start)
    proximal_length = clamp(desired_length, lower, upper)

    cos_angle = (
        d * d + l3 * l3 - proximal_length * proximal_length
    ) / max(2.0 * d * l3, EPS)

    cos_angle = clamp(cos_angle, -1.0, 1.0)
    sin_angle = math.sqrt(max(0.0, 1.0 - cos_angle * cos_angle))

    perpendicular = project_perp(terminal, direction)
    if norm(perpendicular) < 1.0e-7:
        perpendicular = -orthogonal(direction, desired_pole)
    else:
        perpendicular = unit(perpendicular)

    actual_terminal = direction * cos_angle + perpendicular * sin_angle
    wrist = target - actual_terminal * l3

    elbow, wrist_actual = solve_two_link(
        start, wrist, l1, l2, desired_pole
    )

    end = wrist_actual + actual_terminal * l3

    points = np.vstack((start, elbow, wrist_actual, end))

    rotations = [
        align(rest_vectors[0], elbow - start),
        align(rest_vectors[1], wrist_actual - elbow)
    ]

    if terminal_rotation is None:
        q3 = align(rest_vectors[2], end - wrist_actual)
    else:
        q3 = (
            align(
                terminal_rotation @ rest_vectors[2],
                end - wrist_actual
            )
            @ terminal_rotation
        )

    rotations.append(q3)

    measured = np.linalg.norm(np.diff(points, axis=0), axis=1)
    require(
        np.max(np.abs(measured - np.array([l1, l2, l3]))) < 2.0e-5,
        "O solucionador de IK alterou o comprimento de um osso."
    )

    return points, rotations


def limb_transforms(limb, points, rotations, finger_angle=0.0):
    transforms = {}

    for i, name in enumerate(limb.bones):
        r = rotations[i]
        t = points[i] - r @ limb.joints[i]
        transforms[name] = (r, t)

    if limb.finger is not None:
        f = limb.finger
        hand_r, hand_t = transforms[limb.bones[2]]

        fr = hand_r @ rotation(f["axis"], finger_angle)
        ft = hand_r @ f["base"] + hand_t - fr @ f["base"]
        transforms[f["name"]] = (fr, ft)

    return transforms


def rigid_points(points, rotation_matrix, translation):
    return points @ rotation_matrix.T + translation


def skin_subset(p, ids, weights, names, transforms):
    out = np.zeros((len(ids), 3), dtype=np.float64)
    local_weights = weights[ids]
    subtotal = np.zeros(len(ids), dtype=np.float64)

    for j, name in enumerate(names):
        if name not in transforms:
            continue

        values = local_weights[:, j]
        use = values > 0.0

        if not np.any(use):
            continue

        r, t = transforms[name]
        out[use] += (
            rigid_points(p[ids[use]], r, t)
            * values[use, None]
        )
        subtotal[use] += values[use]

    require(
        np.all(subtotal > 0.50),
        "Influências insuficientes na avaliação do contato."
    )

    return out / subtotal[:, None]


def prepare_feet(limbs, p, radii, labels):
    legs = [l for l in limbs if l.kind == "leg"]
    body_vertices = p[labels == 0]

    require(
        len(body_vertices) >= 100,
        "Poucos vértices atribuídos à carapaça."
    )

    # Estimativa robusta da parte inferior da carapaça.
    underside = -float(np.percentile(body_vertices[:, 2], 0.5))
    underside = max(underside, 0.55 * radii[2])

    raw_heights = np.array([-l.joints[-1, 2] for l in legs])

    h = max(
        underside + 0.035,
        float(np.median(raw_heights)) * 0.90
    )
    h = min(h, underside + 0.105)

    # A altura deve permitir que todas as pernas cheguem ao chão.
    reach_limit = min(
        0.94 * float(l.lengths.sum()) - float(l.joints[0, 2])
        for l in legs
    )
    h = min(h, reach_limit)

    require(
        h > underside + 0.008,
        "As pernas inferidas não alcançam o chão sem afundar a carapaça. "
        "Confira a identificação das articulações."
    )

    for limb in legs:
        start = limb.joints[0]
        tip = limb.joints[-1]
        horizontal = tip[:2] - start[:2]

        if np.linalg.norm(horizontal) < 0.015:
            horizontal = np.array([limb.side * 0.1, 0.0])

        horizontal_dir = horizontal / np.linalg.norm(horizontal)
        reach = float(limb.lengths.sum())
        vertical = h + float(start[2])

        max_horizontal = math.sqrt(
            max(0.0, (0.945 * reach) ** 2 - vertical ** 2)
        )

        require(
            max_horizontal > 0.015,
            f"{limb.name} não possui alcance horizontal suficiente."
        )

        radius = min(
            float(np.linalg.norm(horizontal)),
            max_horizontal * 0.90
        )

        radius = max(radius, min(0.045, max_horizontal * 0.80))

        foot = np.array([
            start[0] + horizontal_dir[0] * radius,
            start[1] + horizontal_dir[1] * radius,
            0.0
        ])

        limb.preferred_foot = foot

        # Margem inicial para a espessura da ponta.
        relative_z = p[limb.contact_ids, 2] - tip[2]
        limb.toe_pad = max(0.0, -float(relative_z.min()))

    log(f"Altura corporal adotada para apoio: {h:.6f}")
    log(f"Altura aproximada de contato do corpo: {underside:.6f}")

    return h, underside


def phase_motion(t, group, duty=0.56):
    """
    Deslocamento local de uma pata durante um período.

    Na fase de apoio a derivada é -1. A translação da raiz,
    ou sua rotação equivalente, cancela o movimento do pé.
    """
    phase = (t + 0.5 * group) % 1.0

    if phase < duty:
        x = duty * 0.5 - phase
        lift = 0.0
        support = True
    else:
        u = (phase - duty) / (1.0 - duty)
        x = duty * 0.5 - phase + smooth(u)
        lift = math.sin(PI * u) ** 2
        support = False

    return x, lift, support


def prepare_stride(limbs, height):
    legs = [l for l in limbs if l.kind == "leg"]

    def feasible(stride):
        for limb in legs:
            a = limb.joints[0] + EZ * height
            reach = float(limb.lengths.sum())

            for sign in (-1.0, 1.0):
                target = limb.preferred_foot.copy()
                target[0] += sign * 0.31 * stride
                target[2] = limb.toe_pad
                if norm(target - a) > 0.985 * reach:
                    return False
        return True

    stride = 0.125
    while stride > 0.012 and not feasible(stride):
        stride *= 0.85

    require(
        feasible(stride) and stride > 0.010,
        "Não foi possível calcular uma passada lateral alcançável."
    )

    log(f"Deslocamento lateral por ciclo: {stride:.6f}")
    return stride


# ============================================================
# DIREÇÃO DAS ANIMAÇÕES
# ============================================================

def animation_parameters(name, frame, duration, height, underside, stride):
    t = frame / duration
    a = TAU * t

    root = ZERO.copy()
    yaw = 0.0
    h = height
    pitch = 0.0
    roll = 0.0
    body_yaw = 0.0
    release = 0.0
    opening = 0.0
    sick = 0.0
    tremor = 0.0

    if name == "parado":
        h += 0.0030 * math.sin(a)
        pitch = math.radians(0.9) * math.sin(a)
        roll = math.radians(0.6) * math.sin(2.0 * a)

    elif name == "anda":
        root[0] = stride * t
        h += 0.0032 * math.sin(2.0 * a)
        roll = math.radians(1.5) * math.sin(a)
        body_yaw = math.radians(0.8) * math.sin(a)

    elif name == "larga":
        down = smooth((t - 0.06) / 0.34)
        up = smooth((t - 0.66) / 0.30)
        release = down * (1.0 - up)

        opening = (
            smooth((t - 0.38) / 0.15)
            * (1.0 - smooth((t - 0.72) / 0.16))
        )

        h -= min(0.030, max(0.0, height - underside - 0.009)) * release

        # Rx positivo conduz a região frontal (-Y) para baixo.
        pitch = math.radians(9.0) * release
        roll = math.radians(-3.0) * release

    elif name == "doente":
        sick = 1.0

        # Uma única tentativa de erguer o corpo, seguida de queda.
        attempt = (
            smooth((t - 0.28) / 0.24)
            * (1.0 - smooth((t - 0.53) / 0.07))
        )

        tremor = (
            0.48 * math.sin(17.0 * a + 0.3)
            + 0.31 * math.sin(29.0 * a + 1.1)
            + 0.21 * math.sin(41.0 * a + 2.0)
        )

        h = underside + 0.0015 + 0.080 * attempt
        h += 0.0007 * tremor

        pitch = math.radians(5.0 - 9.0 * attempt + 0.60 * tremor * (1.0 + 2.0 * attempt))
        roll = math.radians(7.5 - 3.0 * attempt + 0.85 * tremor)
        body_yaw = math.radians(1.2) * math.sin(3.0 * a)

    elif name == "vira":
        yaw = PI * t
        h += 0.0025 * math.sin(5.0 * a)
        roll = math.radians(1.0) * math.sin(5.0 * a)

    else:
        raise RuntimeError(f"Animação desconhecida: {name}")

    orientation = rz(body_yaw) @ ry(roll) @ rx(pitch)

    return {
        "name": name,
        "t": t,
        "a": a,
        "root": root,
        "yaw": yaw,
        "height": h,
        "body": orientation,
        "release": release,
        "opening": opening,
        "sick": sick,
        "tremor": tremor,
        "stride": stride,
    }


def leg_target(limb, params):
    name = params["name"]
    t = params["t"]
    a = params["a"]
    foot = limb.preferred_foot.copy()
    support = True
    lift = 0.0

    if name == "anda":
        offset, lift, support = phase_motion(t, limb.group)
        foot[0] += params["stride"] * offset
        foot[2] = 0.035 * lift

    elif name == "vira":
        # Cinco períodos de passinhos durante os 180 graus.
        cycles = 5
        offset, lift, support = phase_motion(t * cycles, limb.group)
        foot = rz((PI / cycles) * offset) @ foot
        foot[2] = 0.027 * lift

    elif name == "parado":
        phase = a + 0.87 * limb.index + 0.66 * limb.side
        lift = max(0.0, math.sin(phase)) ** 8
        foot[0] += 0.0030 * math.sin(phase) * lift
        foot[2] = 0.0050 * lift
        support = lift < 0.01

    elif name == "larga":
        release = params["release"]
        foot[0] += limb.side * 0.008 * release
        foot[1] -= 0.005 * release * (5 - limb.index) / 4.0

    elif name == "doente":
        joint = limb.joints[0]
        # umas patas encolhidas, outras largadas para fora
        foot[:2] = mix(foot[:2], joint[:2], 0.30 if limb.index % 2 else -0.05)

        foot[1] += (
            0.016 * math.sin(1.71 * limb.index + limb.side)
            + 0.002 * params["tremor"]
        )
        foot[0] += (
            0.004 * math.sin(7.0 * a + limb.index)
            + 0.001 * params["tremor"]
        )

    return foot, support


def pose_leg(limb, params, p, weights, names, body_transform):
    rb, tb = body_transform
    target, support = leg_target(limb, params)
    j = limb.joints

    start = rb @ j[0] + tb
    rest_chord = j[2] - j[0]
    rest_bend = j[1] - j[0]

    bend = project_perp(
        rest_bend,
        unit(rest_chord, EX)
    )

    pole = (
        rb @ unit(bend, EZ)
        + (0.10 if params["name"] == "doente" else 0.55) * EZ
        + 0.10 * limb.side * EX
    )

    if params["name"] == "doente":
        twist = math.radians(
            27.0 * math.sin(limb.index * 1.9 + limb.side)
            + 3.5 * params["tremor"]
        )
        pole = rotation(unit(target - start, EX), twist) @ pole

    rest_tip = unit(j[3] - j[2], -EZ)
    outward = unit(
        np.array([
            target[0] - start[0],
            target[1] - start[1],
            0.0
        ]),
        limb.side * EX
    )

    desired = unit(
        0.48 * rest_tip + 0.38 * outward - 0.58 * EZ,
        -EZ
    )

    if params["name"] == "doente":
        desired = unit(desired - 0.26 * outward, -EZ)

    goal = target.copy()
    goal[2] += limb.toe_pad

    contact_z = None
    transforms = None

    # Corrigir a altura utilizando a superfície deformada da ponta,
    # não somente a coordenada da cauda do osso.
    for iteration in range(5):
        points, rotations = solve_three_link(
            j, start, goal, desired, pole
        )

        transforms = limb_transforms(limb, points, rotations)
        local_transforms = dict(transforms)
        local_transforms["corpo"] = body_transform

        contacts = skin_subset(
            p, limb.contact_ids, weights, names, local_transforms
        )
        contact_z = float(contacts[:, 2].min())
        error = float(target[2] - contact_z)

        if abs(error) < 0.00015:
            break

        goal[2] += clamp(error, -0.025, 0.025)

    if support:
        limb.support_error = max(
            limb.support_error,
            abs(contact_z - float(target[2]))
        )

    return transforms, {
        "support": support,
        "target_z": float(target[2]),
        "contact_z": contact_z,
        "end": points[-1].copy(),
    }


def pose_arm(limb, params, p, body_transform):
    rb, tb = body_transform
    j = limb.joints
    side = limb.side

    start = rb @ j[0] + tb
    normal_wrist = rb @ j[2] + tb
    normal_hand_r = rb.copy()

    t = params["t"]
    a = params["a"]
    name = params["name"]

    release = 0.0
    finger_angle = 0.0
    extra = IDENT.copy()

    if name == "parado":
        angle = math.radians(3.0) * math.sin(a + 0.9 * side)
        extra = rz(side * angle) @ rx(0.65 * angle)
        finger_angle = math.radians(
            3.0 + 2.0 * math.sin(2.0 * a + side)
        )

    elif name == "anda":
        angle = math.radians(2.8) * math.sin(a + side * PI / 2.0)
        extra = ry(angle) @ rz(side * angle * 0.7)
        finger_angle = math.radians(3.0)

    elif name == "larga":
        if side < 0:
            release = params["release"]
            finger_angle = math.radians(25.0) * params["opening"]
            if limb.finger is None:
                # Se não há dedo separável, a mão faz um gesto de
                # soltura por rotação, sem inventar um corte na casca.
                extra = rz(
                    math.radians(-13.0) * params["opening"]
                )
        else:
            extra = rx(math.radians(-5.0) * params["release"])

    elif name == "doente":
        release = 0.96 if side < 0 else 0.78
        tremor = params["tremor"]
        extra = ry(math.radians(1.8 * tremor))
        finger_angle = math.radians(7.0 + 1.5 * tremor)

    elif name == "vira":
        angle = math.radians(3.0) * math.sin(5.0 * a + side)
        extra = rz(side * angle)
        finger_angle = math.radians(3.0)

    normal_hand_r = extra @ normal_hand_r

    # Pequena rotação do braço completo em torno da inserção.
    arm_swing = IDENT.copy()

    if name in ("parado", "anda", "vira"):
        frequency = 1.0 if name != "vira" else 5.0
        angle = math.radians(1.8) * math.sin(
            frequency * a + 0.7 * side
        )
        arm_swing = rz(side * angle)

    normal_wrist = start + arm_swing @ (normal_wrist - start)
    normal_hand_r = arm_swing @ normal_hand_r

    wrist = normal_wrist
    hand_r = normal_hand_r

    if release > 0.0:
        if name == "doente":
            direction = unit(
                np.array([side * 0.37, -0.43, -0.83])
            )
            forward = unit(np.array([side * 0.50, -0.85, 0.0]))
            extension = 0.74
            clearance = 0.0025
        else:
            direction = unit(
                np.array([side * 0.18, -0.77, -0.61])
            )
            forward = unit(np.array([side * 0.28, -0.96, 0.0]))
            extension = 0.93
            clearance = 0.008

        rest_hand = j[3] - j[2]
        lowered_r = align(normal_hand_r @ rest_hand, direction) @ normal_hand_r

        hand_ids = np.flatnonzero(limb.hand_mask)
        require(len(hand_ids) > 0, f"{limb.name} sem superfície de mão.")

        local_hand = p[hand_ids] - j[2]
        rotated_hand = local_hand @ lowered_r.T
        lowest = float(rotated_hand[:, 2].min())

        target_wrist_z = clearance - lowest
        proximal_reach = float(limb.lengths[:2].sum()) * extension

        vertical = clamp(
            target_wrist_z - start[2],
            -0.98 * proximal_reach,
            0.98 * proximal_reach
        )

        horizontal = math.sqrt(
            max(0.0, proximal_reach ** 2 - vertical ** 2)
        )

        lowered_wrist = (
            start + horizontal * forward + vertical * EZ
        )

        wrist = mix(normal_wrist, lowered_wrist, release)
        hand_r = slerp_matrix(normal_hand_r, lowered_r, release)

    # Evitar que a interpolação de orientação atravesse o chão.
    hand_ids = np.flatnonzero(limb.hand_mask)
    relative = p[hand_ids] - j[2]
    min_z = float((relative @ hand_r.T)[:, 2].min())
    wrist[2] = max(wrist[2], 0.0015 - min_z)

    rest_chord = j[2] - j[0]
    rest_bend = project_perp(
        j[1] - j[0],
        unit(rest_chord, EX)
    )

    pole = rb @ unit(rest_bend, side * EX)
    pole += side * EX * 0.18 - EY * 0.06

    if name == "doente":
        pole += -0.40 * EZ

    elbow, actual_wrist = solve_two_link(
        start, wrist,
        limb.lengths[0],
        limb.lengths[1],
        pole
    )

    end = actual_wrist + hand_r @ (j[3] - j[2])

    points = np.vstack((start, elbow, actual_wrist, end))
    rotations = [
        align(j[1] - j[0], elbow - start),
        align(j[2] - j[1], actual_wrist - elbow),
        hand_r,
    ]

    return limb_transforms(
        limb, points, rotations, finger_angle=finger_angle
    )


# ============================================================
# CONSTRUÇÃO DAS ACTIONS
# ============================================================

def transform_to_basis(rig, rest_rot, transforms, root_translation,
                       root_yaw, body_center, center_bind):
    """
    Conversão analítica de rotações mundiais para pose local.

    As transformações dos membros são calculadas no referencial
    da raiz, antes da rotação global do animal.
    """
    local_rotations = {}
    local_locations = {}

    root_r = rz(root_yaw)
    root_basis = rest_rot["raiz"]

    qroot = mat(
        root_basis.T @ root_r @ root_basis
    ).to_quaternion()
    qroot.normalize()

    local_rotations["raiz"] = np.array(tuple(qroot))
    local_locations["raiz"] = root_basis.T @ root_translation

    for bone in rig.data.bones:
        name = bone.name
        if name == "raiz":
            continue

        require(name in transforms, f"Transformação ausente para {name}.")

        r = transforms[name][0]
        parent_name = bone.parent.name

        if parent_name == "raiz":
            parent_r = IDENT
        else:
            parent_r = transforms[parent_name][0]

        basis = rest_rot[name]
        local = basis.T @ parent_r.T @ r @ basis

        require(
            abs(np.linalg.det(local) - 1.0) < 0.001,
            f"Rotação local inválida em {name}."
        )

        q = mat(local).to_quaternion()
        q.normalize()
        local_rotations[name] = np.asarray(tuple(q), dtype=np.float64)

    local_locations["corpo"] = (
        rest_rot["corpo"].T @ (body_center - center_bind)
    )

    return local_rotations, local_locations


def make_fcurve(action, path, index, frames, values, group):
    fc = action.fcurves.new(
        data_path=path,
        index=index,
        action_group=group
    )
    fc.keyframe_points.add(len(frames))

    coords = np.empty((len(frames), 2), dtype=np.float32)
    coords[:, 0] = frames
    coords[:, 1] = values

    fc.keyframe_points.foreach_set("co", coords.ravel())

    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"

    fc.update()
    return fc


def create_action(name, duration, rig, rest_rot, limbs, p, weights,
                  names, center_bind, height, underside, stride, labels):
    log(f"Calculando Action {name}, {duration} intervalos a {FPS} fps.")

    bone_names = [b.name for b in rig.data.bones]
    frames = np.arange(duration + 1, dtype=np.float64)

    rotations = {
        n: np.empty((duration + 1, 4), dtype=np.float64)
        for n in bone_names
    }

    locations = {
        "raiz": np.empty((duration + 1, 3), dtype=np.float64),
        "corpo": np.empty((duration + 1, 3), dtype=np.float64),
    }

    contact_records = []

    body_ids = np.flatnonzero(labels == 0)

    for frame in range(duration + 1):
        params = animation_parameters(
            name, frame, duration, height, underside, stride
        )

        rb = params["body"]
        h = params["height"]

        # O contato do corpo doente é calculado para a inclinação
        # atual, não apenas para a carapaça na pose de repouso.
        body_z = p[body_ids] @ rb[2, :]
        physical_floor = -float(np.min(body_z))

        if name == "doente":
            approx_attempt = max(0.0, h - underside - 0.0015)
            h = physical_floor + 0.0007 + approx_attempt
        else:
            h = max(h, physical_floor + 0.002)

        tb = EZ * h
        body_transform = (rb, tb)

        transforms = {"corpo": body_transform}
        contacts = {}

        for limb in limbs:
            if limb.kind == "leg":
                trans, info = pose_leg(
                    limb, params, p, weights, names, body_transform
                )
                contacts[limb.name] = info
            else:
                trans = pose_arm(
                    limb, params, p, body_transform
                )
            transforms.update(trans)

        q, loc = transform_to_basis(
            rig, rest_rot, transforms,
            params["root"], params["yaw"], tb, center_bind
        )

        for bone_name in bone_names:
            value = q[bone_name]
            if frame > 0 and np.dot(
                rotations[bone_name][frame - 1], value
            ) < 0.0:
                value = -value
            rotations[bone_name][frame] = value

        for bone_name in locations:
            locations[bone_name][frame] = loc[bone_name]

        contact_records.append(contacts)

    # Fechamento exato dos ciclos. Em anda a raiz acumula uma
    # passada. Todos os demais canais retornam à pose inicial.
    if name in ("parado", "anda"):
        for bone_name, values in rotations.items():
            sign = 1.0 if np.dot(values[-2], values[0]) >= 0 else -1.0
            values[-1] = sign * values[0]

        locations["corpo"][-1] = locations["corpo"][0]

        if name == "parado":
            locations["raiz"][-1] = locations["raiz"][0]

    for bone_name, values in rotations.items():
        finite(values, f"Quaternions de {name}/{bone_name}")
        norms = np.linalg.norm(values, axis=1)
        require(
            np.max(np.abs(norms - 1.0)) < 1.0e-5,
            f"Quaternion não normalizado em {name}/{bone_name}."
        )

    action = bpy.data.actions.new(name=name)
    require(action.name == name, f"Nome de Action duplicado: {name}")
    action.use_fake_user = True

    for bone_name in bone_names:
        pb = rig.pose.bones[bone_name]
        path = pb.path_from_id("rotation_quaternion")

        for i in range(4):
            make_fcurve(
                action, path, i, frames,
                rotations[bone_name][:, i], bone_name
            )

    for bone_name, values in locations.items():
        pb = rig.pose.bones[bone_name]
        path = pb.path_from_id("location")

        for i in range(3):
            make_fcurve(
                action, path, i, frames,
                values[:, i], bone_name
            )

    require(
        abs(float(action.frame_range[0])) < 1.0e-5
        and abs(float(action.frame_range[1]) - duration) < 1.0e-5,
        f"Intervalo incorreto na Action {name}."
    )

    if name in ("anda", "vira"):
        errors = [
            abs(info["contact_z"] - info["target_z"])
            for record in contact_records
            for info in record.values()
            if info["support"]
        ]

        require(errors, f"Nenhuma fase de apoio detectada em {name}.")
        log(
            f"{name}: erro máximo de apoio analítico "
            f"{max(errors):.6f}, P99 {np.percentile(errors, 99):.6f}"
        )

    return action, contact_records


def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def add_nla(rig, actions):
    ad = rig.animation_data_create()
    ad.action = None

    for track in list(ad.nla_tracks):
        ad.nla_tracks.remove(track)

    for name, action in actions.items():
        track = ad.nla_tracks.new()
        track.name = name

        strip = track.strips.new(name, 0, action)
        strip.name = name
        strip.extrapolation = "NOTHING"
        strip.blend_type = "REPLACE"
        strip.influence = 1.0
        strip.repeat = 1.0

        require(
            len(track.strips) == 1,
            f"Faixa NLA inválida para {name}."
        )

    ad.use_nla = False
    reset_pose(rig)

    log(f"Faixas NLA criadas: {len(ad.nla_tracks)}")


def select_action(rig, action, frame=0):
    ad = rig.animation_data_create()
    ad.use_nla = False
    ad.action = None
    reset_pose(rig)
    ad.action = action
    bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()


# ============================================================
# AUDITORIA DA DEFORMAÇÃO REAL DO BLENDER
# ============================================================

def evaluated_points(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()

    try:
        points = mesh_coords(mesh)
        world = np.asarray(evaluated.matrix_world, dtype=np.float64)
        points = points @ world[:3, :3].T + world[:3, 3]
        return points
    finally:
        evaluated.to_mesh_clear()


def validate_rest(obj, rig):
    select_action(rig, None, 0)

    p = mesh_coords(obj.data)
    evaluated = evaluated_points(obj)

    require(
        len(p) == len(evaluated),
        "O modificador alterou a quantidade de vértices."
    )

    error = float(np.max(np.linalg.norm(p - evaluated, axis=1)))

    require(
        error < 0.00002,
        f"A pose de repouso não preserva a malha. Erro {error:.8f}."
    )

    log(f"Erro máximo da pose de repouso: {error:.9f}")


def audit_animations(obj, rig, actions, records, limbs):
    original = mesh_coords(obj.data)
    edges = mesh_edges(obj.data)
    a, b = edges[:, 0], edges[:, 1]

    rest_length = np.linalg.norm(original[b] - original[a], axis=1)
    valid = rest_length > 1.0e-8

    require(np.all(valid), "Aresta de repouso com comprimento nulo.")

    report = {}
    all_bounds = [
        (original.min(axis=0), original.max(axis=0))
    ]

    for name, action in actions.items():
        log(f"Auditando deformação real: {name}")

        select_action(rig, action, 0)
        duration = DURACOES[name]

        # Armazena os fatores em float32 para medir o percentil
        # conjunto exato de todas as arestas em todos os quadros.
        ratios = np.empty(
            (duration + 1, len(edges)), dtype=np.float32
        )

        worst_frame = 0
        worst_value = -1.0
        min_z = float("inf")
        support_errors = []

        first = None
        last = None

        for frame in range(duration + 1):
            bpy.context.scene.frame_set(frame)
            bpy.context.view_layer.update()
            q = evaluated_points(obj)

            require(
                q.shape == original.shape,
                f"A topologia mudou em {name}, quadro {frame}."
            )
            finite(q, f"Geometria de {name}, quadro {frame}")

            if frame == 0:
                first = q.copy()
            if frame == duration:
                last = q.copy()

            length = np.linalg.norm(q[b] - q[a], axis=1)
            ratio = length / rest_length
            ratios[frame] = ratio

            current_max = float(ratio.max())
            if current_max > worst_value:
                worst_value = current_max
                worst_frame = frame

            min_z = min(min_z, float(q[:, 2].min()))

            if frame in RENDER_VIEWS[name]:
                all_bounds.append((q.min(axis=0), q.max(axis=0)))

            if name in ("anda", "vira"):
                support_count = 0
                for limb in limbs:
                    if limb.kind != "leg":
                        continue

                    info = records[name][frame][limb.name]
                    if info["support"]:
                        support_count += 1
                        floor = float(q[limb.contact_ids, 2].min())
                        support_errors.append(abs(floor))

                require(
                    support_count >= 4,
                    f"{name}, quadro {frame}: menos de quatro patas em apoio."
                )

        finite(ratios, f"Esticamentos de {name}")

        p999 = float(np.percentile(ratios, 99.9))
        max_per_frame = float(
            np.max(np.percentile(ratios, 99.9, axis=1))
        )

        report[name] = {
            "duracao_segundos": duration / FPS,
            "quadros_incluindo_extremos": duration + 1,
            "esticamento_p99_9": p999,
            "maior_p99_9_por_quadro": max_per_frame,
            "esticamento_maximo_absoluto": worst_value,
            "quadro_maximo_absoluto": worst_frame,
            "z_minimo": min_z,
        }

        log(
            f"{name}: razão de arestas P99,9 = {p999:.6f}, "
            f"pior P99,9 por quadro = {max_per_frame:.6f}, "
            f"máximo absoluto = {worst_value:.6f} "
            f"no quadro {worst_frame}, Z mínimo = {min_z:.6f}"
        )

        if p999 > STRETCH_WARNING:
            log(
                f"AVISO: {name} apresenta esticamento elevado. "
                "Confira as articulações nas imagens."
            )

        require(
            p999 < STRETCH_ABORT,
            f"{name}: P99,9 de esticamento {p999:.3f}. "
            "Deformação incompatível com a integridade da casca."
        )

        if support_errors:
            support_max = float(max(support_errors))
            support_p99 = float(np.percentile(support_errors, 99.0))

            report[name]["erro_apoio_maximo"] = support_max
            report[name]["erro_apoio_p99"] = support_p99

            log(
                f"{name}: contato real, "
                f"erro máximo {support_max:.6f}, P99 {support_p99:.6f}"
            )

            require(
                support_p99 < 0.012 and support_max < 0.030,
                f"{name}: as pontas não conseguiram manter apoio confiável. "
                "Confira alcance e identificação das patas."
            )

        if name in ("parado", "anda"):
            delta = last - first

            if name == "anda":
                delta -= np.median(delta, axis=0)

            cycle_error = float(
                np.max(np.linalg.norm(delta, axis=1))
            )
            report[name]["erro_fechamento_ciclo"] = cycle_error

            require(
                cycle_error < 0.00005,
                f"O ciclo {name} não fecha. Erro {cycle_error:.8f}."
            )

            log(f"{name}: fechamento do ciclo {cycle_error:.9f}")

        del ratios

    select_action(rig, None, 0)

    return report, all_bounds


# ============================================================
# EXPORTAÇÃO GLTF E VERIFICAÇÃO DO ARQUIVO
# ============================================================

def read_glb_json(path):
    with open(path, "rb") as file:
        header = file.read(12)
        require(len(header) == 12, "Cabeçalho GLB incompleto.")

        magic, version, total = struct.unpack("<4sII", header)
        require(magic == b"glTF" and version == 2, "GLB inválido.")
        require(
            total == path.stat().st_size,
            "Tamanho declarado do GLB incompatível."
        )

        chunk_header = file.read(8)
        require(len(chunk_header) == 8, "GLB sem bloco JSON.")

        length, kind = struct.unpack("<II", chunk_header)
        require(kind == 0x4E4F534A, "Primeiro bloco do GLB não é JSON.")

        return json.loads(
            file.read(length).decode("utf-8").rstrip("\x00 \t\r\n")
        )


def validate_glb(path, expected_bones):
    data = read_glb_json(path)

    require(data.get("skins"), "O GLB exportado não contém skin.")
    require(data.get("meshes"), "O GLB exportado não contém malha.")
    require(data.get("animations"), "O GLB exportado não contém animações.")
    require(data.get("textures"), "O GLB exportado não contém texturas.")
    require(data.get("images"), "O GLB exportado não contém imagens.")

    for image in data["images"]:
        require(
            "bufferView" in image
            or str(image.get("uri", "")).startswith("data:"),
            "O GLB contém uma imagem externa em vez de incorporada."
        )

    nodes = data.get("nodes", [])
    joint_indices = set()

    for skin in data["skins"]:
        joint_indices.update(skin.get("joints", []))

    joint_names = {
        nodes[i].get("name", "")
        for i in joint_indices
    }

    missing = set(expected_bones) - joint_names

    require(
        not missing,
        f"O GLB perdeu juntas da skin: {sorted(missing)}"
    )

    skinned_nodes = [
        node for node in nodes if "mesh" in node and "skin" in node
    ]
    require(skinned_nodes, "A malha exportada não está ligada à skin.")

    for node in skinned_nodes:
        mesh = data["meshes"][node["mesh"]]
        for primitive in mesh.get("primitives", []):
            attrs = primitive.get("attributes", {})
            require(
                "JOINTS_0" in attrs and "WEIGHTS_0" in attrs,
                "Primitiva sem atributos de skin."
            )
            require(
                "JOINTS_1" not in attrs and "WEIGHTS_1" not in attrs,
                "O GLB possui mais de quatro influências por vértice."
            )
            require(
                "TEXCOORD_0" in attrs,
                "Primitiva exportada sem UV."
            )

    animations = data["animations"]
    actual_names = [a.get("name", "") for a in animations]
    expected = set(DURACOES)

    require(
        len(animations) == len(expected)
        and set(actual_names) == expected,
        f"Actions exportadas incorretamente. "
        f"Esperado {sorted(expected)}, recebido {actual_names}."
    )

    accessors = data.get("accessors", [])

    for animation in animations:
        name = animation["name"]
        channels = animation.get("channels", [])
        samplers = animation.get("samplers", [])

        require(
            channels and samplers,
            f"Animação {name} sem canais ou amostradores."
        )

        starts = []
        ends = []

        for sampler in samplers:
            acc = accessors[sampler["input"]]
            require(
                acc.get("count", 0) >= 1,
                f"Amostrador vazio em {name}."
            )

            if "min" in acc and "max" in acc:
                starts.append(float(acc["min"][0]))
                ends.append(float(acc["max"][0]))

        require(starts and ends, f"Sem tempos verificáveis em {name}.")

        duration = max(ends) - min(starts)
        expected_duration = DURACOES[name] / FPS

        require(
            abs(duration - expected_duration) < 0.002,
            f"Duração incorreta em {name}: {duration:.6f} s, "
            f"esperado {expected_duration:.6f} s."
        )

        paths = {
            channel["target"]["path"]
            for channel in channels
        }

        require(
            "rotation" in paths,
            f"Animação {name} sem rotações."
        )

        if name == "anda":
            require(
                "translation" in paths,
                "A caminhada perdeu o deslocamento da raiz."
            )

        log(
            f"GLB verificado: {name}, "
            f"{duration:.3f} s, {len(channels)} canais."
        )

    log(
        f"GLB com {len(joint_names)} juntas, "
        f"{len(data['images'])} imagens incorporadas."
    )


def export_glb(obj, rig, output, actions):
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = max(DURACOES.values())
    scene.frame_set(0)

    select_action(rig, None, 0)

    ad = rig.animation_data
    ad.action = None
    ad.use_nla = True

    # Uma Action por faixa com o mesmo nome permite que o modo
    # ACTIONS identifique as animações do mesmo objeto armature.
    for track in ad.nla_tracks:
        track.mute = False

    activate(rig)
    obj.select_set(True)

    op = bpy.ops.export_scene.gltf
    props = operator_properties(op)

    required = {
        "filepath",
        "export_format",
        "use_selection",
        "export_animations",
        "export_animation_mode",
        "export_skins",
        "export_force_sampling",
    }

    require(
        required.issubset(props),
        f"Exportador glTF sem as propriedades necessárias: "
        f"{sorted(required - set(props))}"
    )

    mode_items = {
        item.identifier
        for item in props["export_animation_mode"].enum_items
    }

    require(
        "ACTIONS" in mode_items,
        "O exportador não oferece export_animation_mode='ACTIONS'."
    )

    temp = output.with_name(
        output.stem + f".temporario_{os.getpid()}.glb"
    )

    require(
        not temp.exists(),
        f"Arquivo temporário já existe: {temp}"
    )

    kwargs = {
        "filepath": str(temp),
        "export_format": "GLB",
        "use_selection": True,
        "export_animations": True,
        "export_animation_mode": "ACTIONS",
        "export_skins": True,
        "export_force_sampling": True,
    }

    optional = {
        "check_existing": False,
        "export_yup": True,
        "export_texcoords": True,
        "export_normals": True,
        "export_materials": "EXPORT",
        "export_image_format": "AUTO",
        "export_all_influences": False,
        "export_influence_nb": 4,
        "export_apply": False,
        "export_frame_range": False,
        "export_frame_step": 1,
        "export_current_frame": False,
        "export_def_bones": False,
        "export_reset_pose_bones": True,
        "export_optimize_animation_size": False,
        "export_anim_slide_to_zero": True,
        "export_cameras": False,
        "export_lights": False,
        "export_morph": False,
        "export_extras": False,
    }

    for key, value in optional.items():
        if key in props:
            prop = props[key]
            if prop.type == "ENUM":
                items = {item.identifier for item in prop.enum_items}
                if value not in items:
                    continue
            kwargs[key] = value

    log("Exportando GLB com skins e Actions separadas.")

    try:
        result = op(**kwargs)
        check_operator(result, "exportação GLB")

        require(
            temp.is_file() and temp.stat().st_size > 1024,
            "O exportador não produziu um GLB válido."
        )

        expected_bones = [
            b.name for b in rig.data.bones if b.use_deform
        ]

        validate_glb(temp, expected_bones)
        os.replace(temp, output)

    finally:
        ad.use_nla = False
        ad.action = None
        reset_pose(rig)
        scene.frame_set(0)
        bpy.context.view_layer.update()

    log(f"GLB salvo: {output}")


# ============================================================
# FOTOGRAFIA EM CYCLES
# ============================================================

def point_at(obj, target):
    direction = vec(target) - obj.location
    require(direction.length > 0.0, "Direção de câmera ou luz nula.")
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_area_light(name, position, target, color, energy, size):
    data = bpy.data.lights.new(name=name, type="AREA")
    data.energy = float(energy)
    data.color = tuple(float(x) for x in color)
    data.shape = "DISK"
    data.size = float(size)

    light = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(light)
    light.location = vec(position)
    point_at(light, target)
    return light


def setup_render(bounds):
    scene = bpy.context.scene

    try:
        scene.render.engine = "CYCLES"
    except Exception as exc:
        raise RuntimeError(
            "Cycles não está disponível nesta instalação do Blender."
        ) from exc

    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True

    if hasattr(scene.cycles, "use_adaptive_sampling"):
        scene.cycles.use_adaptive_sampling = False

    if hasattr(scene.cycles, "max_bounces"):
        scene.cycles.max_bounces = 5
    if hasattr(scene.cycles, "diffuse_bounces"):
        scene.cycles.diffuse_bounces = 2
    if hasattr(scene.cycles, "glossy_bounces"):
        scene.cycles.glossy_bounces = 2

    scene.render.threads_mode = "FIXED"
    scene.render.threads = THREADS

    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0

    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.quality = 94
    scene.render.use_file_extension = True
    scene.render.film_transparent = False
    scene.render.use_persistent_data = True

    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    world = bpy.data.worlds.new("Estudio_Azul_Acinzentado")
    scene.world = world
    world.use_nodes = True

    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    background = nodes.new("ShaderNodeBackground")
    background.inputs["Color"].default_value = (
        0.225, 0.310, 0.410, 1.0
    )
    background.inputs["Strength"].default_value = 0.70

    output = nodes.new("ShaderNodeOutputWorld")
    links.new(background.outputs["Background"], output.inputs["Surface"])

    # Piso criado somente depois da exportação.
    check_operator(
        bpy.ops.mesh.primitive_plane_add(
            size=200.0,
            enter_editmode=False,
            align="WORLD",
            location=(0.0, 0.0, -0.0007)
        ),
        "criação do piso fotográfico"
    )

    floor = bpy.context.object
    floor.name = "Estudio_Piso"

    material = bpy.data.materials.new("Estudio_Azul_Fosco")
    material.use_nodes = True

    bsdf = next(
        (
            n for n in material.node_tree.nodes
            if n.type == "BSDF_PRINCIPLED"
        ),
        None
    )
    require(bsdf is not None, "Não foi criado o material do piso.")

    bsdf.inputs["Base Color"].default_value = (
        0.155, 0.235, 0.320, 1.0
    )
    bsdf.inputs["Roughness"].default_value = 0.92

    floor.data.materials.append(material)

    camera_data = bpy.data.cameras.new("Camera_Fotografias")
    camera = bpy.data.objects.new("Camera_Fotografias", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    camera_data.type = "ORTHO"
    camera_data.clip_start = 0.01
    camera_data.clip_end = 200.0

    lower = np.min(np.vstack([b[0] for b in bounds]), axis=0)
    upper = np.max(np.vstack([b[1] for b in bounds]), axis=0)

    target = (lower + upper) * 0.5
    target[2] = max(target[2], 0.060)

    add_area_light(
        "Luz_Quente_Lateral",
        np.array([-1.45, -1.20, 1.55]),
        target,
        (1.0, 0.72, 0.48),
        105.0,
        1.25
    )

    add_area_light(
        "Luz_Fria_Contra",
        np.array([1.12, 0.95, 1.35]),
        target,
        (0.42, 0.67, 1.0),
        125.0,
        1.05
    )

    add_area_light(
        "Luz_Preenchimento",
        np.array([0.45, -1.6, 0.75]),
        target,
        (0.78, 0.87, 1.0),
        24.0,
        1.65
    )

    return camera


def frame_camera(camera, points, azimuth, elevation, padding=1.17):
    """
    Enquadramento ortográfico calculado sobre os vértices deformados.
    Todo o animal deve caber na imagem, inclusive a pinça erguida.
    """
    direction = np.array([
        math.sin(azimuth) * math.cos(elevation),
        -math.cos(azimuth) * math.cos(elevation),
        math.sin(elevation)
    ])

    center = (points.min(axis=0) + points.max(axis=0)) * 0.5

    camera.location = vec(center + 3.0 * direction)
    point_at(camera, center)
    bpy.context.view_layer.update()

    r = np.asarray(camera.matrix_world.to_3x3(), dtype=np.float64)
    projected = (points - center) @ r

    lo = projected.min(axis=0)
    hi = projected.max(axis=0)

    correction = (
        r[:, 0] * (lo[0] + hi[0]) * 0.5
        + r[:, 1] * (lo[1] + hi[1]) * 0.5
    )

    camera.location = vec(center + correction + 3.0 * direction)

    aspect = 640.0 / 480.0
    required_width = max(
        float(hi[0] - lo[0]),
        float(hi[1] - lo[1]) * aspect
    )

    camera.data.ortho_scale = max(0.15, required_width * padding)

    bpy.context.view_layer.update()


def render_jpeg(path):
    scene = bpy.context.scene
    scene.render.filepath = str(path)

    log(f"Renderizando {path.name}")

    result = bpy.ops.render.render(write_still=True)
    check_operator(result, f"renderização de {path.name}")

    require(
        path.is_file() and path.stat().st_size > 1024,
        f"JPEG ausente ou incompleto: {path}"
    )

    with open(path, "rb") as file:
        require(
            file.read(2) == b"\xff\xd8",
            f"O arquivo {path.name} não é um JPEG válido."
        )


def photograph(obj, rig, actions, photos, bounds):
    camera = setup_render(bounds)

    # Repouso do escaneamento, com sua assimetria original.
    select_action(rig, None, 0)
    points = evaluated_points(obj)

    frame_camera(
        camera, points,
        azimuth=0.0,
        elevation=math.radians(7.0)
    )
    render_jpeg(photos / "repouso_1.jpg")

    for name, frames in RENDER_VIEWS.items():
        action = actions[name]

        for number, frame in enumerate(frames, 1):
            select_action(rig, action, frame)
            points = evaluated_points(obj)

            if name == "larga":
                azimuth = math.radians(-29.0)
                elevation = math.radians(15.0)
            elif name == "doente":
                azimuth = math.radians(22.0)
                elevation = math.radians(17.0)
            elif name == "vira":
                azimuth = math.radians(0.0)
                elevation = math.radians(19.0)
            elif name == "anda":
                azimuth = math.radians(12.0)
                elevation = math.radians(13.0)
            else:
                azimuth = math.radians(-17.0)
                elevation = math.radians(12.0)

            frame_camera(camera, points, azimuth, elevation)
            render_jpeg(photos / f"{name}_{number}.jpg")

    select_action(rig, None, 0)

    expected = [photos / "repouso_1.jpg"]
    expected.extend(
        photos / f"{name}_{i}.jpg"
        for name in DURACOES
        for i in (1, 2, 3)
    )

    require(
        len(expected) == 16 and all(p.is_file() for p in expected),
        "O conjunto de dezesseis fotografias está incompleto."
    )

    log("Dezesseis fotografias concluídas.")


# ============================================================
# RELATÓRIO
# ============================================================

def save_report(photos, obj, rig, limbs, animation_report, component_count,
                weights, scale, bind_center, stride):
    sums = weights.sum(axis=1)

    report = {
        "blender": bpy.app.version_string,
        "fps": FPS,
        "vertices": len(obj.data.vertices),
        "arestas": len(obj.data.edges),
        "faces": len(obj.data.polygons),
        "componentes_conexas": component_count,
        "largura_entre_pontas": 1.0,
        "escala_final_sobre_normalizacao_provisoria": float(scale),
        "centro_corpo_repouso": bind_center.tolist(),
        "deslocamento_lateral_por_ciclo": float(stride),
        "pesos": {
            "soma_minima": float(sums.min()),
            "soma_maxima": float(sums.max()),
            "influencias_maximas": int(
                np.max(np.count_nonzero(weights > 0.0, axis=1))
            ),
        },
        "ossos": {
            b.name: {
                "cabeca": list(b.head_local),
                "cauda": list(b.tail_local),
                "pai": b.parent.name if b.parent else None,
                "deforma": bool(b.use_deform),
            }
            for b in rig.data.bones
        },
        "membros": {
            l.name: {
                "tipo": l.kind,
                "lado_x": int(l.side),
                "vertices": int(np.count_nonzero(l.mask)),
                "comprimentos": l.lengths.tolist(),
                "dedo_movel": bool(l.finger is not None),
                "grupo_passada": int(l.group) if l.kind == "leg" else None,
                "extremidade_vertice": int(l.tip),
            }
            for l in limbs
        },
        "animacoes": animation_report,
        "observacoes": [
            "A pose de repouso mantém as pontas desniveladas do escaneamento.",
            "As poses animadas usam IK para apoio das patas.",
            "A caminhada fecha em coordenadas relativas à raiz.",
            "A translação acumulada da raiz representa uma passada lateral.",
            "A detecção de membros e dedos é geométrica e heurística.",
        ],
    }

    path = photos / "relatorio.json"
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            report, file,
            ensure_ascii=False,
            indent=2,
            allow_nan=False
        )

    log(f"Relatório salvo: {path}")


# ============================================================
# EXECUÇÃO
# ============================================================

def main():
    source, output, photos = parse_args()

    require(
        bpy.app.version[:2] == (4, 2),
        f"Este script foi preparado para Blender 4.2.3. "
        f"Versão encontrada: {bpy.app.version_string}"
    )

    if bpy.app.version[:3] != (4, 2, 3):
        log(
            f"AVISO: versão {bpy.app.version_string}. "
            "A referência solicitada é 4.2.3."
        )

    require(
        bpy.app.background,
        "Execute em modo background com blender -b."
    )

    log("=" * 64)
    log("INÍCIO DO RIG PROCEDURAL")
    log("Blender:", bpy.app.version_string)
    log("Entrada:", source)
    log("Saída:", output)
    log("Fotografias:", photos)
    log("=" * 64)

    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.render.threads_mode = "FIXED"
    scene.render.threads = THREADS
    scene.frame_start = 0
    scene.frame_end = 120
    scene.frame_set(0)

    obj = import_and_join(source)
    comps = remove_calibration(obj)

    raw = mesh_coords(obj.data)
    edges = mesh_edges(obj.data)

    main_points = raw[comps[0]]
    provisional_width = float(np.ptp(main_points[:, 0]))

    require(
        provisional_width > 0.0,
        "Largura provisória nula."
    )

    # Normalização temporária para manter os parâmetros geométricos
    # independentes da unidade física do escaneamento.
    provisional_origin = (
        main_points.min(axis=0) + main_points.max(axis=0)
    ) * 0.5

    p = (raw - provisional_origin) / provisional_width

    graph = SurfaceGraph(p, edges, comps)

    log(
        f"Grafo de superfície: {graph.n} vértices, "
        f"{len(edges)} arestas, "
        f"aresta mediana {graph.median_edge:.7f}"
    )

    center, radii, core, visible = estimate_body(
        obj.data, p, graph
    )

    p = p - center
    graph.p = p

    limbs, d_body, body_prev = choose_extremities(
        graph, p, radii, core
    )

    for limb in limbs:
        extract_centerline(
            graph, p, limb, d_body, core
        )

    name_and_validate_limbs(limbs)

    fields, labels = classify_surface(
        graph, limbs, core, d_body
    )

    for limb in limbs:
        if limb.kind == "arm":
            detect_finger(graph, p, limb)

    p, radii, center_bind, scale = normalize_anatomy(
        obj, p, limbs, radii
    )

    rig, rest_rot = build_armature(
        obj, limbs, center_bind, radii
    )

    weights, names, weight_index = compute_weights(
        obj, graph, p, limbs, fields, labels, scale
    )

    bpy.context.view_layer.update()
    validate_rest(obj, rig)

    height, underside = prepare_feet(
        limbs, p, radii, labels
    )
    stride = prepare_stride(limbs, height)

    actions = {}
    contact_records = {}

    for name, duration in DURACOES.items():
        action, contacts = create_action(
            name,
            duration,
            rig,
            rest_rot,
            limbs,
            p,
            weights,
            names,
            center_bind,
            height,
            underside,
            stride,
            labels
        )

        actions[name] = action
        contact_records[name] = contacts

    add_nla(rig, actions)

    require(
        set(actions) == set(DURACOES),
        "Quantidade ou nomes de Actions incorretos."
    )

    deformation_report, bounds = audit_animations(
        obj, rig, actions, contact_records, limbs
    )

    save_report(
        photos,
        obj,
        rig,
        limbs,
        deformation_report,
        len(comps),
        weights,
        scale,
        center_bind,
        stride
    )

    export_glb(obj, rig, output, actions)

    # Câmera, luzes e piso são criados somente após o GLB estar
    # exportado e validado.
    photograph(obj, rig, actions, photos, bounds)

    log("=" * 64)
    log("PROCESSAMENTO CONCLUÍDO")
    log(f"Vértices: {len(obj.data.vertices)}")
    log(f"Faces: {len(obj.data.polygons)}")
    log(f"Componentes conexas: {len(comps)}")
    log(f"Ossos: {len(rig.data.bones)}")
    log(f"Actions: {', '.join(actions)}")
    log(f"GLB: {output}")
    log(f"Fotos e relatório: {photos}")
    log("=" * 64)


if __name__ == "__main__":
    try:
        main()

    except Exception as exc:
        sys.stderr.write("\n")
        sys.stderr.write("=" * 72 + "\n")
        sys.stderr.write("ERRO NO RIG DO CARANGUEJO\n")
        sys.stderr.write(str(exc) + "\n")
        sys.stderr.write("=" * 72 + "\n")
        traceback.print_exc(file=sys.stderr)
        sys.stderr.flush()
        sys.stdout.flush()

        # A chamada fornecida pelo usuário não inclui
        # --python-exit-code. Uma exceção Python isolada pode deixar
        # o processo Blender terminar com código zero.
        if bpy.app.background:
            os._exit(1)
        raise
