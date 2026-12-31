#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Pinguim-africano — preparação, rig, animações e exportação.
Blender 4.2.3, modo background.

Uso:
    blender -b -P pinguim.py -- entrada.glb saida.glb pasta_fotos

Dependências:
    bpy, bmesh, mathutils, numpy e biblioteca padrão.

Convenções:
    Z para cima.
    Frente em -Y.
    Esquerda anatômica em +X.
    Altura final de uma unidade.
    Quaternions de animação em coordenadas locais dos ossos.

O processamento foi pensado para uma digitalização de aproximadamente
47 mil triângulos, com uma textura de cor e coordenadas UV por canto.
"""

import os

# Evita que bibliotecas numéricas disputem todos os núcleos com o Blender.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import math
import json
import struct
import time
import traceback
from pathlib import Path
from collections import defaultdict

import bpy
import bmesh
import numpy as np

from mathutils import Vector, Matrix, Quaternion, Euler


# =====================================================================
# CONFIGURAÇÃO
# =====================================================================

FPS = 30
ALTURA_FINAL = 1.0
NUCLEOS = 4

AMOSTRAS = 24
RES_X = 640
RES_Y = 480

# Todas as distâncias desta seção são relativas à altura do objeto.
SOLDA_REL = 0.000035

# Detecção da tábua.
TABUA_BUSCA_Z = 0.225
TABUA_NORMAL_MIN = 0.76
TABUA_TOL_PLANO = 0.0045
TABUA_BANDA_COR = 0.018
TABUA_PROFUNDIDADE_PE = 0.0035
TABUA_ALTURA_LIVRE = 0.012
TABUA_REFINO_ARESTA = 0.005
TABUA_REFINO_PASSOS = 4
TABUA_MAX_TRIANGULOS = 650000

# Limites de luminância da textura.
# O limiar efetivamente usado é adaptado à cor da madeira.
MADEIRA_LUMINANCIA_MIN = 0.115
PE_PRETO_MIN = 0.045
PE_PRETO_MAX = 0.39

# Correção da cabeça.
PESCOCO_INICIO = 0.625
PESCOCO_FIM = 0.825
CABECA_INICIO = 0.805
CABECA_GIRO_MIN_GRAUS = 35.0
CABECA_GIRO_MAX_GRAUS = 125.0

# Faixa peitoral.
FAIXA_Z_MIN = 0.485
FAIXA_Z_MAX = 0.750
FAIXA_Z_ESPERADO = 0.645
FAIXA_DESVIO_MAX = 0.105
FAIXA_MEIA_ALTURA = 0.040

# Pesos.
PESOS_SUAVIZACAO = 5
PESOS_MISTURA = 0.43
PESOS_EPS = 1.0e-7
PESOS_MAX = 4

# As razões elevadas são relatadas. Só valores extremos interrompem
# o processamento, pois uma aresta minúscula pode exagerar a razão.
ESTICAMENTO_AVISO = 1.40
ESTICAMENTO_ABORTAR_P999 = 3.50

ANIMACOES = {
    "parado": 120,
    "anda": 30,
    "abriga": 75,
    "nega": 45,
    "canta": 90,
}

CICLOS = {"parado", "anda", "canta"}

FOTOS = {
    "parado": (0.18, 0.46, 0.79),
    "anda": (0.10, 0.38, 0.68),
    "abriga": (0.22, 0.58, 0.92),
    "nega": (0.15, 0.58, 0.92),
    "canta": (0.15, 0.48, 0.77),
}

PI = math.pi
TAU = 2.0 * PI
RAD = PI / 180.0

INICIO = time.perf_counter()


# =====================================================================
# INFRAESTRUTURA
# =====================================================================

class ErroRig(RuntimeError):
    pass


def exigir(condicao, mensagem):
    if not bool(condicao):
        raise ErroRig(mensagem)


def log(mensagem=""):
    tempo = time.perf_counter() - INICIO
    print(f"[{tempo:8.1f}s] {mensagem}", flush=True)


def aviso(mensagem):
    log("AVISO — " + str(mensagem))


def argumentos():
    exigir(
        "--" in sys.argv,
        "Use blender -b -P script.py -- entrada.glb saida.glb pasta_fotos"
    )

    args = sys.argv[sys.argv.index("--") + 1:]

    exigir(
        len(args) == 3,
        "São necessários exatamente três argumentos após --."
    )

    entrada = Path(args[0]).expanduser().resolve()
    saida = Path(args[1]).expanduser().resolve()
    fotos = Path(args[2]).expanduser().resolve()

    exigir(entrada.is_file(), f"Entrada inexistente: {entrada}")
    exigir(entrada.suffix.lower() == ".glb", "A entrada precisa ser GLB.")
    exigir(saida.suffix.lower() == ".glb", "A saída precisa ser GLB.")

    variante = saida.with_name(saida.stem + "_faixa.glb")

    exigir(
        entrada not in {saida, variante},
        "A saída não pode sobrescrever o GLB de entrada."
    )

    saida.parent.mkdir(parents=True, exist_ok=True)
    fotos.mkdir(parents=True, exist_ok=True)

    return entrada, saida, variante, fotos


def verificar_blender():
    versao = bpy.app.version

    exigir(
        versao[:2] == (4, 2),
        f"Este script foi preparado para Blender 4.2.x. Versão atual: {versao}"
    )

    if versao != (4, 2, 3):
        aviso(f"Versão atual {versao}. A versão alvo é 4.2.3.")

    exigir(
        bpy.app.background,
        "Execute o Blender com -b, em modo background."
    )

    exigir(
        hasattr(bpy.ops.import_scene, "gltf"),
        "O importador glTF não está disponível."
    )

    exigir(
        hasattr(bpy.ops.export_scene, "gltf"),
        "O exportador glTF não está disponível."
    )

    exigir(
        bpy.app.build_options.cycles,
        "Esta instalação do Blender não contém Cycles."
    )


def ativar(obj):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    bpy.ops.object.select_all(action='DESELECT')

    obj.hide_set(False)
    obj.hide_viewport = False
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def vetor(v):
    return Vector(tuple(float(x) for x in v))


def array_v(v):
    return np.asarray(tuple(v), dtype=np.float64)


def smooth(a, b, x):
    exigir(b > a, "Intervalo de interpolação inválido.")
    t = np.clip((np.asarray(x) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def suave(a, b, x):
    t = min(1.0, max(0.0, (float(x) - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def normalizar(v):
    d = np.linalg.norm(v)
    exigir(d > 1.0e-12, "Vetor anatômico degenerado.")
    return v / d


def ler_vertices(mesh):
    p = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", p)
    return p.reshape((-1, 3)).astype(np.float64)


def escrever_vertices(mesh, p):
    p = np.asarray(p, dtype=np.float32)

    exigir(
        p.shape == (len(mesh.vertices), 3),
        "Quantidade de coordenadas incompatível com a malha."
    )

    exigir(np.isfinite(p).all(), "Coordenadas não finitas.")

    mesh.vertices.foreach_set("co", p.ravel())
    mesh.update()


def ler_arestas(mesh):
    e = np.empty(len(mesh.edges) * 2, dtype=np.int32)
    mesh.edges.foreach_get("vertices", e)
    return e.reshape((-1, 2))


def geometria_triangulos(p, f):
    a = p[f[:, 0]]
    b = p[f[:, 1]]
    c = p[f[:, 2]]

    cruz = np.cross(b - a, c - a)
    norma = np.linalg.norm(cruz, axis=1)
    normal = cruz / np.maximum(norma[:, None], 1.0e-20)

    return (a + b + c) / 3.0, normal, norma * 0.5


def componentes(n, arestas, mascara=None):
    """
    Componentes conexos por união e busca com compressão de caminhos.
    Vértices fora da máscara recebem o identificador -1.
    """

    if mascara is None:
        mascara = np.ones(n, dtype=bool)
    else:
        mascara = np.asarray(mascara, dtype=bool)

    pai = np.arange(n, dtype=np.int32)
    tamanho = np.ones(n, dtype=np.int32)

    def raiz(a):
        while pai[a] != a:
            pai[a] = pai[pai[a]]
            a = pai[a]
        return a

    validas = arestas[
        mascara[arestas[:, 0]] & mascara[arestas[:, 1]]
    ]

    for a, b in validas:
        a = raiz(int(a))
        b = raiz(int(b))

        if a == b:
            continue

        if tamanho[a] < tamanho[b]:
            a, b = b, a

        pai[b] = a
        tamanho[a] += tamanho[b]

    ids = np.full(n, -1, dtype=np.int32)

    ativos = np.flatnonzero(mascara)

    for i in ativos:
        ids[i] = raiz(int(i))

    if len(ativos) == 0:
        return ids, np.empty(0, dtype=np.int64)

    _, inverso, contagens = np.unique(
        ids[ativos], return_inverse=True, return_counts=True
    )

    ids[ativos] = inverso
    return ids, contagens


def arestas_das_faces(f):
    e = np.concatenate(
        (f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]),
        axis=0
    )

    e.sort(axis=1)
    return np.unique(e, axis=0)


def compactar(p, f, uv):
    usados, inverso = np.unique(f.ravel(), return_inverse=True)
    return p[usados], inverso.reshape((-1, 3)).astype(np.int32), uv


# =====================================================================
# IMPORTAÇÃO E TEXTURA
# =====================================================================

def localizar_imagem(material):
    exigir(material is not None, "Foi encontrado um material vazio.")
    exigir(material.use_nodes, "O material não utiliza nós.")

    arvore = material.node_tree

    principled = [
        n for n in arvore.nodes if n.type == 'BSDF_PRINCIPLED'
    ]

    exigir(
        len(principled) >= 1,
        f"Material {material.name} sem Principled BSDF."
    )

    entrada = principled[0].inputs.get("Base Color")

    exigir(
        entrada is not None and entrada.is_linked,
        f"Material {material.name} sem textura ligada à cor base."
    )

    visitados = set()
    encontrados = []

    def percorrer(no):
        if no.as_pointer() in visitados:
            return

        visitados.add(no.as_pointer())

        if no.type == 'TEX_IMAGE' and no.image is not None:
            encontrados.append(no)
            return

        for socket in no.inputs:
            for link in socket.links:
                percorrer(link.from_node)

    for link in entrada.links:
        percorrer(link.from_node)

    exigir(
        len(encontrados) == 1,
        "A cor base precisa depender de uma única imagem inequívoca."
    )

    no = encontrados[0]

    vetor_uv = no.inputs.get("Vector")

    if vetor_uv and vetor_uv.is_linked:
        origem = vetor_uv.links[0].from_node

        exigir(
            origem.type in {'UVMAP', 'TEX_COORD'},
            "A textura usa transformação UV não suportada. "
            "É necessário incorporar essa transformação ao UV antes do rig."
        )

        if origem.type == 'TEX_COORD':
            exigir(
                vetor_uv.links[0].from_socket.name == "UV",
                "A textura de cor não utiliza coordenadas UV."
            )

    exigir(
        no.extension == 'REPEAT' or no.extension == 'EXTEND',
        "A textura usa um modo de repetição UV não suportado."
    )

    return no, no.image


class Textura:
    def __init__(self, no, imagem):
        self.imagem = imagem
        self.nome_no = no.name
        self.repetir = no.extension == 'REPEAT'

        self.w = int(imagem.size[0])
        self.h = int(imagem.size[1])

        exigir(
            self.w >= 16 and self.h >= 16,
            f"Imagem de cor inválida: {imagem.name}"
        )

        exigir(
            self.w * self.h <= 100_000_000,
            "A textura excede o limite de memória previsto pelo script."
        )

        exigir(
            imagem.source == 'FILE' or imagem.source == 'GENERATED',
            "Texturas UDIM, sequências e filmes não são aceitos."
        )

        pixels = np.empty(self.w * self.h * 4, dtype=np.float32)

        exigir(
            len(imagem.pixels) == len(pixels),
            "Não foi possível ler a textura em RGBA."
        )

        imagem.pixels.foreach_get(pixels)
        self.rgba = pixels.reshape((self.h, self.w, 4))

        exigir(
            np.isfinite(self.rgba).all(),
            "A imagem contém valores de cor não finitos."
        )

        log(f"Textura de cor: {imagem.name}, {self.w} × {self.h}")

    def amostrar(self, uv):
        uv = np.asarray(uv, dtype=np.float64)

        if self.repetir:
            uv = uv - np.floor(uv)
        else:
            uv = np.clip(uv, 0.0, 1.0)

        x = uv[..., 0] * self.w - 0.5
        y = uv[..., 1] * self.h - 0.5

        ix = np.floor(x).astype(np.int64)
        iy = np.floor(y).astype(np.int64)

        fx = (x - ix)[..., None]
        fy = (y - iy)[..., None]

        if self.repetir:
            x0 = ix % self.w
            x1 = (ix + 1) % self.w
            y0 = iy % self.h
            y1 = (iy + 1) % self.h
        else:
            x0 = np.clip(ix, 0, self.w - 1)
            x1 = np.clip(ix + 1, 0, self.w - 1)
            y0 = np.clip(iy, 0, self.h - 1)
            y1 = np.clip(iy + 1, 0, self.h - 1)

        a = self.rgba[y0, x0, :3]
        b = self.rgba[y0, x1, :3]
        c = self.rgba[y1, x0, :3]
        d = self.rgba[y1, x1, :3]

        return (
            (a * (1.0 - fx) + b * fx) * (1.0 - fy)
            + (c * (1.0 - fx) + d * fx) * fy
        )


def luminancia(rgb):
    return (
        rgb[..., 0] * 0.2126
        + rgb[..., 1] * 0.7152
        + rgb[..., 2] * 0.0722
    )


def triangulos_uv(mesh):
    mesh.calc_loop_triangles()

    n = len(mesh.loop_triangles)

    exigir(n > 0, "A malha não contém triângulos.")

    f = np.empty(n * 3, dtype=np.int32)
    loops = np.empty(n * 3, dtype=np.int32)

    mesh.loop_triangles.foreach_get("vertices", f)
    mesh.loop_triangles.foreach_get("loops", loops)

    f = f.reshape((-1, 3))
    loops = loops.reshape((-1, 3))

    camada = mesh.uv_layers.active

    exigir(camada is not None, "A malha não possui coordenadas UV.")

    coords = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    camada.data.foreach_get("uv", coords)

    uv = coords.reshape((-1, 2))[loops].astype(np.float64)

    exigir(np.isfinite(uv).all(), "Coordenadas UV não finitas.")

    return f, uv


def importar(arquivo):
    log("Importando GLB e aplicando as transformações globais.")

    bpy.ops.wm.read_factory_settings(use_empty=True)

    resultado = bpy.ops.import_scene.gltf(filepath=str(arquivo))

    exigir('FINISHED' in resultado, "O importador glTF falhou.")

    bpy.context.view_layer.update()

    objetos = [o for o in bpy.context.scene.objects if o.type == 'MESH']

    exigir(objetos, "Nenhuma malha foi encontrada no GLB.")

    ps = []
    fs = []
    uvs = []

    material = None
    imagem_principal = None
    no_principal = None
    nome_uv = None
    deslocamento = 0

    depsgraph = bpy.context.evaluated_depsgraph_get()

    for obj in objetos:
        avaliado = obj.evaluated_get(depsgraph)
        mesh = avaliado.to_mesh(
            preserve_all_data_layers=True,
            depsgraph=depsgraph
        )

        try:
            if len(mesh.polygons) == 0:
                continue

            exigir(
                mesh.uv_layers.active is not None,
                f"Objeto {obj.name} sem UV."
            )

            usados = {poly.material_index for poly in mesh.polygons}

            for indice in usados:
                exigir(
                    indice < len(mesh.materials),
                    f"Índice de material inválido em {obj.name}."
                )

                mat = mesh.materials[indice]
                no, imagem = localizar_imagem(mat)

                if material is None:
                    material = mat
                    imagem_principal = imagem
                    no_principal = no
                    nome_uv = mesh.uv_layers.active.name
                else:
                    exigir(
                        imagem == imagem_principal and mat == material,
                        "A digitalização contém materiais de cor distintos. "
                        "Este script exige um material principal compartilhado."
                    )

                socket = no.inputs.get("Vector")

                if socket and socket.is_linked:
                    origem = socket.links[0].from_node

                    if origem.type == 'UVMAP' and origem.uv_map:
                        exigir(
                            origem.uv_map == mesh.uv_layers.active.name,
                            "O material utiliza uma camada UV diferente da ativa."
                        )

            p = ler_vertices(mesh)
            f, uv = triangulos_uv(mesh)

            matriz = np.asarray(avaliado.matrix_world, dtype=np.float64)
            p = p @ matriz[:3, :3].T + matriz[:3, 3]

            if np.linalg.det(matriz[:3, :3]) < 0.0:
                f = f[:, [0, 2, 1]]
                uv = uv[:, [0, 2, 1]]

            ps.append(p)
            fs.append(f + deslocamento)
            uvs.append(uv)

            deslocamento += len(p)

        finally:
            avaliado.to_mesh_clear()

    exigir(ps and material is not None, "Nenhuma geometria utilizável.")

    p = np.concatenate(ps, axis=0)
    f = np.concatenate(fs, axis=0).astype(np.int32)
    uv = np.concatenate(uvs, axis=0)

    exigir(np.isfinite(p).all(), "A malha importada contém valores inválidos.")
    exigir(len(f) > 3000, "A malha é pequena demais para esta análise.")

    textura = Textura(no_principal, imagem_principal)

    # Mantém as referências aos dados originais até construir a nova malha.
    material.use_fake_user = True
    imagem_principal.use_fake_user = True

    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    log(f"Entrada: {len(p):,} vértices e {len(f):,} triângulos.")
    log(f"Caixa mínima: {np.round(p.min(axis=0), 6)}")
    log(f"Caixa máxima: {np.round(p.max(axis=0), 6)}")

    return p, f, uv, material, textura, nome_uv


# =====================================================================
# MALHA, SOLDA E TOPOLOGIA
# =====================================================================

def criar_mesh(nome, p, f, uv, nome_uv):
    exigir(len(f) == len(uv), "Faces e UVs incompatíveis.")

    mesh = bpy.data.meshes.new(nome)

    mesh.from_pydata(p.tolist(), [], f.tolist())
    mesh.update(calc_edges=True)

    exigir(
        len(mesh.loops) == 3 * len(f),
        "A construção da malha alterou a quantidade de cantos."
    )

    camada = mesh.uv_layers.new(name=nome_uv, do_init=False)
    camada.data.foreach_set("uv", np.asarray(uv, dtype=np.float32).ravel())

    mesh.update()
    return mesh


def soldar(p, f, uv, nome_uv):
    altura = np.ptp(p[:, 2])

    exigir(altura > 1.0e-8, "O objeto não possui altura válida.")

    mesh = criar_mesh("Digitalizacao_temporaria", p, f, uv, nome_uv)
    bm = bmesh.new()

    try:
        bm.from_mesh(mesh)

        antes = len(bm.verts)

        bmesh.ops.remove_doubles(
            bm,
            verts=list(bm.verts),
            dist=float(altura * SOLDA_REL)
        )

        sem_faces = [v for v in bm.verts if not v.link_faces]

        if sem_faces:
            bmesh.ops.delete(bm, geom=sem_faces, context='VERTS')

        bm.normal_update()
        bm.to_mesh(mesh)
        mesh.update(calc_edges=True)

        p = ler_vertices(mesh)
        f, uv = triangulos_uv(mesh)

        log(f"Solda: {antes:,} → {len(p):,} vértices.")

    finally:
        bm.free()
        bpy.data.meshes.remove(mesh)

    _, _, area = geometria_triangulos(p, f)
    validas = area > altura * altura * 1.0e-13

    if not np.all(validas):
        aviso(f"Removidos {np.count_nonzero(~validas)} triângulos degenerados.")

    p, f, uv = compactar(p, f[validas], uv[validas])

    exigir(len(f) > 3000, "A solda eliminou geometria demais.")

    return p, f, uv


# =====================================================================
# DETECÇÃO DA TÁBUA
# =====================================================================

def detectar_tabua(p, f, uv, textura):
    log("Procurando o plano superior da tábua.")

    centro, normal, area = geometria_triangulos(p, f)

    zmin = float(p[:, 2].min())
    h = float(np.ptp(p[:, 2]))

    rgb = textura.amostrar(uv.mean(axis=1))
    lum = luminancia(rgb)

    horizontal = np.abs(normal[:, 2]) >= TABUA_NORMAL_MIN
    baixa = centro[:, 2] <= zmin + TABUA_BUSCA_Z * h

    # Favorece faces claras e levemente amareladas.
    madeira = (
        (lum >= MADEIRA_LUMINANCIA_MIN)
        & (rgb[:, 0] >= rgb[:, 2] * 0.92)
    )

    candidatas = horizontal & baixa & madeira

    exigir(
        np.count_nonzero(candidatas) >= 8,
        "Não foi possível identificar faces horizontais claras na base."
    )

    z = centro[candidatas, 2]
    pesos = area[candidatas] * (
        0.65 + 0.35 * np.maximum(normal[candidatas, 2], 0.0)
    )

    bins = np.linspace(zmin, zmin + TABUA_BUSCA_Z * h, 181)

    hist, limites = np.histogram(z, bins=bins, weights=pesos)
    hist = np.convolve(hist, [0.20, 0.60, 0.20], mode='same')

    exigir(hist.max() > 0.0, "Histograma da base vazio.")

    picos = []

    for i in range(1, len(hist) - 1):
        if (
            hist[i] >= hist[i - 1]
            and hist[i] >= hist[i + 1]
            and hist[i] >= 0.17 * hist.max()
        ):
            picos.append(i)

    if not picos:
        picos = [int(np.argmax(hist))]

    # Entre superfícies significativas e paralelas, a superior é a útil.
    indice = max(picos)
    z0 = 0.5 * (limites[indice] + limites[indice + 1])

    abc = np.array([0.0, 0.0, z0], dtype=np.float64)

    for passo in range(5):
        previsto = centro[:, 0] * abc[0] + centro[:, 1] * abc[1] + abc[2]
        residuo = centro[:, 2] - previsto

        tol = h * TABUA_TOL_PLANO * (1.7 if passo == 0 else 1.0)

        selecao = candidatas & (np.abs(residuo) <= tol)

        exigir(
            np.count_nonzero(selecao) >= 6,
            "O ajuste robusto do plano da madeira ficou sem amostras."
        )

        x = centro[selecao]

        A = np.column_stack((
            x[:, 0],
            x[:, 1],
            np.ones(len(x))
        ))

        w = np.sqrt(
            area[selecao]
            / (1.0 + (residuo[selecao] / tol) ** 2)
        )

        abc, _, posto, _ = np.linalg.lstsq(
            A * w[:, None],
            x[:, 2] * w,
            rcond=None
        )

        exigir(posto == 3, "Não há informação suficiente para ajustar a tábua.")

    a, b, c = abc

    inclinacao = math.degrees(math.atan(math.hypot(a, b)))

    exigir(
        inclinacao <= 10.0,
        f"O plano detectado está inclinado demais ({inclinacao:.2f}°)."
    )

    cobertura = float(area[selecao].sum() / (h * h))

    exigir(
        cobertura > 0.012,
        "A superfície plana encontrada é pequena demais para ser a tábua."
    )

    lum_madeira = float(np.median(lum[selecao]))

    limiar_preto = float(np.clip(
        lum_madeira * 0.49,
        PE_PRETO_MIN,
        PE_PRETO_MAX
    ))

    log(
        f"Tábua: z = {a:.6f}x + {b:.6f}y + {c:.6f}, "
        f"inclinação {inclinacao:.3f}°."
    )

    log(
        f"Luminância da madeira {lum_madeira:.4f}, "
        f"limiar escuro {limiar_preto:.4f}."
    )

    # Alinha fisicamente o plano com o chão.
    normal_plano = Vector((-float(a), -float(b), 1.0)).normalized()
    rot = normal_plano.rotation_difference(Vector((0.0, 0.0, 1.0)))

    r = np.asarray(rot.to_matrix(), dtype=np.float64)

    p = (p - np.array([0.0, 0.0, c])) @ r.T

    h_corpo = float(p[:, 2].max())

    exigir(
        0.65 * h <= h_corpo <= 1.20 * h,
        "O plano detectado não é compatível com a altura do animal."
    )

    # Normalização provisória. O ajuste exato é feito após o corte.
    p /= h_corpo

    return p, limiar_preto


# =====================================================================
# REFINAMENTO LOCAL SEM PERDER UV POR CANTO
# =====================================================================

def refinar_base(p, f, uv):
    """
    Subdivide arestas compartilhadas próximas ao chão.
    Cada triângulo interpola seu próprio UV, inclusive nas costuras.
    """

    for passo in range(TABUA_REFINO_PASSOS):
        z = p[f, 2]

        proximas = (
            (z.min(axis=1) < TABUA_BANDA_COR)
            & (z.max(axis=1) > -0.012)
        )

        if not np.any(proximas):
            break

        fc = f[proximas]

        candidatas = np.concatenate(
            (fc[:, [0, 1]], fc[:, [1, 2]], fc[:, [2, 0]]),
            axis=0
        )

        candidatas.sort(axis=1)
        candidatas = np.unique(candidatas, axis=0)

        comp = np.linalg.norm(
            p[candidatas[:, 0]] - p[candidatas[:, 1]], axis=1
        )

        marcadas = candidatas[comp > TABUA_REFINO_ARESTA]

        if len(marcadas) == 0:
            break

        exigir(
            len(f) + 3 * len(marcadas) < TABUA_MAX_TRIANGULOS,
            "O refinamento da tábua excederia o limite de triângulos."
        )

        base = len(p)

        meios = (
            p[marcadas[:, 0]] + p[marcadas[:, 1]]
        ) * 0.5

        p = np.concatenate((p, meios), axis=0)

        mapa = {
            (int(a), int(b)): base + i
            for i, (a, b) in enumerate(marcadas)
        }

        nf = []
        nu = []

        for tri, tuv in zip(f, uv):
            ids = [int(v) for v in tri]

            m = [
                mapa.get(tuple(sorted((ids[j], ids[(j + 1) % 3]))), -1)
                for j in range(3)
            ]

            quantidade = sum(v >= 0 for v in m)

            if quantidade == 0:
                nf.append(ids)
                nu.append(tuv)
                continue

            if quantidade == 3:
                a, b, c = ids
                ab, bc, ca = m

                ua, ub, uc = tuv
                uab = (ua + ub) * 0.5
                ubc = (ub + uc) * 0.5
                uca = (uc + ua) * 0.5

                nf.extend((
                    [a, ab, ca],
                    [ab, b, bc],
                    [ca, bc, c],
                    [ab, bc, ca],
                ))

                nu.extend((
                    [ua, uab, uca],
                    [uab, ub, ubc],
                    [uca, ubc, uc],
                    [uab, ubc, uca],
                ))

                continue

            if quantidade == 1:
                j = next(k for k in range(3) if m[k] >= 0)
            else:
                j = next(
                    k for k in range(3)
                    if m[k] >= 0 and m[(k + 1) % 3] >= 0
                )

            a, b, c = [ids[(j + k) % 3] for k in range(3)]
            ua, ub, uc = [tuv[(j + k) % 3] for k in range(3)]

            ab = m[j]
            uab = (ua + ub) * 0.5

            if quantidade == 1:
                nf.extend(([a, ab, c], [ab, b, c]))
                nu.extend(([ua, uab, uc], [uab, ub, uc]))
            else:
                bc = m[(j + 1) % 3]
                ubc = (ub + uc) * 0.5

                nf.extend((
                    [a, ab, c],
                    [ab, bc, c],
                    [ab, b, bc],
                ))

                nu.extend((
                    [ua, uab, uc],
                    [uab, ubc, uc],
                    [uab, ub, ubc],
                ))

        f = np.asarray(nf, dtype=np.int32)
        uv = np.asarray(nu, dtype=np.float64)

        log(
            f"Refinamento local {passo + 1}: "
            f"{len(marcadas):,} arestas, {len(f):,} triângulos."
        )

    return p, f, uv


def campo_de_corte(p, f, uv, textura, limiar):
    """
    Campo positivo no animal e negativo na madeira.

    A decisão cromática só domina dentro de uma banda estreita em Z.
    Acima dessa banda, a geometria permanece intacta.
    """

    z = p[:, 2]

    candidatos = (
        (p[f, 2].min(axis=1) < TABUA_BANDA_COR * 1.5)
        & (p[f, 2].max(axis=1) > -0.025)
    )

    ids = f[candidatos].ravel()
    rgb = textura.amostrar(uv[candidatos].reshape((-1, 2)))
    lum = luminancia(rgb)

    # A madeira tende a ser quente e clara.
    # O critério cromático é secundário à luminância.
    amarelado = np.maximum(0.0, rgb[:, 0] - rgb[:, 2])
    valor = lum + 0.18 * amarelado

    # O valor mínimo preserva o pé em vértices compartilhados com madeira.
    por_vertice = np.full(len(p), np.inf, dtype=np.float64)
    np.minimum.at(por_vertice, ids, valor)

    por_vertice[~np.isfinite(por_vertice)] = limiar * 2.0

    escuro = np.clip(
        (limiar - por_vertice) / max(limiar, 0.01),
        -1.0, 1.0
    )

    campo_cor = 0.0075 * escuro

    campo = np.minimum(
        z + TABUA_PROFUNDIDADE_PE,
        np.maximum(z - TABUA_ALTURA_LIVRE, campo_cor)
    )

    # Remove madeira clara mesmo quando a superfície contém ruído.
    campo[z > TABUA_BANDA_COR] = z[z > TABUA_BANDA_COR]
    campo[z < -TABUA_PROFUNDIDADE_PE] = (
        z[z < -TABUA_PROFUNDIDADE_PE] + TABUA_PROFUNDIDADE_PE
    )

    escuros_base = (
        (z > -0.004)
        & (z < 0.023)
        & (por_vertice < limiar)
    )

    exigir(
        np.count_nonzero(escuros_base) >= 12,
        "Não foram identificados pixels escuros suficientes nos pés."
    )

    log(f"Vértices escuros junto à base: {np.count_nonzero(escuros_base):,}")

    return campo


def recortar_campo(p, f, uv, campo):
    """
    Recorte de triângulos com interseções compartilhadas por aresta.
    O UV das interseções é calculado no espaço de cada face.
    """

    novos_p = p.tolist()
    novos_f = []
    novos_uv = []

    mapa = {}

    def intersecao(a, b, ua, ub):
        va = float(campo[a])
        vb = float(campo[b])

        if abs(va) < 1.0e-12:
            return a, ua

        if abs(vb) < 1.0e-12:
            return b, ub

        t = va / (va - vb)
        t = min(1.0, max(0.0, t))

        chave = (min(a, b), max(a, b))

        if chave not in mapa:
            ponto = p[a] + t * (p[b] - p[a])
            mapa[chave] = len(novos_p)
            novos_p.append(ponto.tolist())

        return mapa[chave], ua + t * (ub - ua)

    for tri, tuv in zip(f, uv):
        dentro = campo[tri] >= 0.0

        if np.all(dentro):
            novos_f.append(tri)
            novos_uv.append(tuv)
            continue

        if not np.any(dentro):
            continue

        pol = []

        for j in range(3):
            k = (j + 1) % 3

            a = int(tri[j])
            b = int(tri[k])

            ua = tuv[j]
            ub = tuv[k]

            if dentro[j]:
                pol.append((a, ua))

            if dentro[j] != dentro[k]:
                pol.append(intersecao(a, b, ua, ub))

        limpo = []

        for item in pol:
            if not limpo or limpo[-1][0] != item[0]:
                limpo.append(item)

        if len(limpo) > 1 and limpo[0][0] == limpo[-1][0]:
            limpo.pop()

        if len(limpo) < 3:
            continue

        for j in range(1, len(limpo) - 1):
            t = [limpo[0], limpo[j], limpo[j + 1]]
            novos_f.append([x[0] for x in t])
            novos_uv.append([x[1] for x in t])

    p = np.asarray(novos_p, dtype=np.float64)
    f = np.asarray(novos_f, dtype=np.int32)
    uv = np.asarray(novos_uv, dtype=np.float64)

    exigir(len(f) > 3000, "O corte removeu o animal junto com a base.")

    _, _, area = geometria_triangulos(p, f)

    validas = area > 1.0e-13

    p, f, uv = compactar(p, f[validas], uv[validas])

    log(f"Corte cromático: {len(mapa):,} interseções compartilhadas.")

    return p, f, uv


def remover_residuos(p, f, uv):
    e = arestas_das_faces(f)
    ids, contagens = componentes(len(p), e)

    exigir(len(contagens) > 0, "A malha ficou vazia após o corte.")

    principal = int(np.argmax(contagens))

    zmax = np.full(len(contagens), -np.inf)
    zmin = np.full(len(contagens), np.inf)

    np.maximum.at(zmax, ids, p[:, 2])
    np.minimum.at(zmin, ids, p[:, 2])

    manter = np.zeros(len(contagens), dtype=bool)
    manter[principal] = True

    exigir(
        zmax[principal] > 0.80,
        "O maior componente restante não parece ser o corpo do pinguim."
    )

    for i, quantidade in enumerate(contagens):
        if i == principal:
            continue

        # Mantém fragmentos anatômicos relevantes.
        # Fragmentos exclusivamente planos na altura da madeira são lixo.
        if (
            quantidade >= 25
            and zmax[i] > 0.040
            and zmax[i] - zmin[i] > 0.018
        ):
            manter[i] = True

    validas = manter[ids[f[:, 0]]]

    restantes = int(np.count_nonzero(manter))

    log(
        f"Componentes após a segmentação: {len(contagens)}. "
        f"Componentes preservados: {restantes}."
    )

    p, f, uv = compactar(p, f[validas], uv[validas])

    # Detecta uma possível placa residual extensa.
    centro, normal, area = geometria_triangulos(p, f)

    planos = (
        (centro[:, 2] < 0.018)
        & (np.abs(normal[:, 2]) > 0.94)
    )

    area_plana = float(area[planos].sum())

    exigir(
        area_plana < 0.125,
        f"Há uma superfície plana residual excessiva na base "
        f"({area_plana:.5f}). A remoção da tábua não foi segura."
    )

    return p, f, uv


def material_preto():
    mat = bpy.data.materials.new("sola_preta")
    mat.use_nodes = True

    shader = next(
        n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'
    )

    shader.inputs["Base Color"].default_value = (0.009, 0.008, 0.011, 1.0)
    shader.inputs["Roughness"].default_value = 0.77

    mat.diffuse_color = (0.009, 0.008, 0.011, 1.0)

    return mat


def fechar_solas(p, f, uv, material, nome_uv):
    log("Fechando as bordas de corte com material preto.")

    mesh = criar_mesh("Pinguim_Malha", p, f, uv, nome_uv)

    mesh.materials.append(material)
    mesh.materials.append(material_preto())

    bm = bmesh.new()

    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()

        bordas = [
            e for e in bm.edges
            if e.is_boundary
            and max(v.co.z for v in e.verts) < 0.024
        ]

        outras = [
            e for e in bm.edges
            if e.is_boundary
            and max(v.co.z for v in e.verts) >= 0.024
        ]

        if outras:
            aviso(
                f"A digitalização contém {len(outras)} arestas abertas "
                "fora da região das solas. Elas serão preservadas."
            )

        if bordas:
            adj = defaultdict(list)

            for e in bordas:
                a, b = e.verts
                adj[a].append(b)
                adj[b].append(a)

            irregulares = [v for v in adj if len(adj[v]) != 2]

            exigir(
                not irregulares,
                f"O contorno da sola possui {len(irregulares)} vértices "
                "com ramificações. Não é seguro fechar automaticamente."
            )

            visitados = set()
            aneis = []

            for inicio in adj:
                if inicio in visitados:
                    continue

                anel = []
                anterior = None
                atual = inicio

                while True:
                    exigir(
                        atual not in visitados,
                        "Contorno de sola autointersectado topologicamente."
                    )

                    visitados.add(atual)
                    anel.append(atual)

                    vizinhos = adj[atual]
                    proximo = (
                        vizinhos[0] if vizinhos[0] != anterior else vizinhos[1]
                    )

                    anterior, atual = atual, proximo

                    if atual == inicio:
                        break

                    exigir(
                        len(anel) <= len(adj),
                        "Falha ao percorrer o contorno da sola."
                    )

                exigir(len(anel) >= 3, "Contorno de sola degenerado.")
                aneis.append(anel)

            chao = min(-0.0038, min(v.co.z for v in adj) - 0.00035)

            criadas = 0

            for anel in aneis:
                baixos = []

                for v in anel:
                    novo = bm.verts.new((v.co.x, v.co.y, chao))
                    baixos.append(novo)

                n = len(anel)

                for i in range(n):
                    j = (i + 1) % n

                    face = bm.faces.new((
                        anel[i], anel[j], baixos[j], baixos[i]
                    ))

                    face.material_index = 1
                    criadas += 1

                borda_inferior = []

                for i in range(n):
                    j = (i + 1) % n
                    e = bm.edges.get((baixos[i], baixos[j]))

                    exigir(e is not None, "Falha ao criar a borda inferior.")
                    borda_inferior.append(e)

                resultado = bmesh.ops.holes_fill(
                    bm,
                    edges=borda_inferior,
                    sides=0
                )

                tampas = resultado.get("faces", [])

                exigir(tampas, "O Blender não conseguiu fechar uma sola.")

                for face in tampas:
                    face.material_index = 1
                    criadas += 1

                exigir(
                    all(not e.is_boundary for e in borda_inferior),
                    "Uma sola permaneceu aberta depois do preenchimento."
                )

            log(
                f"Solas: {len(aneis)} contornos, "
                f"{criadas} faces de fechamento."
            )

        else:
            aviso(
                "Não surgiram contornos abertos junto ao chão. "
                "Os pés parecem já estar fechados."
            )

        # so as tampas tem mais de tres lados; o resto ja e triangulo (BEAUTY em tudo derrubava o Blender)
        bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        grandes = [f for f in bm.faces if f.is_valid and len(f.verts) > 3]
        log(f"Triangulando {len(grandes)} faces com mais de tres lados.")
        if grandes:
            bmesh.ops.triangulate(bm, faces=grandes, quad_method='FIXED', ngon_method='EAR_CLIP')
        log("Triangulado.")
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.is_valid])
        log("Normais refeitas.")

        bm.normal_update()
        bm.to_mesh(mesh)

    finally:
        bm.free()

    mesh.update(calc_edges=True)

    exigir(mesh.uv_layers.active is not None, "O UV foi perdido no fechamento.")

    for poly in mesh.polygons:
        poly.use_smooth = poly.material_index == 0

    obj = bpy.data.objects.new("Pinguim", mesh)
    bpy.context.scene.collection.objects.link(obj)

    ativar(obj)

    return obj


# =====================================================================
# REFERÊNCIAS ANATÔMICAS E POSE NEUTRA
# =====================================================================

def centro_fatia(p, z0, z1, minimo=15):
    q = p[(p[:, 2] >= z0) & (p[:, 2] <= z1)]

    exigir(
        len(q) >= minimo,
        f"A fatia anatômica {z0:.3f}–{z1:.3f} está vazia."
    )

    lo = np.percentile(q[:, :2], 8.0, axis=0)
    hi = np.percentile(q[:, :2], 92.0, axis=0)

    return (lo + hi) * 0.5


def centralizar(p):
    p = p.copy()

    p[:, 2] -= p[:, 2].min()

    altura = float(p[:, 2].max())

    exigir(altura > 0.1, "Altura insuficiente após retirar a tábua.")

    p /= altura

    # Usa o núcleo do tronco, evitando as extremidades das asas.
    q = p[(p[:, 2] >= 0.25) & (p[:, 2] <= 0.53)]

    exigir(len(q) >= 100, "Poucos vértices no tronco.")

    x0 = 0.5 * (
        np.percentile(q[:, 0], 15)
        + np.percentile(q[:, 0], 85)
    )

    nucleo = q[np.abs(q[:, 0] - x0) < 0.135]

    exigir(len(nucleo) >= 50, "Não foi possível localizar o núcleo do corpo.")

    y0 = 0.5 * (
        np.percentile(nucleo[:, 1], 4)
        + np.percentile(nucleo[:, 1], 96)
    )

    p[:, 0] -= x0
    p[:, 1] -= y0

    return p


def corrigir_cabeca(p, edges):
    log("Estimando a direção do bico e distribuindo a torção do pescoço.")

    p = p.copy()

    superior = p[(p[:, 2] > 0.942) & (p[:, 2] < 0.995)]

    exigir(len(superior) >= 15, "Não foi possível localizar a calota craniana.")

    cranio = np.median(superior[:, :2], axis=0)

    cabeca = p[
        (p[:, 2] > 0.808)
        & (p[:, 2] < 0.946)
    ]

    exigir(len(cabeca) >= 50, "A região da cabeça está incompleta.")

    # Procura a ponta mais distante no hemisfério -X indicado pelo usuário.
    d = cabeca[:, :2] - cranio
    distancia = np.linalg.norm(d, axis=1)

    mascara = d[:, 0] < -0.035

    exigir(
        np.count_nonzero(mascara) >= 8,
        "Não há um bico identificável no lado -X da cabeça."
    )

    limite = np.percentile(distancia[mascara], 96)

    ponta = cabeca[mascara & (distancia >= limite)]

    exigir(len(ponta) >= 2, "Poucas amostras na ponta do bico.")

    bico = np.median(ponta[:, :2], axis=0)
    direcao = bico - cranio

    exigir(
        np.linalg.norm(direcao) >= 0.075,
        "O bico não se distingue com segurança do crânio."
    )

    angulo_atual = math.atan2(float(direcao[1]), float(direcao[0]))
    angulo = -PI / 2.0 - angulo_atual
    angulo = (angulo + PI) % TAU - PI

    graus = math.degrees(angulo)

    exigir(
        CABECA_GIRO_MIN_GRAUS <= graus <= CABECA_GIRO_MAX_GRAUS,
        f"Correção calculada de {graus:.1f}°. "
        "A orientação não corresponde à cabeça virada para -X."
    )

    base = centro_fatia(p, 0.615, 0.665)
    meio = centro_fatia(p, 0.700, 0.750)

    # O eixo acompanha o pescoço e termina no centro do crânio.
    z = p[:, 2]

    eixo_x = np.interp(
        z,
        [PESCOCO_INICIO, 0.735, PESCOCO_FIM],
        [base[0], meio[0], cranio[0]]
    )

    eixo_y = np.interp(
        z,
        [PESCOCO_INICIO, 0.735, PESCOCO_FIM],
        [base[1], meio[1], cranio[1]]
    )

    peso = smooth(PESCOCO_INICIO, PESCOCO_FIM, z)

    # A extensão lateral do bico deve acompanhar a cabeça inteira,
    # inclusive onde a ponta se encontra um pouco mais baixa.
    dist = np.linalg.norm(p[:, :2] - cranio, axis=1)

    bico_mask = (
        smooth(0.765, 0.815, z)
        * smooth(0.065, 0.115, dist)
        * smooth(0.015, 0.075, cranio[0] - p[:, 0])
    )

    peso = np.maximum(peso, bico_mask)

    theta = angulo * peso

    c = np.cos(theta)
    s = np.sin(theta)

    dx = p[:, 0] - eixo_x
    dy = p[:, 1] - eixo_y

    antes = p.copy()

    p[:, 0] = eixo_x + c * dx - s * dy
    p[:, 1] = eixo_y + s * dx + c * dy

    l0 = np.linalg.norm(
        antes[edges[:, 0]] - antes[edges[:, 1]], axis=1
    )

    l1 = np.linalg.norm(
        p[edges[:, 0]] - p[edges[:, 1]], axis=1
    )

    validas = l0 > 1.0e-6
    razao = l1[validas] / l0[validas]

    p999 = float(np.percentile(razao, 99.9))

    log(
        f"Correção da cabeça: {graus:.2f}°. "
        f"Esticamento P99,9 da neutralização: {p999:.4f}."
    )

    exigir(
        p999 < 3.0,
        "A neutralização da cabeça provocaria deformação excessiva."
    )

    return p


def referencias_anatomicas(p, edges):
    x, y, z = p.T

    ref = {}

    for nome, z0, z1 in (
        ("quadril", 0.205, 0.275),
        ("tronco", 0.330, 0.405),
        ("peito", 0.490, 0.560),
        ("pescoco_1", 0.615, 0.665),
        ("pescoco_2", 0.690, 0.735),
        ("pescoco_3", 0.755, 0.800),
        ("cabeca", 0.900, 0.967),
    ):
        ref[nome] = centro_fatia(p, z0, z1)

    torso = p[(z > 0.315) & (z < 0.510)]

    exigir(len(torso) > 100, "Amostragem insuficiente no peito.")

    profundidade = 0.5 * (
        np.percentile(torso[:, 1], 97)
        - np.percentile(torso[:, 1], 3)
    )

    largura = float(np.percentile(np.abs(torso[:, 0]), 58) / 0.82)
    largura = float(np.clip(largura, 0.115, 0.225))

    ref["raio_x"] = largura
    ref["raio_y"] = float(np.clip(profundidade, 0.105, 0.235))

    log(
        f"Semilargura estimada do tronco {ref['raio_x']:.4f}, "
        f"semiprofundidade {ref['raio_y']:.4f}."
    )

    alas = {}

    for sinal, lado in ((1, "L"), (-1, "R")):
        melhor = None

        # Procura uma região distal que se separe do corpo quando
        # a malha é seccionada horizontalmente abaixo do ombro.
        for corte in (0.535, 0.505, 0.475, 0.445, 0.415, 0.385):
            mascara = z < corte
            ids, contagens = componentes(len(p), edges, mascara)

            if len(contagens) < 2:
                continue

            principal = int(np.argmax(contagens))

            for indice, quantidade in enumerate(contagens):
                if indice == principal or quantidade < 16:
                    continue

                idx = np.flatnonzero(ids == indice)
                q = p[idx]

                if (
                    np.median(sinal * q[:, 0]) < largura * 0.83
                    or q[:, 2].min() < 0.105
                    or q[:, 2].max() < corte - 0.045
                ):
                    continue

                if np.ptp(q[:, 2]) < 0.055:
                    continue

                pontuacao = len(idx) * (1.0 + corte)

                if melhor is None or pontuacao > melhor[0]:
                    melhor = (pontuacao, idx, corte)

        if melhor is not None:
            _, idx, corte = melhor
            q = p[idx]

            distais = q[q[:, 2] <= np.percentile(q[:, 2], 12)]
            proximais = q[q[:, 2] >= np.percentile(q[:, 2], 85)]

            ponta = np.median(distais, axis=0)
            proximal = np.median(proximais, axis=0)

            ombro = proximal.copy()
            ombro[0] = sinal * min(
                abs(proximal[0]) * 0.92,
                largura * 1.06
            )
            ombro[2] = min(0.575, max(0.495, corte + 0.036))

            mascara_asa = np.zeros(len(p), dtype=bool)
            mascara_asa[idx] = True

            log(f"Asa {lado}: componente distal de {len(idx):,} vértices.")

        else:
            aviso(
                f"Asa {lado} fundida ao tronco ou sem separação topológica. "
                "Usando estimativa geométrica."
            )

            candidatos = (
                (sinal * x > largura * 1.04)
                & (z > 0.185)
                & (z < 0.480)
            )

            exigir(
                np.count_nonzero(candidatos) >= 12,
                f"Não foi possível localizar a asa {lado}."
            )

            q = p[candidatos]

            distais = q[q[:, 2] <= np.percentile(q[:, 2], 12)]
            ponta = np.median(distais, axis=0)

            ombro = np.array([
                sinal * largura * 0.94,
                ref["peito"][1] - 0.012,
                0.525
            ])

            mascara_asa = candidatos

        exigir(
            ponta[2] < ombro[2] - 0.065,
            f"A ponta da asa {lado} não está abaixo do ombro."
        )

        cotovelo = ombro * 0.48 + ponta * 0.52
        cotovelo[0] += sinal * 0.012
        cotovelo[1] += 0.008

        alas[lado] = {
            "sinal": sinal,
            "ombro": ombro,
            "cotovelo": cotovelo,
            "ponta": ponta,
            "mascara": mascara_asa,
            "separada": melhor is not None,
        }

    ref["asas"] = alas

    pernas = {}

    for sinal, lado in ((1, "L"), (-1, "R")):
        base = (
            (sinal * x > 0.012)
            & (z > 0.001)
            & (z < 0.085)
            & (y < 0.115)
        )

        exigir(
            np.count_nonzero(base) >= 10,
            f"O pé {lado} não pôde ser identificado após o corte."
        )

        q = p[base]

        tornozelo_q = q[q[:, 2] >= np.percentile(q[:, 2], 60)]

        tornozelo = np.median(tornozelo_q, axis=0)
        tornozelo[2] = float(np.clip(tornozelo[2], 0.047, 0.084))

        tornozelo[0] = sinal * float(
            np.clip(abs(tornozelo[0]), 0.048, 0.155)
        )

        frente = q[q[:, 1] <= np.percentile(q[:, 1], 12)]

        dedo = np.median(frente, axis=0)
        dedo[2] = 0.018

        if dedo[1] > tornozelo[1] - 0.035:
            dedo[1] = tornozelo[1] - 0.075

        quadril = np.array([
            tornozelo[0] * 0.80,
            ref["quadril"][1] + 0.005,
            0.225
        ])

        pernas[lado] = {
            "sinal": sinal,
            "quadril": quadril,
            "tornozelo": tornozelo,
            "dedo": dedo,
        }

    ref["pernas"] = pernas

    cauda = p[
        (z > 0.015)
        & (z < 0.225)
        & (np.abs(x) < largura * 0.72)
    ]

    exigir(len(cauda) >= 8, "Não foi possível estimar a cauda.")

    posterior = cauda[cauda[:, 1] >= np.percentile(cauda[:, 1], 90)]

    ponta_cauda = np.median(posterior, axis=0)
    ponta_cauda[2] = float(np.clip(ponta_cauda[2], 0.035, 0.145))

    base_cauda = np.array([
        0.0,
        ref["quadril"][1] + ref["raio_y"] * 0.52,
        0.205,
    ])

    if ponta_cauda[1] < base_cauda[1] + 0.025:
        ponta_cauda[1] = base_cauda[1] + 0.065

    ref["rabo"] = (base_cauda, ponta_cauda)

    return ref


# =====================================================================
# ESQUELETO
# =====================================================================

def criar_esqueleto(ref):
    arm_data = bpy.data.armatures.new("Pinguim_Esqueleto")
    arm = bpy.data.objects.new("Pinguim_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm)

    arm.show_in_front = True
    arm_data.display_type = 'OCTAHEDRAL'

    ativar(arm)
    bpy.ops.object.mode_set(mode='EDIT')

    definicoes = []

    def osso(nome, cabeca, ponta, pai=None, deformar=True):
        cabeca = np.asarray(cabeca, dtype=float)
        ponta = np.asarray(ponta, dtype=float)

        exigir(
            np.linalg.norm(ponta - cabeca) > 0.003,
            f"O osso {nome} teria comprimento nulo."
        )

        bone = arm_data.edit_bones.new(nome)
        bone.head = vetor(cabeca)
        bone.tail = vetor(ponta)

        if pai:
            bone.parent = arm_data.edit_bones[pai]
            bone.use_connect = False

        bone.use_deform = deformar

        # Roll determinístico. As rotações anatômicas serão convertidas
        # explicitamente para o sistema local de cada osso.
        direcao = (bone.tail - bone.head).normalized()

        referencia = Vector((0.0, 1.0, 0.0))

        if abs(direcao.dot(referencia)) > 0.94:
            referencia = Vector((0.0, 0.0, 1.0))

        bone.align_roll(referencia)

        definicoes.append({
            "nome": nome,
            "head": cabeca,
            "tail": ponta,
            "pai": pai,
            "deformar": deformar,
        })

    def ponto(nome, z):
        return np.array([ref[nome][0], ref[nome][1], z])

    q = ponto("quadril", 0.185)
    t = ponto("tronco", 0.355)
    c = ponto("peito", 0.490)
    n1 = ponto("pescoco_1", 0.625)
    n2 = ponto("pescoco_2", 0.700)
    n3 = ponto("pescoco_3", 0.770)

    h = np.array([
        ref["cabeca"][0],
        ref["cabeca"][1],
        0.835,
    ])

    topo = np.array([
        ref["cabeca"][0],
        ref["cabeca"][1] - 0.018,
        0.977,
    ])

    osso("raiz", (0.0, 0.0, 0.0), (0.0, 0.0, 0.120),
         deformar=False)

    osso("quadril", q, t, "raiz")
    osso("tronco", t, c, "quadril")
    osso("peito", c, n1, "tronco")
    osso("pescoco_1", n1, n2, "peito")
    osso("pescoco_2", n2, n3, "pescoco_1")
    osso("pescoco_3", n3, h, "pescoco_2")
    osso("cabeca", h, topo, "pescoco_3")

    for lado in ("L", "R"):
        asa = ref["asas"][lado]

        osso(
            f"asa_1.{lado}",
            asa["ombro"], asa["cotovelo"], "peito"
        )

        osso(
            f"asa_2.{lado}",
            asa["cotovelo"], asa["ponta"], f"asa_1.{lado}"
        )

        perna = ref["pernas"][lado]

        osso(
            f"perna.{lado}",
            perna["quadril"], perna["tornozelo"], "quadril"
        )

        osso(
            f"pe.{lado}",
            perna["tornozelo"], perna["dedo"], f"perna.{lado}"
        )

    osso("rabo", ref["rabo"][0], ref["rabo"][1], "quadril")

    bpy.ops.object.mode_set(mode='OBJECT')

    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'

    bpy.context.view_layer.update()

    log("Posições das juntas em coordenadas do Blender:")

    for d in definicoes:
        a = ", ".join(f"{v:+.5f}" for v in d["head"])
        b = ", ".join(f"{v:+.5f}" for v in d["tail"])
        log(f"  {d['nome']:<16} cabeça ({a})  ponta ({b})")

    return arm, definicoes


# =====================================================================
# PESOS GEOMÉTRICOS
# =====================================================================

def distancia_segmento(p, a, b):
    v = b - a
    vv = float(np.dot(v, v))

    exigir(vv > 1.0e-12, "Segmento anatômico degenerado.")

    t = np.clip(((p - a) @ v) / vv, 0.0, 1.0)
    proj = a + t[:, None] * v

    return np.linalg.norm(p - proj, axis=1), t


def suavizar_pesos(W, p, edges, bloqueio):
    a = edges[:, 0]
    b = edges[:, 1]

    comprimento = np.linalg.norm(p[a] - p[b], axis=1)
    mediana = max(float(np.median(comprimento)), 1.0e-6)

    fator = np.clip(
        mediana / np.maximum(comprimento, mediana * 0.25),
        0.20, 3.0
    )

    n = len(W)

    denominador = (
        np.bincount(a, weights=fator, minlength=n)
        + np.bincount(b, weights=fator, minlength=n)
    )

    denominador = np.maximum(denominador, 1.0e-15)

    original = W.copy()

    for _ in range(PESOS_SUAVIZACAO):
        resultado = np.empty_like(W)

        for j in range(W.shape[1]):
            vizinhos = (
                np.bincount(
                    a, weights=W[b, j] * fator, minlength=n
                )
                + np.bincount(
                    b, weights=W[a, j] * fator, minlength=n
                )
            ) / denominador

            resultado[:, j] = (
                W[:, j] * (1.0 - PESOS_MISTURA)
                + vizinhos * PESOS_MISTURA
            )

        resultado = (
            resultado * (1.0 - bloqueio[:, None])
            + original * bloqueio[:, None]
        )

        somas = resultado.sum(axis=1)

        exigir(
            np.all(somas > 1.0e-12),
            "A suavização produziu vértices sem influência."
        )

        W = resultado / somas[:, None]

    return W


def calcular_pesos(obj, arm, definicoes, p, edges, ref):
    log("Calculando pesos anatômicos sem Bone Heat.")

    nomes = [d["nome"] for d in definicoes if d["deformar"]]
    indice = {nome: i for i, nome in enumerate(nomes)}

    n = len(p)
    x, y, z = p.T

    W = np.zeros((n, len(nomes)), dtype=np.float64)

    cadeia = [
        "quadril", "tronco", "peito",
        "pescoco_1", "pescoco_2", "pescoco_3", "cabeca"
    ]

    # Transições independentes permitem alargar o peso em juntas críticas.
    transicoes = [
        (0.245, 0.425),
        (0.385, 0.555),
        (0.555, 0.678),
        (0.650, 0.738),
        (0.720, 0.808),
        (0.765, 0.868),
    ]

    restante = np.ones(n, dtype=np.float64)

    for nome, (a, b) in zip(cadeia[:-1], transicoes):
        t = smooth(a, b, z)
        W[:, indice[nome]] = restante * (1.0 - t)
        restante *= t

    W[:, indice["cabeca"]] = restante

    bloqueio = np.zeros(n, dtype=np.float64)

    def transferir(novos, alpha):
        alpha = np.clip(alpha, 0.0, 1.0)
        W[:] *= 1.0 - alpha[:, None]

        for nome, fracao in novos.items():
            W[:, indice[nome]] += alpha * fracao

    # Cauda.
    base_cauda, ponta_cauda = ref["rabo"]

    dc, tc = distancia_segmento(p, base_cauda, ponta_cauda)

    cauda = (
        (1.0 - smooth(0.035, 0.095, dc))
        * smooth(0.015, 0.78, tc)
        * (1.0 - smooth(0.145, 0.265, z))
        * smooth(
            base_cauda[1] - 0.065,
            base_cauda[1] + 0.025,
            y
        )
    )

    transferir({"rabo": np.ones(n)}, cauda)

    # Pernas e pés.
    for lado in ("L", "R"):
        perna = ref["pernas"][lado]
        sinal = perna["sinal"]

        hip = perna["quadril"]
        ankle = perna["tornozelo"]

        lateral = smooth(-0.020, 0.045, sinal * x)
        altura = 1.0 - smooth(0.115, 0.275, z)

        d, t = distancia_segmento(p, hip, ankle)

        proximidade = 1.0 - smooth(0.045, 0.155, d)

        # A sola recebe integralmente o peso do pé correspondente.
        baixo = 1.0 - smooth(0.060, 0.125, z)

        posterior = 1.0 - smooth(
            base_cauda[1] - 0.015,
            base_cauda[1] + 0.060,
            y
        )

        alpha = (
            lateral
            * altura
            * np.maximum(proximidade, baixo)
            * posterior
            * (1.0 - cauda * 0.93)
        )

        pe = 1.0 - smooth(
            ankle[2] - 0.028,
            ankle[2] + 0.062,
            z
        )

        pe = np.maximum(
            pe,
            (1.0 - smooth(0.035, 0.085, z))
            * smooth(0.010, 0.070, ankle[1] - y)
        )

        transferir({
            f"pe.{lado}": pe,
            f"perna.{lado}": 1.0 - pe,
        }, alpha)

        bloqueio = np.maximum(
            bloqueio,
            (1.0 - smooth(0.025, 0.055, z)) * alpha * 0.98
        )

    # Asas.
    for lado in ("L", "R"):
        asa = ref["asas"][lado]

        sinal = asa["sinal"]
        ombro = asa["ombro"]
        cotovelo = asa["cotovelo"]
        ponta = asa["ponta"]

        d1, t1 = distancia_segmento(p, ombro, cotovelo)
        d2, t2 = distancia_segmento(p, cotovelo, ponta)

        distancia = np.minimum(d1, d2)

        lateral = smooth(
            ref["raio_x"] * 0.68,
            ref["raio_x"] * 1.08,
            sinal * x
        )

        superior = 1.0 - smooth(
            ombro[2] - 0.025,
            ombro[2] + 0.065,
            z
        )

        inferior = smooth(
            ponta[2] - 0.075,
            ponta[2] + 0.005,
            z
        )

        tubo = 1.0 - smooth(0.035, 0.095, distancia)

        alpha = lateral * superior * inferior * tubo

        if asa["separada"]:
            membros = asa["mascara"]

            alpha[membros] = np.maximum(
                alpha[membros],
                1.0 - smooth(
                    ombro[2] - 0.090,
                    ombro[2] + 0.025,
                    z[membros]
                )
            )

            distal_livre = membros & (z < ombro[2] - 0.115)
            alpha[distal_livre] = 1.0

            bloqueio[distal_livre] = np.maximum(
                bloqueio[distal_livre], 0.72
            )

        comprimento_1 = np.linalg.norm(cotovelo - ombro)
        comprimento_2 = np.linalg.norm(ponta - cotovelo)

        progressao = np.where(
            d1 <= d2,
            t1 * comprimento_1,
            comprimento_1 + t2 * comprimento_2
        )

        distal = smooth(
            comprimento_1 - 0.055,
            comprimento_1 + 0.055,
            progressao
        )

        transferir({
            f"asa_1.{lado}": 1.0 - distal,
            f"asa_2.{lado}": distal,
        }, alpha)

    # O bico e a parte superior da calota são essencialmente rígidos.
    rigidez_cabeca = smooth(0.845, 0.910, z)

    transferir({"cabeca": np.ones(n)}, rigidez_cabeca)
    bloqueio = np.maximum(bloqueio, rigidez_cabeca * 0.97)

    W = suavizar_pesos(W, p, edges, bloqueio)

    exigir(np.isfinite(W).all(), "Pesos não finitos.")

    W = np.maximum(W, 0.0)

    # Retém rigorosamente quatro influências por vértice.
    principais = np.argpartition(
        W, -PESOS_MAX, axis=1
    )[:, -PESOS_MAX:]

    linhas = np.arange(n)[:, None]

    valores = W[linhas, principais].copy()

    W.fill(0.0)
    W[linhas, principais] = valores

    W[W < PESOS_EPS] = 0.0

    somas = W.sum(axis=1)

    exigir(
        np.all(somas > 1.0e-10),
        "Existem vértices sem pesos após o limite de quatro influências."
    )

    W /= somas[:, None]

    exigir(
        np.max(np.count_nonzero(W > 0.0, axis=1)) <= PESOS_MAX,
        "Falha ao limitar as influências."
    )

    # Escreve os grupos em precisão de ponto flutuante do Blender.
    ativar(obj)

    for j, nome in enumerate(nomes):
        grupo = obj.vertex_groups.new(name=nome)
        ids = np.flatnonzero(W[:, j] > 0.0)

        for i in ids:
            grupo.add([int(i)], float(W[i, j]), 'REPLACE')

        log(f"  {nome:<16} {len(ids):>7,} vértices influenciados.")

    obj.parent = arm
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = Matrix.Identity(4)

    modificador = obj.modifiers.new("Pele", 'ARMATURE')
    modificador.object = arm
    modificador.use_vertex_groups = True
    modificador.use_bone_envelopes = False

    # O glTF utiliza skinning linear.
    modificador.use_deform_preserve_volume = False

    bpy.context.view_layer.update()

    # Valida os pesos efetivamente armazenados pelo Blender.
    somas_reais = np.zeros(n, dtype=np.float64)
    contagens = np.zeros(n, dtype=np.int32)

    for v in obj.data.vertices:
        for g in v.groups:
            if g.weight > 0.0:
                somas_reais[v.index] += g.weight
                contagens[v.index] += 1

    minimo = float(somas_reais.min())
    maximo = float(somas_reais.max())

    log(
        f"Pesos armazenados: mínimo {minimo:.9f}, "
        f"máximo {maximo:.9f}, "
        f"máximo de influências {int(contagens.max())}."
    )

    exigir(
        minimo >= 0.99999 and maximo <= 1.00001,
        "A soma efetiva dos pesos não é unitária."
    )

    exigir(
        contagens.min() >= 1 and contagens.max() <= 4,
        "Quantidade inválida de influências por vértice."
    )

    return W, nomes


# =====================================================================
# LOCALIZAÇÃO E PINTURA DA FAIXA
# =====================================================================

def localizar_faixa(p, f, uv, textura, ref, materiais):
    log("Localizando a faixa preta do peito pela textura original.")

    centro, normal, area = geometria_triangulos(p, f)

    x, y, z = centro.T

    raio = ref["raio_x"]
    yc = float(ref["peito"][1])

    frente = (
        (materiais == 0)
        & (z > FAIXA_Z_MIN)
        & (z < FAIXA_Z_MAX)
        & (np.abs(x) < raio * 1.13)
        & (y < yc - 0.008)
        & (normal[:, 1] < 0.25)
    )

    exigir(
        np.count_nonzero(frente) >= 35,
        "A região frontal do peito não contém faces suficientes."
    )

    rgb = textura.amostrar(uv.mean(axis=1))
    lum = luminancia(rgb)

    centro_peito = frente & (np.abs(x) < raio * 0.57)

    exigir(
        np.count_nonzero(centro_peito) >= 18,
        "Não foi possível amostrar o centro da faixa peitoral."
    )

    escuro = float(np.percentile(lum[centro_peito], 9))
    claro = float(np.percentile(lum[centro_peito], 78))

    exigir(
        claro - escuro > 0.065,
        "Contraste insuficiente entre a faixa e as penas claras."
    )

    limiar = escuro + 0.39 * (claro - escuro)
    suavidade = max(0.008, 0.13 * (claro - escuro))

    bins_z = np.linspace(FAIXA_Z_MIN, FAIXA_Z_MAX, 81)
    meios_z = (bins_z[:-1] + bins_z[1:]) * 0.5

    escuros = centro_peito & (lum < limiar)

    hist_escuro, _ = np.histogram(
        z[escuros], bins_z, weights=area[escuros]
    )

    hist_total, _ = np.histogram(
        z[centro_peito], bins_z, weights=area[centro_peito]
    )

    kernel = np.array([1, 2, 3, 4, 3, 2, 1], dtype=float)

    he = np.convolve(hist_escuro, kernel, mode='same')
    ht = np.convolve(hist_total, kernel, mode='same')

    razao = he / np.maximum(ht, max(float(ht.max()) * 0.08, 1.0e-12))

    prioridade = np.exp(
        -0.5 * ((meios_z - FAIXA_Z_ESPERADO) / 0.075) ** 2
    )

    pontuacao = razao * prioridade
    i = int(np.argmax(pontuacao))
    zcentral = float(meios_z[i])

    exigir(
        razao[i] > 0.19,
        "O padrão de cor não revelou uma faixa preta contínua no peito."
    )

    exigir(
        abs(zcentral - FAIXA_Z_ESPERADO) < FAIXA_DESVIO_MAX,
        "A faixa detectada está fora da região anatômica esperada."
    )

    # Segue a curvatura da faixa nos dois lados do peito.
    nos_x = [0.0]
    nos_z = [zcentral]

    for sinal in (-1, 1):
        anterior = zcentral

        for k in range(1, 13):
            xc = sinal * raio * 1.03 * k / 12.0

            candidatos = (
                frente
                & (np.abs(x - xc) < raio * 0.115)
                & (np.abs(z - anterior) < 0.047)
                & (lum < limiar)
            )

            if np.count_nonzero(candidatos) >= 2:
                zs = z[candidatos]
                ws = area[candidatos] * (
                    0.25 + np.maximum(0.0, limiar - lum[candidatos])
                )

                ordem = np.argsort(zs)
                zs = zs[ordem]
                ws = ws[ordem]

                acumulado = np.cumsum(ws)
                j = int(np.searchsorted(acumulado, acumulado[-1] * 0.5))

                estimativa = float(zs[min(j, len(zs) - 1)])
                estimativa = float(np.clip(
                    estimativa, anterior - 0.026, anterior + 0.018
                ))

                anterior = anterior * 0.28 + estimativa * 0.72
            else:
                anterior -= 0.003

            nos_x.append(xc)
            nos_z.append(anterior)

    ordem = np.argsort(nos_x)

    nos_x = np.asarray(nos_x)[ordem]
    nos_z = np.asarray(nos_z)[ordem]

    log(
        f"Faixa central em Z={zcentral:.4f}, "
        f"luminância limite={limiar:.4f}."
    )

    return {
        "x": nos_x,
        "z": nos_z,
        "limiar": limiar,
        "suavidade": suavidade,
        "raio": raio,
        "yc": yc,
    }


def pintar_faixa(obj, textura, p, ref, pasta_temporaria):
    mesh = obj.data

    f, uv = triangulos_uv(mesh)

    mesh.calc_loop_triangles()

    materiais = np.asarray(
        [t.material_index for t in mesh.loop_triangles],
        dtype=np.int32
    )

    indices_poligonos = np.asarray(
        [t.polygon_index for t in mesh.loop_triangles],
        dtype=np.int32
    )

    faixa = localizar_faixa(p, f, uv, textura, ref, materiais)

    h = textura.h
    w = textura.w

    mascara = np.zeros((h, w), dtype=np.float32)

    centro, normal, area = geometria_triangulos(p, f)

    zcurva = np.interp(centro[:, 0], faixa["x"], faixa["z"])

    candidatos = (
        (materiais == 0)
        & (np.abs(centro[:, 2] - zcurva) < FAIXA_MEIA_ALTURA * 2.2)
        & (np.abs(centro[:, 0]) < faixa["raio"] * 1.13)
        & (centro[:, 1] < faixa["yc"] + 0.015)
        & (normal[:, 1] < 0.40)
        & (area > 1.0e-13)
    )

    faces_pintadas = set()

    for i in np.flatnonzero(candidatos):
        coords = uv[i].copy()

        # Coordenadas absolutas em pixels, com amostragem no centro.
        coords[:, 0] = coords[:, 0] * w - 0.5
        coords[:, 1] = coords[:, 1] * h - 0.5

        a, b, c = coords

        den = (
            (b[1] - c[1]) * (a[0] - c[0])
            + (c[0] - b[0]) * (a[1] - c[1])
        )

        if abs(den) < 1.0e-10:
            continue

        xmin = int(math.ceil(coords[:, 0].min()))
        xmax = int(math.floor(coords[:, 0].max()))
        ymin = int(math.ceil(coords[:, 1].min()))
        ymax = int(math.floor(coords[:, 1].max()))

        if not textura.repetir:
            xmin = max(0, xmin)
            ymin = max(0, ymin)
            xmax = min(w - 1, xmax)
            ymax = min(h - 1, ymax)

        if xmin > xmax or ymin > ymax:
            continue

        exigir(
            (xmax - xmin + 1) * (ymax - ymin + 1) < 20_000_000,
            "Há um triângulo UV grande demais para rasterização segura."
        )

        # Processa em blocos para evitar alocações grandes.
        for y_inicial in range(ymin, ymax + 1, 128):
            y_final = min(ymax + 1, y_inicial + 128)

            yy, xx = np.mgrid[
                y_inicial:y_final,
                xmin:xmax + 1
            ]

            wa = (
                (b[1] - c[1]) * (xx - c[0])
                + (c[0] - b[0]) * (yy - c[1])
            ) / den

            wb = (
                (c[1] - a[1]) * (xx - c[0])
                + (a[0] - c[0]) * (yy - c[1])
            ) / den

            wc = 1.0 - wa - wb

            dentro = (
                (wa >= -1.0e-6)
                & (wb >= -1.0e-6)
                & (wc >= -1.0e-6)
            )

            if not np.any(dentro):
                continue

            px = xx[dentro]
            py = yy[dentro]

            if textura.repetir:
                px = px % w
                py = py % h

            bary = np.column_stack((
                wa[dentro], wb[dentro], wc[dentro]
            ))

            pos = bary @ p[f[i]]

            curva = np.interp(
                pos[:, 0], faixa["x"], faixa["z"]
            )

            dz = np.abs(pos[:, 2] - curva)

            geometrica = (
                (1.0 - smooth(
                    FAIXA_MEIA_ALTURA * 0.56,
                    FAIXA_MEIA_ALTURA,
                    dz
                ))
                * (1.0 - smooth(
                    faixa["raio"] * 0.92,
                    faixa["raio"] * 1.075,
                    np.abs(pos[:, 0])
                ))
                * (1.0 - smooth(
                    faixa["yc"] - 0.040,
                    faixa["yc"] + 0.002,
                    pos[:, 1]
                ))
            )

            rgb = textura.rgba[py, px, :3]
            lum = luminancia(rgb)

            cromatica = 1.0 - smooth(
                faixa["limiar"] - faixa["suavidade"],
                faixa["limiar"] + faixa["suavidade"],
                lum
            )

            alpha = geometrica * cromatica

            if np.max(alpha) > 0.025:
                faces_pintadas.add(int(indices_poligonos[i]))

                np.maximum.at(
                    mascara,
                    (py, px),
                    alpha.astype(np.float32)
                )

    quantidade = int(np.count_nonzero(mascara > 0.15))

    exigir(
        quantidade >= 12 and len(faces_pintadas) >= 3,
        "A máscara dourada ficou vazia ou pequena demais."
    )

    exigir(
        quantidade < 0.12 * w * h,
        "A máscara dourada ocupa uma fração excessiva da textura."
    )

    # Suavização curta, restrita aos pixels escuros já identificados.
    # O restante da imagem permanece numericamente inalterado.
    suporte = mascara > 0.0

    for _ in range(2):
        pad = np.pad(mascara, 1, mode='edge')

        filtrada = (
            4.0 * pad[1:-1, 1:-1]
            + 2.0 * (
                pad[:-2, 1:-1] + pad[2:, 1:-1]
                + pad[1:-1, :-2] + pad[1:-1, 2:]
            )
            + pad[:-2, :-2] + pad[:-2, 2:]
            + pad[2:, :-2] + pad[2:, 2:]
        ) / 16.0

        mascara = np.where(suporte, filtrada, 0.0).astype(np.float32)

    nova = textura.rgba.copy()

    yy, xx = np.nonzero(mascara > 0.0)

    original = textura.rgba[yy, xx, :3]
    lum = luminancia(original)

    # Conserva a microvariação de iluminação e das penas do scan.
    base = np.percentile(lum, 50)
    contraste = np.clip(
        (lum - base) / max(faixa["limiar"], 0.025),
        -0.45, 0.60
    )

    # Para imagens de 8 bits, os pixels da imagem carregada usam
    # os valores do espaço de armazenamento da textura.
    if textura.imagem.is_float:
        ouro = np.array([0.83, 0.43, 0.055], dtype=np.float32)
    else:
        ouro = np.array([0.925, 0.710, 0.205], dtype=np.float32)

    dourado = np.clip(
        ouro[None, :] * (0.90 + contraste[:, None] * 0.48),
        0.0, 1.0
    )

    alpha = mascara[yy, xx, None]

    nova[yy, xx, :3] = (
        original * (1.0 - alpha) + dourado * alpha
    )

    # Não modifica o canal alfa.
    exigir(
        np.array_equal(nova[:, :, 3], textura.rgba[:, :, 3]),
        "O processamento da faixa alterou a transparência."
    )

    imagem = bpy.data.images.new(
        name="faixa_cor",
        width=w,
        height=h,
        alpha=True,
        float_buffer=bool(textura.imagem.is_float)
    )

    imagem.colorspace_settings.name = (
        textura.imagem.colorspace_settings.name
    )

    imagem.alpha_mode = textura.imagem.alpha_mode

    imagem.pixels.foreach_set(nova.ravel())
    imagem.update()

    # Materializa o PNG e o empacota para impedir que o exportador
    # reutilize os bytes da imagem original.
    arquivo_png = pasta_temporaria / "faixa_cor.png"

    imagem.filepath_raw = str(arquivo_png)
    imagem.file_format = 'PNG'
    imagem.save()

    exigir(
        arquivo_png.is_file() and arquivo_png.stat().st_size > 128,
        "Falha ao gravar a cópia dourada da imagem."
    )

    imagem.pack()

    exigir(
        imagem.packed_file is not None,
        "A cópia dourada não foi empacotada."
    )

    mat_original = mesh.materials[0]
    mat = mat_original.copy()
    mat.name = "faixa"

    no = mat.node_tree.nodes.get(textura.nome_no)

    exigir(
        no is not None and no.type == 'TEX_IMAGE',
        "O nó da textura de cor não foi encontrado no material copiado."
    )

    no.image = imagem

    log(
        f"Faixa dourada: {quantidade:,} pixels, "
        f"{len(faces_pintadas):,} faces."
    )

    return mat, sorted(faces_pintadas)


# =====================================================================
# ANIMAÇÃO PROCEDURAL
# =====================================================================

def rotacao(x=0.0, y=0.0, z=0.0):
    return Euler(
        (float(x) * RAD, float(y) * RAD, float(z) * RAD),
        'XYZ'
    ).to_quaternion()


def identidade_q():
    return Quaternion((1.0, 0.0, 0.0, 0.0))


def translacao(v):
    return Matrix.Translation(vetor(v))


def ao_redor(ponto, q):
    h = vetor(ponto)

    return (
        Matrix.Translation(h)
        @ q.to_matrix().to_4x4()
        @ Matrix.Translation(-h)
    )


def pose_anatomica(nome, u, ref):
    """
    Rotações relativas aos pais, expressas nos eixos anatômicos
    do modelo em repouso.

    As pernas são resolvidas depois, a partir dos alvos dos pés.
    """

    fase = TAU * u

    R = {}
    T = {}

    alvos = {}

    for lado in ("L", "R"):
        alvos[lado] = {
            "offset": np.zeros(3, dtype=float),
            "rot": identidade_q(),
        }

    def r(osso, x=0.0, y=0.0, z=0.0):
        R[osso] = rotacao(x, y, z)

    def t(osso, x=0.0, y=0.0, z=0.0):
        T[osso] = np.array([x, y, z], dtype=float)

    def olhar(yaw, pitch=0.0, roll=0.0):
        r("pescoco_1", pitch * 0.20, roll * 0.18, yaw * 0.18)
        r("pescoco_2", pitch * 0.25, roll * 0.25, yaw * 0.24)
        r("pescoco_3", pitch * 0.28, roll * 0.27, yaw * 0.27)
        r("cabeca", pitch * 0.27, roll * 0.30, yaw * 0.31)

    if nome == "parado":
        respiracao = math.sin(2.0 * fase)
        movimento = math.sin(fase)

        t("quadril", 0.0035 * movimento, 0.0, 0.0025 * respiracao)

        r("quadril", 0.35 * respiracao, 0.55 * movimento, 0.0)
        r("tronco", -0.60 * respiracao, -0.36 * movimento, 0.0)
        r("peito", -1.15 * respiracao, 0.0, 0.25 * movimento)

        olhar(
            29.0 * math.sin(fase)
            + 5.0 * math.sin(2.0 * fase),
            3.0 * math.sin(2.0 * fase + 0.35),
            2.5 * math.sin(fase - 0.5)
        )

        for sinal, lado in ((1, "L"), (-1, "R")):
            ajuste = (
                0.5 + 0.5 * math.cos(
                    fase - (1.15 if lado == "L" else 4.45)
                )
            ) ** 12

            r(
                f"asa_1.{lado}",
                1.8 * respiracao + 5.0 * ajuste,
                -sinal * (1.5 + 7.0 * ajuste),
                sinal * 1.0 * movimento
            )

            r(
                f"asa_2.{lado}",
                -2.0 * ajuste,
                sinal * 2.0 * ajuste,
                0.0
            )

        r("rabo", 1.4 * respiracao, 0.0, 1.6 * movimento)

    elif nome == "anda":
        # Marcha estacionária, pronta para deslocamento externo no motor.
        passo = math.sin(fase)
        troca = math.cos(fase)
        duplo = math.cos(2.0 * fase)

        t(
            "quadril",
            0.026 * passo,
            0.003 * math.sin(2.0 * fase),
            0.0065 * (1.0 - duplo) - 0.0045
        )

        r("quadril", 2.0 + 1.15 * duplo, 6.5 * passo, 3.6 * troca)
        r("tronco", 2.2 - 1.0 * duplo, -3.7 * passo, -2.2 * troca)
        r("peito", -0.9 * duplo, -1.7 * passo, -1.0 * troca)

        olhar(
            -4.5 * troca,
            -2.8 + 1.7 * duplo,
            -2.5 * passo
        )

        for sinal, lado in ((1, "L"), (-1, "R")):
            fase_pe = fase + (0.0 if sinal == 1 else PI)

            avanco = math.cos(fase_pe)
            suspenso = max(0.0, math.sin(fase_pe))

            levantar = suspenso ** 1.65

            alvos[lado]["offset"] = np.array([
                sinal * 0.005 * levantar,
                -0.047 * avanco,
                0.035 * levantar
            ])

            alvos[lado]["rot"] = rotacao(
                -9.0 * levantar * avanco,
                sinal * 2.5 * levantar,
                sinal * 3.5 * levantar
            )

            r(
                f"asa_1.{lado}",
                5.0 + sinal * 7.5 * troca,
                -sinal * (15.0 + 2.5 * duplo),
                sinal * 2.0 * passo
            )

            r(
                f"asa_2.{lado}",
                2.0 + sinal * 3.0 * troca,
                sinal * 3.0,
                0.0
            )

        r("rabo", 3.0 * duplo, 0.0, -5.0 * passo)

    elif nome == "abriga":
        abertura = suave(0.035, 0.57, u)
        inclinacao = suave(0.125, 0.68, u)
        acomodar = suave(0.55, 0.85, u)

        respiracao = math.sin(TAU * u * 1.5) * acomodar

        t(
            "quadril",
            0.0,
            0.021 * inclinacao,
            -0.020 * inclinacao
        )

        r("quadril", 4.0 * inclinacao, 0.0, 0.0)
        r("tronco", 8.0 * inclinacao, 0.0, 0.0)
        r("peito", 8.5 * inclinacao + 0.55 * respiracao, 0.0, 0.0)

        olhar(
            0.0,
            -8.0 * inclinacao + 1.3 * respiracao,
            0.0
        )

        for sinal, lado in ((1, "L"), (-1, "R")):
            r(
                f"asa_1.{lado}",
                -12.0 * abertura - 3.0 * acomodar,
                -sinal * (61.0 * abertura + 2.0 * acomodar),
                -sinal * 11.0 * abertura
            )

            r(
                f"asa_2.{lado}",
                -8.0 * abertura,
                -sinal * 12.0 * abertura,
                -sinal * 5.0 * abertura
            )

        r("rabo", -8.0 * inclinacao, 0.0, 0.0)

    elif nome == "nega":
        ouvir = suave(0.0, 0.24, u)
        virar = suave(0.28, 0.76, u)
        terminar = suave(0.70, 0.98, u)

        yaw = 10.0 * ouvir - 68.0 * virar + 7.0 * terminar

        t("quadril", -0.006 * virar, 0.0, -0.003 * terminar)

        r("quadril", 0.0, -1.0 * virar, -3.0 * virar)
        r("tronco", -0.75 * ouvir, 0.0, -3.0 * virar)
        r("peito", 1.0 * terminar, 0.0, -4.0 * virar)

        olhar(
            yaw,
            -3.0 * ouvir + 8.0 * terminar,
            5.0 * ouvir - 9.0 * virar + 2.0 * terminar
        )

        for sinal, lado in ((1, "L"), (-1, "R")):
            r(
                f"asa_1.{lado}",
                2.0 * virar,
                -sinal * (2.5 * ouvir + 1.5 * terminar),
                0.0
            )

            r(f"asa_2.{lado}", 0.0, sinal * 1.0 * terminar, 0.0)

        r("rabo", 0.0, 0.0, 2.0 * virar)

    elif nome == "canta":
        # Envelope periódico com fase de inspiração, extensão e retorno.
        envelope = 0.5 - 0.5 * math.cos(fase)
        extensao = envelope ** 0.68

        vibracao = (
            math.sin(12.0 * fase)
            + 0.32 * math.sin(18.0 * fase)
        ) * envelope

        t(
            "quadril",
            0.0020 * vibracao,
            0.006 * extensao,
            0.012 * extensao + 0.0017 * vibracao
        )

        r("quadril", -1.5 * extensao, 0.38 * vibracao, 0.0)
        r("tronco", -4.0 * extensao + 0.45 * vibracao, 0.0, 0.0)
        r("peito", -6.0 * extensao + 0.65 * vibracao, 0.0, 0.0)

        # Pequenas translações distribuídas evitam alongar excessivamente
        # uma única seção cervical.
        t("pescoco_1", 0.0, 0.0, 0.0075 * extensao)
        t("pescoco_2", 0.0, 0.0, 0.0080 * extensao)
        t("pescoco_3", 0.0, 0.0, 0.0075 * extensao)

        olhar(
            3.5 * math.sin(2.0 * fase) * envelope,
            -36.0 * extensao + 1.05 * vibracao,
            1.5 * math.sin(3.0 * fase) * envelope
        )

        for sinal, lado in ((1, "L"), (-1, "R")):
            r(
                f"asa_1.{lado}",
                26.0 * extensao + 0.7 * vibracao,
                -sinal * (11.0 * extensao + 0.9 * vibracao),
                sinal * 6.0 * extensao
            )

            r(
                f"asa_2.{lado}",
                8.0 * extensao,
                sinal * 3.0 * extensao,
                0.0
            )

        r("rabo", 6.0 * extensao + 0.5 * vibracao, 0.0, 0.0)

    else:
        raise ErroRig(f"Animação desconhecida: {nome}")

    return R, T, alvos


def preparar_bases(arm, definicoes):
    bases = {}

    for d in definicoes:
        nome = d["nome"]

        bone = arm.data.bones[nome]
        B = bone.matrix_local.copy()

        bases[nome] = {
            "B": B,
            "Bi": B.inverted(),
            "head": vetor(d["head"]),
            "tail": vetor(d["tail"]),
            "pai": d["pai"],
        }

    return bases


def resolver_pose(nome, u, ref, definicoes, bases):
    R, T, alvos = pose_anatomica(nome, u, ref)

    deformacoes = {}
    canais = {}

    for d in definicoes:
        osso = d["nome"]
        dados = bases[osso]

        pai = dados["pai"]
        Dp = deformacoes[pai] if pai else Matrix.Identity(4)

        B = dados["B"]
        Bi = dados["Bi"]
        head = dados["head"]

        if osso.startswith("perna."):
            lado = osso.split(".")[-1]
            perna = ref["pernas"][lado]

            hip_original = vetor(perna["quadril"])
            pe_original = vetor(perna["tornozelo"])

            hip_atual = Dp @ hip_original

            alvo = pe_original + vetor(alvos[lado]["offset"])

            atual = (
                Dp.to_3x3() @ (pe_original - hip_original)
            ).normalized()

            desejado = alvo - hip_atual

            exigir(
                desejado.length > 0.020,
                f"Alvo inválido para a perna {lado}."
            )

            giro = atual.rotation_difference(desejado.normalized())

            D = (
                Matrix.Translation(hip_atual)
                @ giro.to_matrix().to_4x4()
                @ Matrix.Translation(-hip_atual)
                @ Dp
            )

        elif osso.startswith("pe."):
            lado = osso.split(".")[-1]

            ankle = vetor(ref["pernas"][lado]["tornozelo"])
            alvo = ankle + vetor(alvos[lado]["offset"])

            q = alvos[lado]["rot"]

            # Resolve a posição do tornozelo no espaço do armature.
            # Os pés podem ficar plantados enquanto o tronco oscila.
            D = (
                Matrix.Translation(alvo)
                @ q.to_matrix().to_4x4()
                @ Matrix.Translation(-ankle)
            )

        else:
            q = R.get(osso, identidade_q())
            offset = T.get(osso, np.zeros(3))

            local_anatomico = (
                translacao(offset)
                @ ao_redor(head, q)
            )

            D = Dp @ local_anatomico

        deformacoes[osso] = D

        # Para um osso sem restrições e sem escalas:
        # D = D_pai @ B @ matrix_basis @ B^-1
        basis = Bi @ Dp.inverted() @ D @ B

        loc, quat, escala = basis.decompose()
        quat.normalize()

        exigir(
            max(abs(float(v) - 1.0) for v in escala) < 0.0002,
            f"Escala inesperada no osso {osso}."
        )

        exigir(
            all(math.isfinite(float(v)) for v in (*loc, *quat)),
            f"Transformação não finita em {osso}."
        )

        canais[osso] = (loc.copy(), quat.copy())

    return canais


def escrever_curva(action, caminho, indice, grupo, frames, valores):
    curva = action.fcurves.new(
        data_path=caminho,
        index=indice,
        action_group=grupo
    )

    pontos = curva.keyframe_points
    pontos.add(count=len(frames))

    coords = np.column_stack((
        np.asarray(frames, dtype=np.float32),
        np.asarray(valores, dtype=np.float32)
    ))

    pontos.foreach_set("co", coords.ravel())

    for ponto in pontos:
        ponto.interpolation = 'LINEAR'

    curva.update()


def criar_acoes(arm, ref, definicoes):
    log("Gerando Actions a 30 quadros por segundo.")

    bases = preparar_bases(arm, definicoes)

    arm.animation_data_create()
    ad = arm.animation_data

    ad.action = None
    ad.use_nla = False

    acoes = {}

    for nome, duracao in ANIMACOES.items():
        action = bpy.data.actions.new(nome)

        exigir(
            action.name == nome,
            f"Já existe uma Action com o nome {nome}."
        )

        action.use_fake_user = True

        frames = np.arange(1, duracao + 2, dtype=np.float32)

        dados = {
            d["nome"]: {
                "loc": [],
                "rot": [],
            }
            for d in definicoes
        }

        for k in range(duracao + 1):
            u = k / float(duracao)

            if nome in CICLOS and k == duracao:
                u = 0.0

            pose = resolver_pose(nome, u, ref, definicoes, bases)

            for osso, (loc, q) in pose.items():
                dados_osso = dados[osso]

                if dados_osso["rot"]:
                    anterior = Quaternion(dados_osso["rot"][-1])

                    if anterior.dot(q) < 0.0:
                        q.negate()

                dados_osso["loc"].append(tuple(loc))
                dados_osso["rot"].append(tuple(q))

        for osso, dados_osso in dados.items():
            locs = np.asarray(dados_osso["loc"], dtype=np.float64)
            quats = np.asarray(dados_osso["rot"], dtype=np.float64)

            if nome in CICLOS:
                exigir(
                    np.max(np.abs(locs[0] - locs[-1])) < 1.0e-6,
                    f"Descontinuidade de posição no ciclo {nome}/{osso}."
                )

                exigir(
                    abs(float(np.dot(quats[0], quats[-1]))) > 0.999999,
                    f"Descontinuidade de rotação no ciclo {nome}/{osso}."
                )

                locs[-1] = locs[0]
                quats[-1] = quats[0]

            pb = arm.pose.bones[osso]

            caminho_loc = pb.path_from_id("location")
            caminho_rot = pb.path_from_id("rotation_quaternion")

            for j in range(3):
                escrever_curva(
                    action, caminho_loc, j, osso,
                    frames, locs[:, j]
                )

            for j in range(4):
                escrever_curva(
                    action, caminho_rot, j, osso,
                    frames, quats[:, j]
                )

        acoes[nome] = action

        log(
            f"  {nome:<8} {duracao / FPS:.2f} s, "
            f"quadros 1–{duracao + 1}, "
            f"{len(action.fcurves)} curvas."
        )

    # Cada faixa possui exatamente uma Action.
    # A avaliação direta fica habilitada durante os testes.
    for nome, action in acoes.items():
        track = ad.nla_tracks.new()
        track.name = nome

        strip = track.strips.new(nome, 1, action)
        strip.name = nome
        strip.blend_type = 'REPLACE'
        strip.extrapolation = 'NOTHING'
        strip.influence = 1.0
        strip.repeat = 1.0

    ad.action = None
    ad.use_nla = False

    exigir(
        len(ad.nla_tracks) == len(ANIMACOES),
        "Nem todas as faixas NLA foram criadas."
    )

    return acoes


def pose_reposo(arm):
    ad = arm.animation_data

    if ad:
        ad.use_nla = False
        ad.action = None

    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)

    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()


def avaliar_vertices(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    avaliado = obj.evaluated_get(depsgraph)

    mesh = avaliado.to_mesh()

    try:
        coords = ler_vertices(mesh)

        exigir(
            len(coords) == len(obj.data.vertices),
            "O modificador alterou a quantidade de vértices."
        )

        matriz = np.asarray(avaliado.matrix_world, dtype=np.float64)

        return coords @ matriz[:3, :3].T + matriz[:3, 3]

    finally:
        avaliado.to_mesh_clear()


# =====================================================================
# AUDITORIA DAS DEFORMAÇÕES
# =====================================================================

def auditar_animacoes(obj, arm, acoes, p, edges):
    log("Avaliando a malha deformada em todos os quadros.")

    scene = bpy.context.scene

    pose_reposo(arm)

    repouso = avaliar_vertices(obj)

    erro = float(np.max(np.abs(repouso - p)))

    exigir(
        erro < 0.000035,
        f"A pele altera a pose de repouso. Erro máximo {erro:.8f}."
    )

    comprimento = np.linalg.norm(
        repouso[edges[:, 0]] - repouso[edges[:, 1]], axis=1
    )

    validas = comprimento > 1.0e-6

    descartadas = int(np.count_nonzero(~validas))

    if descartadas:
        aviso(
            f"{descartadas} arestas menores que 10⁻⁶ "
            "foram excluídas da análise de razões."
        )

    e = edges[validas]
    l0 = comprimento[validas]

    exigir(len(e) > 1000, "Poucas arestas válidas para auditoria.")

    relatorio = {}

    for nome, action in acoes.items():
        ad = arm.animation_data

        ad.use_nla = False
        ad.action = action

        duracao = ANIMACOES[nome]

        maxima_por_aresta = np.zeros(len(e), dtype=np.float64)
        pico_p999 = 0.0
        pico_absoluto = 0.0
        frame_pico = 1
        minimo_chao = np.inf

        primeiro = None
        ultimo = None

        for frame in range(1, duracao + 2):
            scene.frame_set(frame)
            coords = avaliar_vertices(obj)

            exigir(
                np.isfinite(coords).all(),
                f"Deformação não finita em {nome}, quadro {frame}."
            )

            if frame == 1:
                primeiro = coords.copy()

            if frame == duracao + 1:
                ultimo = coords.copy()

            comprimento_animado = np.linalg.norm(
                coords[e[:, 0]] - coords[e[:, 1]], axis=1
            )

            razoes = comprimento_animado / l0

            maxima_por_aresta = np.maximum(maxima_por_aresta, razoes)

            p999 = float(np.percentile(razoes, 99.9))
            maximo = float(razoes.max())

            if p999 > pico_p999:
                pico_p999 = p999
                frame_pico = frame

            pico_absoluto = max(pico_absoluto, maximo)
            minimo_chao = min(minimo_chao, float(coords[:, 2].min()))

        p999_por_aresta = float(np.percentile(maxima_por_aresta, 99.9))

        log(
            f"  {nome:<8} P99,9 máximo por quadro {pico_p999:.5f}× "
            f"(quadro {frame_pico}), "
            f"P99,9 dos máximos por aresta {p999_por_aresta:.5f}×, "
            f"máximo absoluto {pico_absoluto:.5f}×, "
            f"Z mínimo {minimo_chao:.5f}."
        )

        if pico_p999 > ESTICAMENTO_AVISO:
            aviso(
                f"Revisar a deformação de {nome} no quadro {frame_pico}. "
                f"P99,9 = {pico_p999:.4f}×."
            )

        exigir(
            pico_p999 < ESTICAMENTO_ABORTAR_P999,
            f"Esticamento excessivo em {nome}, quadro {frame_pico}."
        )

        if nome in CICLOS:
            erro_ciclo = float(
                np.max(np.linalg.norm(primeiro - ultimo, axis=1))
            )

            exigir(
                erro_ciclo < 0.00001,
                f"O ciclo {nome} não fecha na geometria deformada. "
                f"Erro {erro_ciclo:.8f}."
            )

            log(f"    Fechamento geométrico do ciclo: {erro_ciclo:.9f}")

        relatorio[nome] = {
            "p999_maximo_por_quadro": pico_p999,
            "p999_maximos_por_aresta": p999_por_aresta,
            "maximo_absoluto": pico_absoluto,
            "quadro_critico": frame_pico,
            "z_minimo": minimo_chao,
        }

    pose_reposo(arm)

    return relatorio


# =====================================================================
# EXPORTAÇÃO GLTF
# =====================================================================

def propriedades_exportador():
    try:
        rna = bpy.ops.export_scene.gltf.get_rna_type()
    except Exception as exc:
        raise ErroRig(
            "Não foi possível consultar as propriedades do exportador glTF."
        ) from exc

    return {p.identifier: p for p in rna.properties}


def configurar_exportacao(arquivo):
    props = propriedades_exportador()

    obrigatorias = {
        "filepath": str(arquivo),
        "export_format": 'GLB',
        "use_selection": True,
        "export_texcoords": True,
        "export_normals": True,
        "export_materials": 'EXPORT',
        "export_skins": True,
        "export_animations": True,
        "export_animation_mode": 'ACTIONS',
        "export_force_sampling": True,
        "export_frame_range": False,
        "export_yup": True,
    }

    for nome, valor in obrigatorias.items():
        exigir(
            nome in props,
            f"O exportador instalado não fornece a propriedade {nome}."
        )

        prop = props[nome]

        if prop.type == 'ENUM':
            opcoes = {item.identifier for item in prop.enum_items}

            exigir(
                valor in opcoes,
                f"Valor {valor} indisponível para {nome}. "
                f"Valores possíveis: {sorted(opcoes)}"
            )

    opcionais = {
        "export_apply": False,
        "export_all_influences": False,
        "export_influence_nb": 4,
        "export_def_bones": False,
        "export_leaf_bone": False,
        "export_anim_single_armature": True,
        "export_rest_position_armature": True,
        "export_optimize_animation_size": False,
        "export_frame_step": 1,
        "export_current_frame": False,
        "export_cameras": False,
        "export_lights": False,
        "export_extras": False,
        "export_tangents": False,
        "export_morph": False,
        "export_draco_mesh_compression_enable": False,
        "export_image_format": 'AUTO',
        "export_keep_originals": False,
    }

    kwargs = dict(obrigatorias)

    for nome, valor in opcionais.items():
        if nome not in props:
            continue

        prop = props[nome]

        if prop.type == 'ENUM':
            opcoes = {item.identifier for item in prop.enum_items}

            if valor not in opcoes:
                continue

        kwargs[nome] = valor

    return kwargs


def ler_glb(arquivo):
    with open(arquivo, "rb") as stream:
        cabecalho = stream.read(12)

        exigir(len(cabecalho) == 12, "Cabeçalho GLB incompleto.")

        magic, versao, tamanho = struct.unpack("<4sII", cabecalho)

        exigir(magic == b"glTF", "Assinatura GLB inválida.")
        exigir(versao == 2, "O GLB exportado não utiliza glTF 2.")
        exigir(
            tamanho == arquivo.stat().st_size,
            "O tamanho declarado no GLB não corresponde ao arquivo."
        )

        chunk = stream.read(8)

        exigir(len(chunk) == 8, "Chunk JSON ausente.")

        tamanho_json, tipo = struct.unpack("<II", chunk)

        exigir(tipo == 0x4E4F534A, "O primeiro chunk GLB não é JSON.")

        dados = stream.read(tamanho_json)

        documento = json.loads(
            dados.decode("utf-8").rstrip("\x00 \r\n\t")
        )

        binario = b""

        cab = stream.read(8)

        if len(cab) == 8:
            n, tipo = struct.unpack("<II", cab)

            exigir(tipo == 0x004E4942, "Chunk BIN inválido.")

            binario = stream.read(n)

            exigir(len(binario) == n, "Chunk binário truncado.")

    return documento, binario


def ler_accessor(doc, binario, indice):
    accessor = doc["accessors"][indice]

    exigir(
        "sparse" not in accessor,
        "A auditoria não suporta accessors esparsos."
    )

    view = doc["bufferViews"][accessor["bufferView"]]

    tipos = {
        5120: np.dtype("i1"),
        5121: np.dtype("u1"),
        5122: np.dtype("<i2"),
        5123: np.dtype("<u2"),
        5125: np.dtype("<u4"),
        5126: np.dtype("<f4"),
    }

    componentes_tipo = {
        "SCALAR": 1,
        "VEC2": 2,
        "VEC3": 3,
        "VEC4": 4,
        "MAT4": 16,
    }

    dtype = tipos[accessor["componentType"]]
    canais = componentes_tipo[accessor["type"]]

    offset = (
        int(view.get("byteOffset", 0))
        + int(accessor.get("byteOffset", 0))
    )

    quantidade = int(accessor["count"])

    stride = int(view.get("byteStride", dtype.itemsize * canais))

    exigir(
        offset + max(0, quantidade - 1) * stride
        + canais * dtype.itemsize <= len(binario),
        "Accessor aponta para fora do buffer GLB."
    )

    resultado = np.ndarray(
        shape=(quantidade, canais),
        dtype=dtype,
        buffer=binario,
        offset=offset,
        strides=(stride, dtype.itemsize)
    )

    if accessor.get("normalized", False) and dtype.kind in "ui":
        return resultado.astype(np.float64) / np.iinfo(dtype).max

    return resultado


def validar_glb(arquivo, dourado=False):
    log(f"Inspecionando estrutura e dados de {arquivo.name}.")

    doc, binario = ler_glb(arquivo)

    exigir(binario, "O GLB não contém dados binários.")
    exigir(doc.get("meshes"), "O GLB não contém malha.")
    exigir(doc.get("skins"), "O GLB não contém skin.")
    exigir(doc.get("textures"), "O GLB não contém texturas.")
    exigir(doc.get("images"), "O GLB não contém imagens.")

    exigir(
        all(
            "bufferView" in image
            for image in doc["images"]
        ),
        "O arquivo depende de imagens externas."
    )

    exigir(
        len(doc["meshes"]) == 1,
        "A exportação produziu mais de uma malha."
    )

    skins = doc["skins"]

    exigir(
        any(len(skin.get("joints", [])) >= 15 for skin in skins),
        "O esqueleto exportado possui poucas juntas."
    )

    nomes_materiais = {
        m.get("name", "") for m in doc.get("materials", [])
    }

    if dourado:
        exigir(
            "faixa" in nomes_materiais,
            "O material faixa não foi gravado na variante."
        )

    for mesh in doc["meshes"]:
        for primitiva in mesh["primitives"]:
            atributos = primitiva["attributes"]

            exigir(
                "JOINTS_0" in atributos and "WEIGHTS_0" in atributos,
                "Uma primitiva do GLB ficou sem pesos ou juntas."
            )

            exigir(
                "JOINTS_1" not in atributos and "WEIGHTS_1" not in atributos,
                "O GLB contém mais de quatro influências por vértice."
            )

            pesos = ler_accessor(
                doc, binario, atributos["WEIGHTS_0"]
            ).astype(np.float64)

            exigir(
                pesos.shape[1] == 4,
                "O GLB não armazena os pesos como VEC4."
            )

            somas = pesos.sum(axis=1)

            exigir(
                np.isfinite(pesos).all()
                and somas.min() > 0.998
                and somas.max() < 1.002,
                "Os pesos do GLB exportado não estão normalizados."
            )

    animacoes = doc.get("animations", [])
    nomes = [a.get("name", "") for a in animacoes]

    exigir(
        len(animacoes) == len(ANIMACOES)
        and set(nomes) == set(ANIMACOES),
        f"Actions esperadas: {list(ANIMACOES)}. "
        f"Animações encontradas: {nomes}."
    )

    for anim in animacoes:
        nome = anim["name"]
        esperado = ANIMACOES[nome] / FPS

        exigir(
            anim.get("channels") and anim.get("samplers"),
            f"A animação {nome} está vazia."
        )

        inicio = np.inf
        fim = -np.inf
        rotacoes = 0

        for sampler in anim["samplers"]:
            tempos = ler_accessor(doc, binario, sampler["input"])[:, 0]

            exigir(
                len(tempos) >= 1 and np.isfinite(tempos).all(),
                f"Tempos inválidos na animação {nome}."
            )

            exigir(
                np.all(np.diff(tempos) > 0.0),
                f"Tempos repetidos ou regressivos em {nome}."
            )

            inicio = min(inicio, float(tempos.min()))
            fim = max(fim, float(tempos.max()))

        for canal in anim["channels"]:
            if canal["target"].get("path") == "rotation":
                rotacoes += 1

            if nome in CICLOS:
                sampler = anim["samplers"][canal["sampler"]]

                valores = ler_accessor(
                    doc, binario, sampler["output"]
                ).astype(np.float64)

                exigir(
                    np.isfinite(valores).all(),
                    f"Valores não finitos na animação exportada {nome}."
                )

                if sampler.get("interpolation") == "CUBICSPLINE":
                    valores = valores[1::3]

                caminho = canal["target"].get("path")

                if caminho == "rotation":
                    diferenca = min(
                        np.linalg.norm(valores[0] - valores[-1]),
                        np.linalg.norm(valores[0] + valores[-1])
                    )
                else:
                    diferenca = np.linalg.norm(valores[0] - valores[-1])

                exigir(
                    diferenca < 0.00035,
                    f"O ciclo {nome} perdeu a continuidade no GLB."
                )

        exigir(rotacoes >= 3, f"A animação {nome} tem poucas rotações.")

        duracao = fim - inicio

        exigir(
            abs(duracao - esperado) < 0.0015,
            f"Duração exportada de {nome}: {duracao:.6f} s. "
            f"Esperado: {esperado:.6f} s."
        )

        log(
            f"  GLB {nome:<8} {duracao:.3f} s, "
            f"{len(anim['channels'])} canais."
        )

    log(
        f"GLB validado, {arquivo.stat().st_size / 1048576:.2f} MiB."
    )


def exportar(obj, arm, arquivo, dourado=False):
    pose_reposo(arm)

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = max(ANIMACOES.values()) + 1
    scene.render.fps = FPS
    scene.render.fps_base = 1.0

    ativar(arm)
    obj.select_set(True)

    ad = arm.animation_data

    ad.action = None

    for track in ad.nla_tracks:
        track.mute = False
        track.is_solo = False

    ad.use_nla = True

    bpy.context.view_layer.update()

    # A extensão temporária continua sendo GLB para o exportador
    # não adicionar uma segunda extensão ao nome.
    temporario = arquivo.with_name(
        f".{arquivo.stem}.parcial_{os.getpid()}.glb"
    )

    kwargs = configurar_exportacao(temporario)

    log(f"Exportando {arquivo.name} em modo ACTIONS.")

    try:
        resultado = bpy.ops.export_scene.gltf(**kwargs)

        exigir(
            'FINISHED' in resultado,
            f"O exportador glTF falhou para {arquivo.name}."
        )

        exigir(
            temporario.is_file() and temporario.stat().st_size > 1024,
            "O exportador não produziu um GLB utilizável."
        )

        validar_glb(temporario, dourado=dourado)

        os.replace(temporario, arquivo)

    finally:
        ad.use_nla = False
        ad.action = None
        pose_reposo(arm)


# =====================================================================
# FOTOGRAFIA COM CYCLES
# =====================================================================

def apontar(obj, alvo):
    direcao = vetor(alvo) - obj.location

    exigir(direcao.length > 0.001, "Câmera ou luz sem direção válida.")

    obj.rotation_euler = direcao.to_track_quat('-Z', 'Y').to_euler()


def adicionar_luz(nome, posicao, potencia, tamanho, cor, alvo):
    dados = bpy.data.lights.new(nome, type='AREA')
    dados.energy = float(potencia)
    dados.shape = 'DISK'
    dados.size = float(tamanho)
    dados.color = tuple(float(v) for v in cor)

    obj = bpy.data.objects.new(nome, dados)
    bpy.context.scene.collection.objects.link(obj)

    obj.location = vetor(posicao)
    apontar(obj, alvo)

    return obj


def preparar_estudio():
    log("Preparando estúdio Cycles em CPU.")

    scene = bpy.context.scene

    scene.render.engine = 'CYCLES'

    exigir(
        hasattr(scene, "cycles"),
        "Cycles não foi inicializado."
    )

    scene.cycles.device = 'CPU'
    scene.cycles.samples = AMOSTRAS
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.seed = 1947

    scene.render.threads_mode = 'FIXED'
    scene.render.threads = NUCLEOS

    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100

    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0

    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.quality = 95

    scene.render.film_transparent = False
    scene.render.use_file_extension = True

    scene.render.use_motion_blur = False

    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    world = bpy.data.worlds.new("Fundo_azul_acinzentado")
    world.use_nodes = True

    scene.world = world

    nodes = world.node_tree.nodes
    links = world.node_tree.links

    nodes.clear()

    output = nodes.new("ShaderNodeOutputWorld")
    iluminacao = nodes.new("ShaderNodeBackground")
    fundo = nodes.new("ShaderNodeBackground")
    caminho = nodes.new("ShaderNodeLightPath")
    mistura = nodes.new("ShaderNodeMixShader")

    iluminacao.inputs["Color"].default_value = (
        0.35, 0.42, 0.52, 1.0
    )
    iluminacao.inputs["Strength"].default_value = 0.22

    fundo.inputs["Color"].default_value = (
        0.205, 0.285, 0.365, 1.0
    )
    fundo.inputs["Strength"].default_value = 0.95

    links.new(caminho.outputs["Is Camera Ray"], mistura.inputs[0])
    links.new(iluminacao.outputs[0], mistura.inputs[1])
    links.new(fundo.outputs[0], mistura.inputs[2])
    links.new(mistura.outputs[0], output.inputs["Surface"])

    alvo = (0.0, 0.0, 0.49)

    adicionar_luz(
        "Principal_quente",
        (-1.25, -1.45, 1.85),
        100.0,
        1.25,
        (1.0, 0.775, 0.565),
        alvo
    )

    adicionar_luz(
        "Contra_fria",
        (0.95, 1.15, 1.55),
        135.0,
        0.95,
        (0.48, 0.70, 1.0),
        alvo
    )

    adicionar_luz(
        "Preenchimento",
        (1.15, -1.40, 0.95),
        34.0,
        1.50,
        (0.78, 0.875, 1.0),
        alvo
    )

    camera_data = bpy.data.cameras.new("Camera_fotografica")
    camera_data.type = 'ORTHO'
    camera_data.clip_start = 0.01
    camera_data.clip_end = 100.0

    camera = bpy.data.objects.new("Camera_fotografica", camera_data)
    scene.collection.objects.link(camera)

    scene.camera = camera

    return camera


def enquadrar(camera, pontos, azimute, elevacao):
    centro = 0.5 * (
        pontos.min(axis=0) + pontos.max(axis=0)
    )

    a = azimute * RAD
    e = elevacao * RAD

    direcao = np.array([
        math.sin(a) * math.cos(e),
        -math.cos(a) * math.cos(e),
        math.sin(e),
    ])

    camera.location = vetor(centro + 3.2 * direcao)
    apontar(camera, centro)

    bpy.context.view_layer.update()

    rot = np.asarray(
        camera.matrix_world.to_3x3().inverted(),
        dtype=np.float64
    )

    locais = (pontos - centro) @ rot.T

    xmin, ymin = locais[:, :2].min(axis=0)
    xmax, ymax = locais[:, :2].max(axis=0)

    meio = np.array([
        (xmin + xmax) * 0.5,
        (ymin + ymax) * 0.5,
        0.0
    ])

    deslocamento = meio @ rot

    camera.location += vetor(deslocamento)

    largura = xmax - xmin
    altura = ymax - ymin

    aspecto = RES_X / RES_Y

    camera.data.ortho_scale = float(
        max(largura, altura * aspecto) * 1.16
    )

    bpy.context.view_layer.update()


def renderizar_foto(obj, camera, arquivo, azimute, elevacao):
    scene = bpy.context.scene

    pontos = avaliar_vertices(obj)

    enquadrar(camera, pontos, azimute, elevacao)

    scene.render.filepath = str(arquivo)

    log(f"Renderizando {arquivo.name}.")

    resultado = bpy.ops.render.render(write_still=True)

    exigir(
        'FINISHED' in resultado,
        f"O Cycles falhou ao renderizar {arquivo.name}."
    )

    exigir(
        arquivo.is_file() and arquivo.stat().st_size > 1024,
        f"A fotografia {arquivo.name} não foi gravada corretamente."
    )

    with open(arquivo, "rb") as stream:
        exigir(
            stream.read(2) == b"\xff\xd8",
            f"O arquivo {arquivo.name} não é um JPEG válido."
        )


def fotografar(obj, arm, acoes, pasta):
    camera = preparar_estudio()

    scene = bpy.context.scene

    pose_reposo(arm)

    renderizar_foto(
        obj, camera, pasta / "repouso_0.jpg",
        azimute=0.0,
        elevacao=4.0
    )

    vistas = {
        "parado": (-14.0, 0.0, 17.0),
        "anda": (-24.0, 12.0, 29.0),
        "abriga": (-16.0, 0.0, 23.0),
        "nega": (12.0, -8.0, -22.0),
        "canta": (-20.0, 14.0, 26.0),
    }

    for nome, momentos in FOTOS.items():
        arm.animation_data.use_nla = False
        arm.animation_data.action = acoes[nome]

        duracao = ANIMACOES[nome]

        for numero, momento in enumerate(momentos, start=1):
            frame = 1 + int(round(duracao * momento))

            scene.frame_set(frame)
            bpy.context.view_layer.update()

            renderizar_foto(
                obj,
                camera,
                pasta / f"{nome}_{numero}.jpg",
                azimute=vistas[nome][numero - 1],
                elevacao=5.0 if nome != "canta" else 2.0
            )

    pose_reposo(arm)


# =====================================================================
# RELATÓRIO FINAL
# =====================================================================

def relatorio_malha(obj):
    mesh = obj.data

    p = ler_vertices(mesh)
    edges = ler_arestas(mesh)

    _, contagens = componentes(len(p), edges)

    altura = float(np.ptp(p[:, 2]))
    largura = float(np.ptp(p[:, 0]))
    profundidade = float(np.ptp(p[:, 1]))

    log("=" * 68)
    log("RELATÓRIO GEOMÉTRICO")
    log(f"Vértices: {len(mesh.vertices):,}")
    log(f"Arestas: {len(mesh.edges):,}")
    log(f"Faces: {len(mesh.polygons):,}")
    log(f"Componentes conexos: {len(contagens)}")
    log(
        "Vértices por componente, em ordem decrescente: "
        + ", ".join(
            str(int(v)) for v in sorted(contagens, reverse=True)[:20]
        )
    )

    log(f"Altura: {altura:.8f}")
    log(f"Largura: {largura:.8f}")
    log(f"Profundidade: {profundidade:.8f}")
    log(f"Chão: Z={p[:, 2].min():.9f}")

    log(f"Caixa mínima: {np.round(p.min(axis=0), 6)}")
    log(f"Caixa máxima: {np.round(p.max(axis=0), 6)}")

    log("=" * 68)

    exigir(
        abs(altura - ALTURA_FINAL) < 0.00002,
        "A altura final não é uma unidade."
    )

    exigir(
        abs(float(p[:, 2].min())) < 0.00001,
        "A malha não está apoiada em Z=0."
    )

    exigir(
        0.22 < largura < 1.10,
        "A largura final é incompatível com a anatomia esperada."
    )

    exigir(
        len(contagens) <= 100,
        "A limpeza deixou componentes desconectados demais."
    )


# =====================================================================
# EXECUÇÃO PRINCIPAL
# =====================================================================

def main():
    import tempfile

    entrada, saida, variante, fotos = argumentos()

    verificar_blender()

    log(f"Blender {bpy.app.version_string}")
    log(f"Entrada: {entrada}")
    log(f"Saída principal: {saida}")
    log(f"Variante dourada: {variante}")
    log(f"Fotografias: {fotos}")

    p, f, uv, material, textura, nome_uv = importar(entrada)

    scene = bpy.context.scene

    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = max(ANIMACOES.values()) + 1

    scene.render.threads_mode = 'FIXED'
    scene.render.threads = NUCLEOS

    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    p, f, uv = soldar(p, f, uv, nome_uv)

    p, limiar = detectar_tabua(p, f, uv, textura)

    p, f, uv = refinar_base(p, f, uv)

    campo = campo_de_corte(p, f, uv, textura, limiar)

    p, f, uv = recortar_campo(p, f, uv, campo)

    p, f, uv = remover_residuos(p, f, uv)

    obj = fechar_solas(p, f, uv, material, nome_uv)

    p = ler_vertices(obj.data)
    edges = ler_arestas(obj.data)

    p = centralizar(p)

    p = corrigir_cabeca(p, edges)

    # Reafirma a altura e a origem depois da correção da cabeça.
    p = centralizar(p) * ALTURA_FINAL

    escrever_vertices(obj.data, p)

    obj.matrix_world = Matrix.Identity(4)

    bpy.context.view_layer.update()

    # Releitura após conversão das coordenadas para float32 do Blender.
    p = ler_vertices(obj.data)

    relatorio_malha(obj)

    ref = referencias_anatomicas(p, edges)

    arm, definicoes = criar_esqueleto(ref)

    W, nomes = calcular_pesos(
        obj, arm, definicoes, p, edges, ref
    )

    # Libera a matriz densa assim que seus valores forem conferidos.
    del W

    acoes = criar_acoes(arm, ref, definicoes)

    relatorio = auditar_animacoes(
        obj, arm, acoes, p, edges
    )

    # Primeiro GLB com a textura original e as solas pretas.
    exportar(obj, arm, saida, dourado=False)

    with tempfile.TemporaryDirectory(
        prefix="pinguim_faixa_"
    ) as pasta:
        mat_faixa, faces_faixa = pintar_faixa(
            obj,
            textura,
            p,
            ref,
            Path(pasta)
        )

        mesh = obj.data

        indices_originais = np.empty(
            len(mesh.polygons), dtype=np.int32
        )

        mesh.polygons.foreach_get(
            "material_index", indices_originais
        )

        mesh.materials.append(mat_faixa)
        indice_faixa = len(mesh.materials) - 1

        indices_variante = indices_originais.copy()

        indices_variante[
            np.asarray(faces_faixa, dtype=np.int32)
        ] = indice_faixa

        mesh.polygons.foreach_set(
            "material_index", indices_variante
        )

        mesh.update()
        bpy.context.view_layer.update()

        try:
            exportar(obj, arm, variante, dourado=True)

        finally:
            # As fotografias solicitadas mostram a versão original.
            mesh.polygons.foreach_set(
                "material_index", indices_originais
            )

            mesh.materials.pop(index=indice_faixa)
            mesh.update()
            bpy.context.view_layer.update()

    fotografar(obj, arm, acoes, fotos)

    esperadas = [fotos / "repouso_0.jpg"]

    for nome in ANIMACOES:
        for numero in range(1, 4):
            esperadas.append(fotos / f"{nome}_{numero}.jpg")

    exigir(
        all(arq.is_file() and arq.stat().st_size > 1024 for arq in esperadas),
        "O conjunto de fotografias ficou incompleto."
    )

    log("=" * 68)
    log("PROCESSAMENTO CONCLUÍDO")
    log(f"GLB original: {saida}")
    log(f"GLB dourado: {variante}")
    log(f"Fotografias JPEG: {len(esperadas)}")
    log(f"Ossos: {len(definicoes)}")
    log(f"Ossos deformadores: {len(nomes)}")
    log(f"Actions: {', '.join(acoes.keys())}")
    log("Esticamento P99,9 máximo por quadro:")

    for nome, dados in relatorio.items():
        log(
            f"  {nome:<8} "
            f"{dados['p999_maximo_por_quadro']:.5f}× "
            f"no quadro {dados['quadro_critico']}"
        )

    log(f"Tempo total: {(time.perf_counter() - INICIO) / 60.0:.2f} min")
    log("=" * 68)


if __name__ == "__main__":
    try:
        main()

    except ErroRig as exc:
        print(
            "\n"
            "============================================================\n"
            "ERRO DE VALIDAÇÃO DO PINGUIM\n"
            f"{exc}\n"
            "O processamento foi interrompido para evitar uma saída inválida.\n"
            "============================================================\n",
            file=sys.stderr,
            flush=True
        )

        sys.exit(1)

    except Exception as exc:
        print(
            "\n"
            "============================================================\n"
            "ERRO INESPERADO DURANTE O PROCESSAMENTO\n"
            f"{type(exc).__name__}: {exc}\n"
            "============================================================\n",
            file=sys.stderr,
            flush=True
        )

        traceback.print_exc()
        sys.exit(1)
