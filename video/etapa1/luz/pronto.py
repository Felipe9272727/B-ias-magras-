"""pronto.py: a cena de um plano montada UMA vez e tocada depois, sem montar nada.
  congela=<pasta>   (num processador qualquer, de graça) monta como sempre, passa por todos os quadros pedidos e grava cena.blend, fotos/ e, em mov/, só o que muda de um quadro para o outro
  pronto=<pasta>    (na placa) abre o arquivo em segundos e, por quadro, só troca os números que mudam: nenhum bloco roda, nenhuma conta de areia é refeita
  pronto=auto       o mesmo, mas acha a marca do plano em luz/prontos.txt e baixa do release; se não houver ou estiver velha, monta como sempre
  rapido/completa.sh <plano> faz tudo no GitHub: grava, prova que a imagem é igual e sobe no release
Uma pasta vale para UM plano e UM tamanho de imagem (o sorteio dos grãos depende dos dois). Os quadros são os mesmos números que os blocos calcularam, bit a bit.
Quem quiser conferir o que o Blender refaz a cada quadro liga espia=1."""
import ast, fcntl, hashlib, json, os, queue, re, resource, shutil, subprocess, sys, threading, time
import bpy
import numpy as np

TIPO = {'FLOAT': ('value', 1, np.float32), 'INT': ('value', 1, np.int32), 'FLOAT_VECTOR': ('vector', 3, np.float32), 'FLOAT2': ('vector', 2, np.float32), 'FLOAT_COLOR': ('color', 4, np.float32), 'BYTE_COLOR': ('color_srgb', 4, np.float32),
        'BOOLEAN': ('value', 1, bool), 'INT8': ('value', 1, np.int8), 'QUATERNION': ('value', 4, np.float32), 'INT32_2D': ('value', 2, np.int32)}
igual = lambda a, b: a.shape == b.shape and a.dtype == b.dtype and a.tobytes() == b.tobytes()


# ---------- os números de cada coisa ----------
def le_malha(me):
    """todos os números de uma malha: posição e cada atributo (o que começa com ponto é a fiação interna, que não muda)"""
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); d = {'co': v.reshape(-1, 3)}
    for a in me.attributes:
        if a.name[0] == '.' or a.name == 'position' or a.data_type not in TIPO: continue
        p, k, t = TIPO[a.data_type]; v = np.empty(len(a.data) * k, t); a.data.foreach_get(p, v); d[f'{a.domain}|{a.data_type}|{a.name}'] = v.reshape(-1, k)
    if len(me.polygons): a, b = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32); me.loops.foreach_get('vertex_index', a); me.polygons.foreach_get('loop_start', b); d['#cantos'], d['#faces'] = a[:, None], b[:, None]      # quem liga com quem: só muda na malha que nasce de novo (a poça dentro da pegada)
    return d


def poe_malha(me, d, quais):
    """escreve os números. Se a nuvem de pontos mudou de tamanho, ela é refeita no lugar (a malha continua a mesma para o Blender, e por isso nada em volta é refeito)"""
    if len(me.vertices) != len(d['co']) or '#cantos' in quais or '#faces' in quais or len(me.loops) != len(d.get('#cantos', ())):
        me.clear_geometry(); me.vertices.add(len(d['co'])); quais = list(d)
        if '#faces' in d: me.loops.add(len(d['#cantos'])); me.polygons.add(len(d['#faces'])); me.loops.foreach_set('vertex_index', d['#cantos'].ravel()); me.polygons.foreach_set('loop_start', d['#faces'].ravel()); me.update(calc_edges=True)
    for k in quais:
        if k[0] == '#': continue
        if k == 'co': me.vertices.foreach_set('co', d[k].ravel()); continue
        dom, tipo, nome = k.split('|', 2); a = me.attributes.get(nome) or me.attributes.new(nome, tipo, dom); a.data.foreach_set(TIPO[tipo][0], d[k].ravel())
    if len(me.polygons): me.update()
    else: me.update_tag()


def arvores():
    for g in bpy.data.node_groups: yield 'G|' + g.name, g
    for t, L in (('M', bpy.data.materials), ('W', bpy.data.worlds), ('L', bpy.data.lights)):
        for x in L:
            if x.node_tree: yield f'{t}|{x.name}', x.node_tree


def arvore(nome): t, n = nome.split('|', 1); return bpy.data.node_groups[n] if t == 'G' else dict(M=bpy.data.materials, W=bpy.data.worlds, L=bpy.data.lights)[t][n].node_tree


def le_nos():
    """os números soltos dos nós (relógios, ajustes) e a foto de cada nó de imagem"""
    num, foto = {}, {}
    for nome, nt in arvores():
        for n in nt.nodes:
            if getattr(n, 'image', None): foto[(nome, n.name)] = n.image
            for lado, S in (('o', n.outputs if n.type in ('VALUE', 'RGB') else ()), ('i', n.inputs)):
                for i, s in enumerate(S):
                    if s.type in ('VALUE', 'INT', 'BOOLEAN', 'VECTOR', 'RGBA', 'ROTATION') and not (lado == 'i' and s.is_linked): v = s.default_value; num[(nome, n.name, lado, i)] = tuple(v) if hasattr(v, '__len__') else v
    return num, foto


def le_objetos():
    r = {}
    for o in bpy.data.objects: solto = o.animation_data is None or o.animation_data.action is None; r[o.name] = dict(hide_render=o.hide_render, **(dict(location=tuple(o.location), rotation_mode=o.rotation_mode, giro=tuple(o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler), scale=tuple(o.scale)) if solto and o.rotation_mode != 'AXIS_ANGLE' else {}))
    return r


def le_cena(c): return dict(exposicao=c.view_settings.exposure, camera=c.camera.name, props={k: c[k] for k in c.keys() if isinstance(c[k], (int, float))})


def le_foto(im):
    w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(h, w, 4)


def resume_foto(im):
    """(como refazer, números): só os canais que dizem alguma coisa"""
    p = le_foto(im); c = [i for i in range(3) if i == 0 or not (p[..., i] == p[..., 0]).all()]; um = bool((p[..., 3] == 1).all()); c += [] if um else [3]
    return dict(nome=im.name, canais=c, um=um, real=im.is_float, cor=im.colorspace_settings.name, alfa=im.alpha_mode), p[..., c]


def nova_foto(x, v, usa=None):
    """`usa`: uma foto velha do mesmo tamanho para reescrever. Criar ou apagar qualquer coisa no meio do plano faz o Blender refazer as relações, e aí o Cycles recebe TODAS as malhas de novo"""
    h, w = v.shape[:2]; p = np.ones((h, w, 4), np.float32); p[..., :3] = v[..., :1]
    for j, i in enumerate(x['canais']): p[..., i] = v[..., j]
    im = usa or bpy.data.images.new(x['nome'], w, h, alpha=True, float_buffer=x['real'], is_data=x['cor'] == 'Non-Color'); im.colorspace_settings.name = x['cor']; im.alpha_mode = x['alfa']; im.pixels.foreach_set(p.ravel()); im.update(); return im


def regras(c):
    """todos os ajustes de render da cena, para saber quais a montagem mudou depois do `ajusta`"""
    r = {}
    for nome, x in (('cycles', c.cycles), ('render', c.render), ('view_settings', c.view_settings)):
        for p in x.bl_rna.properties:
            if p.is_readonly or p.type not in ('BOOLEAN', 'INT', 'FLOAT', 'ENUM', 'STRING') or p.identifier in ('filepath', 'exposure'): continue
            try: v = getattr(x, p.identifier); r[f'{nome}.{p.identifier}'] = list(v) if getattr(p, 'is_array', False) else sorted(v) if isinstance(v, set) else v
            except Exception: pass
    return r


# ---------- o espião: quem o Blender marca como mudado a cada quadro ----------
class Espia:
    """modo 'VIEWPORT': junta o que foi mexido na cena (para gravar). modo 'RENDER': conta o que o Cycles vai receber de novo"""
    def __init__(s, modo): s.modo = modo; s.malhas, s.outros, s.visto = set(), {}, None; bpy.app.handlers.depsgraph_update_post.append(s.ouve); bpy.app.handlers.frame_change_post.append(s.ouve)
    def ouve(s, cena, dep=None):
        if dep is None or dep.mode != s.modo: return
        if s.modo == 'RENDER':
            if s.visto == cena.frame_current or cena.frame_subframe: return
            s.visto = cena.frame_current; c = {}
            for u in dep.updates: t = type(u.id).__name__; k = t + ('+geo' if u.is_updated_geometry else '') + ('+lugar' if u.is_updated_transform else '') + ('+tinta' if u.is_updated_shading else ''); c.setdefault(k, []).append(u.id.name)
            print('ESPIA quadro', cena.frame_current + 1, {k: (len(v), v[:9]) for k, v in sorted(c.items())}, flush=True); return
        for u in dep.updates:
            i = u.id.original
            if isinstance(i, bpy.types.Mesh): s.malhas.add(i.name)
            elif isinstance(i, bpy.types.Object):
                if u.is_updated_geometry and i.type == 'MESH': s.malhas.add(i.data.name)
            else: s.outros.setdefault(type(i).__name__, set()).add(i.name)
    def para(s): bpy.app.handlers.depsgraph_update_post.remove(s.ouve); bpy.app.handlers.frame_change_post.remove(s.ouve)


# ---------- os grãos perto das pegadas: quase todos estão parados em cada momento ----------
def ilha(me):
    """o número que o Cycles dá a cada pedaço solto de malha (Random Per Island), refeito igual: o grão junto fica com a mesma cor do grão solto"""
    n = len(me.vertices); pai, alto = list(range(n)), [0] * n; E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E)
    def raiz(x):
        r = x
        while pai[r] != r: r = pai[r]
        while pai[x] != r: pai[x], x = r, pai[x]
        return r
    for a, b in E.reshape(-1, 2).tolist():
        a, b = raiz(a), raiz(b)
        if a == b: continue
        if alto[a] < alto[b]: a, b = b, a
        pai[b] = a; alto[a] += alto[a] == alto[b]
    v = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', v); k = raiz(int(v[0])); M = 0xffffffff; gira = lambda x, q: ((x << q) | (x >> (32 - q))) & M; a = b = c = (0xdeadbeef + 4 + 13) & M; a = (a + k) & M
    c ^= b; c = (c - gira(b, 14)) & M; a ^= c; a = (a - gira(c, 11)) & M; b ^= a; b = (b - gira(a, 25)) & M; c ^= b; c = (c - gira(b, 16)) & M; a ^= c; a = (a - gira(c, 4)) & M; b ^= a; b = (b - gira(a, 14)) & M; c ^= b; c = (c - gira(b, 24)) & M
    return np.float32(np.float32(c) * np.float32(1. / 4294967295.))


def prepara_descanso(cena, quem, TEM, graos, alivia):
    """põe na cena, desligados, as formas leves e a malha vazia de quem descansa. A regra de tamanho é a da malha única (alivia.py): menos faces quanto menor o grão na tela"""
    f0 = graos.formas(0); F = [[alivia.oito(f) for f in f0], f0, graos.formas(1), [alivia.quatro(f) for f in f0]]; N = len(f0); col = quem.modifiers['instancias'].node_group; info = next(n for n in col.nodes if n.type == 'COLLECTION_INFO'); cheia = info.inputs['Collection'].default_value
    fontes = sorted(cheia.objects, key=lambda o: o.name); tons = np.array([ilha(o.data) for o in fontes], np.float32); mats = [o.data.materials[0] for o in fontes]; leves = {}
    def sem_ilha(m):
        if m.name not in leves:
            c = m.copy(); c.name = m.name + '_leve'; leves[m.name] = c
            for n in c.node_tree.nodes:
                if n.type == 'NEW_GEOMETRY':
                    for l in list(n.outputs['Random Per Island'].links): v = c.node_tree.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 0.; c.node_tree.links.new(v.outputs[0], l.to_socket)
        return leves[m.name]
    nova = bpy.data.collections.new('graos_leves'); dados = {}
    for L, lista in enumerate(F):
        for k, (m, V, T) in enumerate(lista):
            V, T = np.asarray(V, np.float32), np.asarray(T, np.int32); me = bpy.data.meshes.new(f'leve_{L}{k:03d}'); me.from_pydata(V.tolist(), [], T.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.materials.append(sem_ilha(mats[k])); nova.objects.link(bpy.data.objects.new(me.name, me)); dados[f'V{L}_{k}'], dados[f'F{L}_{k}'] = V, T
    for k, o in enumerate(fontes): me = o.data.copy(); me.name = f'leve_4{k:03d}'; me.materials[0] = sem_ilha(mats[k]); nova.objects.link(bpy.data.objects.new(me.name, me))                 # o grande demais na tela segue inteiro
    g = col.copy(); g.name = 'planta_graos_leves'; g.use_fake_user = True; next(n for n in g.nodes if n.type == 'COLLECTION_INFO').inputs['Collection'].default_value = nova
    tintas = [alivia.tinta_junta(next(x for x in bpy.data.materials if x.name == 'grao_' + m or x.name.startswith('grao_' + m + '.') and not x.name.endswith(('_junto', '_leve')))) for m in graos.NOMES]
    me = bpy.data.meshes.new('graos_descanso'); [me.materials.append(t) for t in tintas]; o = bpy.data.objects.new('graos_descanso', me); cena.collection.objects.link(o); o.hide_render = True; o.cycles.use_motion_blur = False; o.cycles.use_deform_motion = False
    for k, (m, V, T) in enumerate(graos.formas(2)): dados[f'V5_{k}'], dados[f'F5_{k}'] = np.asarray(V, np.float32), np.asarray(T, np.int32)
    return dict(dados, tons=tons, N=np.int32(N), T=np.int32(len(tintas)))


def giro(r):
    (a, b, c), (d, e, f) = np.cos(r).T, np.sin(r).T; z = np.zeros_like(a); X = np.stack([z + 1, z, z, z, a, -d, z, d, a], 1).reshape(-1, 3, 3); Y = np.stack([b, z, e, z, z + 1, z, -e, z, b], 1).reshape(-1, 3, 3); Z = np.stack([c, -f, z, f, c, z, z, z, z + 1], 1).reshape(-1, 3, 3); return Z @ Y @ X


def junta(g, nivel, D):
    """a mesma conta de alivia.junta, só os números: um grão por linha -> uma malha"""
    N, nt = int(D['N']), int(D['T']); V, F, M, T, U, L = [], [], [], [], [], []; base = 0; q0 = g['qual'][:, 0] % N; ordem = np.argsort(nivel.astype(int) * N + q0, kind='stable'); chave = (nivel.astype(int) * N + q0)[ordem]; corta = np.flatnonzero(np.r_[True, chave[1:] != chave[:-1]]); fim = np.r_[corta[1:], len(chave)]
    for a, b in zip(corta, fim):
        if a == b: continue
        i = ordem[a:b]; L0, q = divmod(int(chave[a]), N); v0, f0 = D[f'V{L0}_{q}'], D[f'F{L0}_{q}']; m, k = len(i), len(v0); W = np.einsum('mij,mkj->mki', giro(g['rot'][i]).astype(np.float32), v0[None] * g['esc'][i][:, None, :]) + g['co'][i][:, None, :]; V.append(W.reshape(-1, 3).astype(np.float32)); F.append((f0[None] + (base + np.arange(m, dtype=np.int32) * k)[:, None, None]).reshape(-1, 3)); base += m * k
        M.append(np.full(m * len(f0), q // (N // nt), np.int32)); T.append(np.repeat(g['tom'][i, 0], k)); U.append(np.repeat(g['umido'][i, 0], k)); L.append(np.tile(v0, (m, 1)))
    return [np.concatenate(x) for x in (V, F, M, T, U, L)] if V else None


def poe_junta(me, x):
    me.clear_geometry()
    if x is None: me.update_tag(); return
    V, F, M, T, U, L = x; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', M); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for a, tipo, v in (('tom', 'FLOAT', T), ('umido', 'FLOAT', U), ('local', 'FLOAT_VECTOR', L)): me.attributes.new(a, tipo, 'POINT').data.foreach_set('vector' if v.ndim > 1 else 'value', v.ravel())


# ---------- gravar ----------
def aperta(v):
    """números de uma superfície lisa (o mar): cada um vira a diferença para o vizinho, e os bytes vão separados por casa. Cabe em muito menos e volta idêntico, bit a bit"""
    u = v.view(f'u{v.itemsize}').copy(); u[1:] -= v.view(f'u{v.itemsize}')[:-1]; return u.T.copy().reshape(-1).view(np.uint8).reshape(-1, v.itemsize).T.copy()


def solta(b, forma, tipo):
    n = b.shape[0]; u = b.T.copy().reshape(-1).view(f'u{n}').reshape(forma[1], forma[0]).T; return np.cumsum(u, axis=0, dtype=f'u{n}').view(tipo)


class Fita:
    """guarda, quadro a quadro, a diferença para o quadro anterior"""
    def __init__(s, pasta): s.pasta = pasta; s.caixa, s.lista, s.emendas, s.peso = {}, [], [], {}
    def poe(s, v): k = f'a{len(s.caixa)}'; s.caixa[k] = v; return k
    def fecha(s, f): np.savez_compressed(f'{s.pasta}/mov/q{f:05d}.npz', lista=np.frombuffer(json.dumps(s.lista).encode(), np.uint8), **s.caixa); n = os.path.getsize(f'{s.pasta}/mov/q{f:05d}.npz'); s.caixa, s.lista = {}, []; return n


def emenda(a, b):
    """duas versões da mesma nuvem com alguns pontos a mais ou a menos no meio (os grãos que pulam): quantos pontos do começo e do fim são os mesmos"""
    k = [q for q in a if q in b and q.split('|')[-1] in ('tom', 'qual', 'umido', 'esc')]; n = min(len(a['co']), len(b['co'])); m1, m2 = np.ones(n, bool), np.ones(n, bool)
    if not k: return 0, 0
    for q in k: m1 &= (a[q][:n] == b[q][:n]).all(1); m2 &= (a[q][len(a[q]) - n:] == b[q][len(b[q]) - n:]).all(1)
    i = n if m1.all() else int(np.argmin(m1)); j = n if m2.all() else int(np.argmin(m2[::-1])); return i, min(j, n - i)


def grava_malha(fita, nome, a, b):
    """diferença de uma malha entre dois quadros"""
    if ('#cantos' in a or '#cantos' in b) and (a.keys() != b.keys() or any(a[k].shape != b[k].shape for k in a)): fita.lista.append(dict(que='malha', ob=nome, v={k: fita.poe(v) for k, v in b.items()})); return len(b['co'])
    if a.keys() != b.keys() or any(a[k].shape[0] != b[k].shape[0] for k in a):
        i, j = emenda(a, b) if a.keys() == b.keys() else (0, 0); n0, n1 = len(a['co']), len(b['co']); fita.emendas.append((nome, i, j)); fita.lista.append(dict(que='emenda', ob=nome, i=i, j=j, v={k: fita.poe(b[k][i:n1 - j]) for k in b})); a = {k: np.concatenate([a[k][:i], b[k][i:n1 - j], a[k][n0 - j:]]) for k in b} if i + j else b
    n = 0
    for k in b:
        if igual(a[k], b[k]): continue
        x = a[k] if b[k].dtype == bool else a[k].view(f'u{a[k].itemsize}'); y = b[k] if b[k].dtype == bool else b[k].view(f'u{b[k].itemsize}'); m = np.flatnonzero((x != y).any(1)); n = max(n, len(m))
        if len(m) > .6 * len(b[k]):
            c = np.flatnonzero((x != y).any(0)).tolist(); v = np.ascontiguousarray(b[k][:, c]); fita.peso.setdefault((nome, k), []).append((len(v), len(c), b[k].shape[1]))      # só as colunas que mudam (o mar sobe e desce: x e y ficam)
            fita.lista.append(dict(que='tudo', ob=nome, at=k, c=c, **(dict(v=fita.poe(aperta(v)), f=v.shape, t=v.dtype.str) if v.itemsize == 4 else dict(v=fita.poe(v)))))
        else: fita.lista.append(dict(que='parte', ob=nome, at=k, i=fita.poe(m.astype(np.int32)), v=fita.poe(b[k][m])))
    return n


class Vivos:
    """quem anda em cada quadro, grão por grão: no começo da nuvem os que alguma pata pisa, no fim os da areia simulada; no meio, os que pulam (esses são poucos e ficam sempre soltos)"""
    def __init__(s, a): s.muda, s.vel, s.i, s.j = [], [], 1 << 30, 1 << 30; a is not None and s.vel.append((a['POINT|FLOAT_VECTOR|vel'] != 0).any(1))
    def soma(s, a, b):
        if b is None: return
        v = (b['POINT|FLOAT_VECTOR|vel'] != 0).any(1); s.vel.append(v)
        if a is None: s.muda.append(None); return
        n0, n1 = len(a['co']), len(b['co']); i, j = (n1, 0) if n0 == n1 else emenda(a, b); s.i = min(s.i, i) if n0 != n1 else s.i; s.j = min(s.j, j) if n0 != n1 else s.j
        dif = lambda x, y: np.any([(x[c] != y[c]).any(1) for c in x if c[-4:] != '|vel'], 0); corta = lambda x, c: {k: v[c] for k, v in x.items()}; m = np.ones(n1, bool); m[:i] = dif(corta(a, slice(0, i)), corta(b, slice(0, i)))
        if j: m[n1 - j:] = dif(corta(a, slice(n0 - j, n0)), corta(b, slice(n1 - j, n1)))
        s.muda.append(m)
    def grava(s, cena, pasta, g, TEM):
        import alivia, graos
        n = len(g['co']); i, j = (n, 0) if s.i >> 30 else (s.i, s.j); fixos = np.r_[0:i, n - j:n]; pega = lambda m: np.zeros(i + j, bool) if m is None else np.concatenate([m[:i], m[len(m) - j:] if j else m[:0]]); A = [pega(m) for m in [None] + s.muda]; V = [pega(v) for v in s.vel]
        px = alivia.na_tela(g['co'][fixos], g['POINT|FLOAT_VECTOR|esc'][fixos], TEM['percurso'], cena.render.resolution_x); nivel = np.select([px < TEM['minimo'], px < 4, px < 14, px < 30], [3, 0, 1, 2], 4).astype(np.uint8); D = prepara_descanso(cena, bpy.data.objects['graos_vivos'], TEM, graos, alivia)
        np.savez_compressed(f'{pasta}/descanso.npz', i=i, j=j, nivel=nivel, px=px.astype(np.float32), muda=np.packbits(np.array(A), axis=1), vel=np.packbits(np.array(V), axis=1), **D); print('DESCANSO tamanho em pixels', np.percentile(px, (1, 5, 25, 50, 75, 95, 99)).round(2).tolist(), '; começo', i, 'fim', j, 'no meio', n - i - j, '; faces por grão (8, 20, 80, 4, inteiro):', np.bincount(nivel, minlength=5).tolist(), '; andam por quadro: média', int(np.mean([v.sum() for v in V])), 'máximo', int(max(v.sum() for v in V)), flush=True)
        print('DESCANSO parados no plano inteiro:', int((~(np.any(A, 0) | np.any(V, 0)) & (nivel != 4)).sum()), 'de', len(nivel), flush=True)
        for K in (1, 3, 5, 10, 15, 30): q = [int((np.any(V[b:b + K], 0) | np.any([0 * V[0]] + A[b + 1:b + K], 0)).sum()) for b in range(0, len(V), K)]; print('DESCANSO bloco de', K, 'quadros: soltos em média', int(np.mean(q)), 'no pior', max(q), flush=True)


FORMATO = 1                                                                                             # muda quando uma pasta velha deixar de servir para este arquivo
MONTA = 'render.py (a parte que monta)'
SO_DESENHA = {'diz', 'acha', 'modulo', 'blocos', 'insumos', 'marca', 'liga_placa', 'ajusta', 'lista', 'ficha', 'revela', 'confere_ceu', 'confere_vista', 'conta_apoio', 'conta_folga', 'pontas_na_tela', 'principal'}


def monta_no_render(t):
    """do render.py, só o que faz a cena (movimento, câmeras e o começo do principal): mexer no laço de desenho, nas medidas ou nos ajustes do Cycles não invalida as pastas"""
    L = t.splitlines(); arv = ast.parse(t).body; f = [L[n.lineno - 1:n.end_lineno] for n in arv if isinstance(n, ast.FunctionDef) and n.name not in SO_DESENHA]; p = next(L[n.lineno - 1:n.end_lineno] for n in arv if isinstance(n, ast.FunctionDef) and n.name == 'principal')
    return '\n'.join(l.split('  #')[0].rstrip() for x in f + [[l for l in p[:next(i for i, l in enumerate(p) if 'CENA PRONTA' in l)] if 'pronto' not in l]] for l in x if l.strip()).encode()


def marcas(op, conhecidas=None):
    """a impressão digital de tudo o que fez a cena: cada arquivo da LUZ que entrou no processo, a lista de blocos com commit, movimento e bicho, e o código do bicho vestido. Ao tocar, só confere os mesmos arquivos"""
    aqui = os.path.dirname(os.path.abspath(__file__)); N = conhecidas
    if N is None:
        N = {os.path.basename(p) for p in [getattr(m, '__file__', None) or '' for m in list(sys.modules.values())] if os.path.dirname(os.path.abspath(p)) == aqui} - {'render.py', 'pronto.py'} | {'../cena_a/tempo.json', MONTA}
        N |= {x for x in os.listdir(aqui) if re.fullmatch(r'taru_v\d+\.txt', x) and x[5:-4] in re.split(r'[_.]', op.get('corpo', ''))}
    def le(n):
        if n == MONTA: return hashlib.sha256(monta_no_render(open(f'{aqui}/render.py').read())).hexdigest()[:12]
        if not os.path.exists(f'{aqui}/{n}'): return 'falta'
        b = open(f'{aqui}/{n}', 'rb').read()
        if n.endswith('.txt'): b = b'\n'.join(l.strip() for l in b.splitlines() if l.strip() and l[:1] != b'#')
        return hashlib.sha256(b).hexdigest()[:12]
    return {n: le(n) for n in sorted(N)}


def nao_serve(fi, op, n, quadros):
    """cena pronta vale para UM movimento, UM bicho, UMA areia e UM tamanho: o que nesta pasta não casa com a máquina ou com o pedido"""
    dito = {a.split('=', 1)[0] for a in sys.argv}
    M = {k: v for k, v in fi.get('marcas', {}).items() if k != 'blocos.txt'}; T = [f'{k}: feita com {M[k]}, aqui {a}' for k, a in marcas(op, set(M)).items() if a != M[k]]
    L = f'{os.path.dirname(os.path.abspath(__file__))}/blocos.txt'; par = lambda X: {l.split()[0]: l.split()[1] for l in X if len(l.split()) > 1 and l[0] != '#'}; feita, aqui = par(fi['blocos']), par(open(L)) if os.path.exists(L) else {}
    for k in ['praia'] if fi['plano'] in ('a', 'b') else sorted((set(feita) | set(aqui)) - {'boneco', 'taru'}):                  # o bicho é conferido pelo corpo= do pedido; os planos a e b só dependem do bloco PRAIA, que trava os outros por conta própria
        if feita.get(k) != aqui.get(k): T.append(f'{k}: feita com {feita.get(k)}, aqui {aqui.get(k)}')
    if 'corpo' not in dito and fi['plano'] not in ('a', 'b', 'D2') and fi['pedido'].get('corpo') != aqui.get('taru', aqui.get('boneco')): T.append(f"corpo: feita com {fi['pedido'].get('corpo')}, o de blocos.txt é {aqui.get('taru', aqui.get('boneco'))}")
    for k in ('mov', 'corpo', 'cena', 'cameras', 'res', 'qps', 'desfoque'):
        if k in dito and os.path.basename(str(op.get(k))) != os.path.basename(str(fi['pedido'].get(k, ''))): T.append(f"{k}: feita com {fi['pedido'].get(k)}, pedido {op.get(k)}")
    if fi.get('formato', 1) != FORMATO: T.append('feita por outra versão do pronto.py')
    if fi.get('blender', bpy.app.version_string) != bpy.app.version_string: T.append(f"Blender: feita com {fi['blender']}, aqui {bpy.app.version_string}")
    fora = sorted(f + 1 for f in set(quadros) - {f - 1 for f in fi['quadros']})
    if fora: T.append(f'quadros que não estão na fita: {fora[:9]}')
    if n and n != fi['plano']: T.append(f"plano: feita para {fi['plano']}, pedido {n}")
    return T


def acha(op, n, quadros):
    """pronto=<pasta>: usa a pasta, e para se ela não servir. pronto=auto: procura o plano em luz/prontos.txt (<plano> <marca>), baixa do release uma vez só, mesmo com vários processos, e confere; sem cena pronta que sirva, avisa e devolve vazio:
    o render monta como sempre, e nenhuma sessão de placa se perde por isso"""
    auto = op['pronto'] == 'auto'; pasta = op['pronto']
    if auto:
        L = f'{os.path.dirname(os.path.abspath(__file__))}/prontos.txt'; T = dict(l.split()[:2] for l in open(L) if l.strip() and l[0] != '#') if os.path.exists(L) else {}
        if n not in T: print('AVISO sem cena pronta para', n or '(plano não dito)', ': montando como sempre', flush=True); return ''
        nome = f'pronto_{n}_{T[n]}'; PH = os.environ.get('PH', '.'); pasta = f'{PH}/{nome}'
        with open(f'{PH}/.{nome}.trava', 'w') as tr:
            fcntl.flock(tr, fcntl.LOCK_EX)
            if not os.path.exists(f'{pasta}/inteira'):
                t = time.time(); shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
                r = subprocess.run(['bash', '-c', 'set -o pipefail; i=0; while f="$1.tar.$(printf %02d $i)"; curl -fsIL -o /dev/null "$2/$f"; do curl -fsSL --retry 4 "$2/$f" || exit 1; i=$((i + 1)); done | tar xf - -C "$3" --strip-components=1', '-', nome, 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos', pasta])
                if r.returncode or not os.path.exists(f'{pasta}/ficha.json'): print('AVISO não consegui baixar', nome, ': montando como sempre', flush=True); return ''
                open(f'{pasta}/inteira', 'w').close(); print('PRONTO baixado em %.0f s:' % (time.time() - t), nome, flush=True)
    fi = json.load(open(f'{pasta}/ficha.json')); T = nao_serve(fi, op, n, quadros)
    if T and op.get('forca') != '1':
        if auto: print('AVISO cena pronta velha, montando como sempre:', '; '.join(T), flush=True); return ''
        raise SystemExit('CENA PRONTA VELHA, não serve para este pedido:\n  ' + '\n  '.join(T))
    print('MARCAS conferem:' if not T else 'MARCAS NÃO conferem (forca=1):', '; '.join([f"corpo {fi['pedido'].get('corpo')}"] + fi['blocos'] + T), flush=True); return pasta


def congela(cena, op, quadros, troca, plano, antes, qps, TEM):
    """chamado com o plano já montado. `antes`: os ajustes de render logo depois do `ajusta`, para guardar só o que a montagem mudou"""
    t0 = time.time(); pasta = op['congela']; os.makedirs(f'{pasta}/mov', exist_ok=True); os.makedirs(f'{pasta}/fotos', exist_ok=True); fita = Fita(pasta); troca(quadros[0]); bpy.context.view_layer.update()
    usa = lambda: {o.name: o for o in bpy.data.objects if o.type == 'MESH' and not (o.hide_render and o.name in fora)}; fora = {o.name for o in bpy.data.objects if o.hide_render}; M = {n: le_malha(o.data) for n, o in usa().items()}; base = {}; num, foto = le_nos(); obj, ce = le_objetos(), le_cena(cena); primeiro = (dict(num), dict(obj), dict(ce)); fotos = {k: v.name for k, v in foto.items()}; volta = {}; nomes = set(obj); pesa = {}; espia = Espia('VIEWPORT'); tam = []; vivos = Vivos(M.get('graos_vivos'))
    print('CONGELA plano', plano, len(quadros), 'quadros;', len(M), 'malhas,', round(sum(v.nbytes for d in M.values() for v in d.values()) / 2 ** 20), 'MB de números;', len(num), 'números em nós', flush=True)
    for q, f in enumerate(quadros):
        if q:
            espia.malhas.clear(); troca(f); bpy.context.view_layer.update(); agora = usa(); novos = set(bpy.data.objects.keys()) ^ nomes
            if novos: raise SystemExit(f'CONGELA: objetos nasceram ou sumiram no quadro {f + 1}: {sorted(novos)[:9]}')
            for n, o in agora.items():
                if o.data.name not in espia.malhas: continue
                d = le_malha(o.data)
                if n not in M: raise SystemExit(f'CONGELA: {n} apareceu no quadro {f + 1}')
                if d.keys() == M[n].keys() and all(igual(d[k], M[n][k]) for k in d): continue
                n == 'graos_vivos' and vivos.soma(M[n], d)
                base.setdefault(n, M[n]); k = grava_malha(fita, n, M[n], d); M[n] = d; pesa.setdefault(n, []).append(k)
            len(vivos.muda) == q - 1 and vivos.soma(None, M.get('graos_vivos'))
            a, b = num, foto; num, foto = le_nos(); z = {k: v for k, v in num.items() if a.get(k) != v}
            if z: fita.lista.append(dict(que='nos', v=[[*k, v] for k, v in z.items()]))
            for k, im in foto.items():
                if k in b and im.name != fotos[k]:
                    if k not in volta: volta[k] = resume_foto(bpy.data.images[fotos[k]])                      # a do primeiro quadro é apagada pelo bloco daqui a pouco
                    x, v = resume_foto(im); fita.lista.append(dict(x, que='foto', no=list(k), v=fita.poe(v)))
            fotos = {k: im.name for k, im in foto.items()}
            a = obj; obj = le_objetos(); z = {n: v for n, v in obj.items() if v != a.get(n)}
            if z: fita.lista.append(dict(que='objetos', v=z))
            a = ce; ce = le_cena(cena)
            if ce != a: fita.lista.append(dict(que='cena', v=ce))
        tam.append(fita.fecha(f))
        if q < 4 or q % 30 == 0: print('CONGELA quadro', f + 1, '%.2f MB' % (tam[-1] / 2 ** 20), round(time.time() - t0, 1), 's', flush=True)
    print('CONGELA escritos por inteiro:', {' '.join(k): (len(v), 'quadros', v[-1][0], 'pontos', v[-1][1], 'de', v[-1][2], 'colunas') for k, v in fita.peso.items()}, flush=True)
    espia.para(); print('CONGELA o que mudou de número:', {n: (len(v), 'quadros, até', max(v), 'de', len(M[n]['co'])) for n, v in pesa.items()}, '; outros marcados:', {k: sorted(v)[:12] for k, v in espia.outros.items()}, flush=True)
    for n, d in base.items(): poe_malha(bpy.data.objects[n].data, d, list(d))                                  # volta tudo ao primeiro quadro, e só então salva
    poe_nos([[*k, v] for k, v in primeiro[0].items() if num.get(k) != v]); poe_objetos({n: v for n, v in primeiro[1].items() if obj[n] != v}); poe_cena(cena, primeiro[2])
    for k, (x, v) in volta.items(): arvore(k[0]).nodes[k[1]].image = nova_foto(x, v)
    if 'graos_vivos' in M and TEM.get('percurso'): base.setdefault('graos_vivos', M['graos_vivos']); vivos.grava(cena, pasta, base['graos_vivos'], TEM)
    for o in bpy.data.objects: o.hide_viewport = True                                                          # a cópia da cena que serve à tela não precisa ser calculada: só a do render
    guarda_fotos(pasta); mudou = {k: v for k, v in regras(cena).items() if antes.get(k) != v}; cena.frame_current = quadros[0]
    json.dump(dict(formato=FORMATO, blender=bpy.app.version_string, commit=os.environ.get('GITHUB_SHA', ''), plano=plano, res=op['res'], qps=qps, quadros=[f + 1 for f in quadros], malhas=sorted(base), regras=mudou, blocos=op.get('_blocos', []), marcas=marcas(op), mov=os.path.basename(os.path.realpath(op['_mov'])) if op.get('_mov') else '', pedido={k: v for k, v in op.items() if k[0] != '_'}), open(f'{pasta}/ficha.json', 'w'), indent=1)
    t = time.time(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{pasta}/cena.blend'), compress=op.get('aperta', '1') == '1', relative_remap=False); print('CONGELADO em', round(time.time() - t0), 's, memória no pico %.1f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20), '(salvar: %.1f s); cena %d MB, movimento %d MB, fotos %d MB; ajustes que a montagem mudou: %s' % (time.time() - t, os.path.getsize(f'{pasta}/cena.blend') / 2 ** 20, sum(tam) / 2 ** 20, sum(os.path.getsize(f'{pasta}/fotos/{x}') for x in os.listdir(f'{pasta}/fotos')) / 2 ** 20, mudou), flush=True)
    for d in [d for x in (bpy.data.objects, bpy.data.materials, bpy.data.node_groups, bpy.data.meshes) for d in x if d.animation_data and d.animation_data.drivers]: print('MOTORISTA', d.name, [v.driver.expression for v in d.animation_data.drivers][:4], flush=True)


def guarda_fotos(pasta):
    """foto lida do disco: vai junto o mesmo arquivo (o Cycles lê o arquivo, não a cópia do Blender). Foto que já morava dentro do .blend ou nasceu na conta: fica dentro"""
    n = [0, 0, 0]
    for im in bpy.data.images:
        if im.source in ('VIEWER',) or not im.users: continue
        if im.source == 'FILE' and not im.packed_file:
            p = bpy.path.abspath(im.filepath)
            if not os.path.exists(p): print('AVISO foto sem arquivo', im.name, p, flush=True); continue
            x = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12] + os.path.splitext(p)[1]; d = f'{pasta}/fotos/{x}'; os.path.exists(d) or shutil.copyfile(p, d); im.filepath_raw = '//fotos/' + x; n[0] += 1
        elif im.size[0] and (im.is_dirty or im.source == 'GENERATED'): im.pack(); n[1] += 1
        else: n[2] += 1
    print('FOTOS no disco %d, refeitas dentro %d, já dentro %d' % tuple(n), flush=True)


def poe_nos(L):
    for a, n, lado, i, v in L: no = arvore(a).nodes[n]; (no.outputs if lado == 'o' else no.inputs)[i].default_value = v


def poe_objetos(D):
    for n, d in D.items():
        o = bpy.data.objects[n]
        for k, v in d.items():
            if k == 'giro': setattr(o, 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', v)
            elif getattr(o, k) != v: setattr(o, k, v)


def poe_cena(c, d):
    if c.view_settings.exposure != d['exposicao']: c.view_settings.exposure = d['exposicao']
    if c.camera.name != d['camera']: c.camera = bpy.data.objects[d['camera']]
    for k, v in d['props'].items():
        if c.get(k) != v: c[k] = v


# ---------- tocar ----------
class Descanso:
    """junta=K: os grãos perto das pegadas que não se mexem no plano inteiro viram uma malha só, enviada uma vez; os que só descansam por K quadros, outra, pequena, refeita a cada K quadros (a regra da malha única); soltos ficam só os que andam"""
    def __init__(s, pasta, K, n, fino='', area=False):
        D = dict(np.load(f'{pasta}/descanso.npz')); s.D, s.K, s.b, s.i, s.j = D, K, -1, int(D['i']), int(D['j']); N = s.i + s.j; s.muda, s.vel = (np.unpackbits(D[k], axis=1)[:, :N].astype(bool) for k in ('muda', 'vel')); s.nivel = D['nivel']
        if fino: a, b, c = (float(v) for v in fino.split(',')); s.nivel = np.select([D['px'] < a, D['px'] < b, D['px'] < c], [1, 2, 5], 4).astype(np.uint8)       # fino=4,14,30: 20 faces até 4 pixels, 80 até 14, 320 até 30. Solto ou na malha, o grão tem a mesma forma o plano inteiro: nada muda quando ele começa ou para de andar
        if area:                                                                                          # forma de poucas faces cabe dentro da inteira e tapa menos: a areia abre buracos escuros. Aqui cada forma cresce até ter a área de fora da inteira (a sombra média de um corpo cheio é a área de fora dividida por 4)
            S = lambda L, k: float(np.linalg.norm(np.cross(*(D[f'V{L}_{k}'][D[f'F{L}_{k}'][:, i]] - D[f'V{L}_{k}'][D[f'F{L}_{k}'][:, 0]] for i in (1, 2))), axis=1).sum()); R = {L: [(S(5, k) / S(L, k)) ** .5 for k in range(int(D['N']))] for L in (0, 1, 2, 3)}
            for L in R: D.update({f'V{L}_{k}': (D[f'V{L}_{k}'] * np.float32(R[L][k])) for k in range(int(D['N']))})
            for L in R: [bpy.data.objects[f'leve_{L}{k:03d}'].data.vertices.foreach_set('co', D[f'V{L}_{k}'].ravel()) for k in range(int(D['N']))]
            print('DESCANSO área igual: cresce em média', {L: round(float(np.mean(v)), 3) for L, v in R.items()}, flush=True)
        o = bpy.data.objects['graos_vivos']; m = o.modifiers['instancias']; s.velha, s.nova = m.node_group.name, 'planta_graos_leves'; m.node_group = bpy.data.node_groups[s.nova]; d = bpy.data.objects['graos_descanso']; d.hide_render = False; s.vivos = o.data; s.nunca = ~(s.muda.any(0) | s.vel.any(0) | (s.nivel == 4)); d2 = d.copy(); d2.data = d.data.copy(); d2.name = d2.data.name = 'graos_descanso_bloco'; bpy.context.scene.collection.objects.link(d2); s.me, s.me2, s.antes = d.data, d2.data, None
        print('DESCANSO junta', K, ': parados no plano inteiro', int(s.nunca.sum()), 'de', N, flush=True)
        n = 4 * int(D['N']) + len(D['tons']); z = np.zeros((2 * n, 3), np.float32); s.reserva = dict(co=z + np.float32([0, 0, -3]), rot=z, esc=z + np.float32(.0004), qual=np.tile(np.arange(n, dtype=np.int32), 2)[:, None], tom=z[:, :1], umido=z[:, :1], vel=z)      # duas pedrinhas de cada forma, 3 m debaixo da areia: se uma forma some da cena ou fica com um dono só, o Cycles refaz as malhas que vêm depois dela
    def poe(s, g, k, mudou=True):
        """g: a nuvem inteira no quadro de número k da fita; mudou: algum número dela mudou desde o último quadro desenhado"""
        b = k // s.K; novo = b != s.b
        if not (mudou or novo): return
        n = len(g['co']); g = {c.split('|')[-1]: v for c, v in g.items()}; fixos = np.r_[0:s.i, n - s.j:n]; N = int(s.D['N']); g['tom'] = np.mod(g['tom'] + s.D['tons'][g['qual']], np.float32(1)).astype(np.float32); so = lambda p: {c: v[p] for c, v in g.items() if c != 'vel'}
        if s.b < 0 and s.nunca.any(): poe_junta(s.me, junta(so(fixos[s.nunca]), s.nivel[s.nunca], s.D))
        if novo:
            a, z = b * s.K, min((b + 1) * s.K, len(s.vel)); s.b = b; s.anda = s.vel[a:z].any(0) | s.muda[a + 1:z].any(0) | (s.nivel == 4); m = ~s.anda & ~s.nunca; x = so(fixos[m])
            if s.antes is None or not np.array_equal(m, s.antes[0]) or any(not igual(x[c], s.antes[1][c]) for c in x): poe_junta(s.me2, junta(x, s.nivel[m], s.D) if m.any() else None); s.antes = m, x
        l = np.r_[fixos[s.anda], np.arange(s.i, n - s.j)]; nv = np.r_[s.nivel[s.anda], np.full(n - s.i - s.j, 4)]; g = {c: v[l] for c, v in g.items()}; q = g['qual'][:, 0]; g['qual'] = np.where(nv < 4, nv * N + q % N, 4 * N + q).astype(np.int32)[:, None]; g = {c: np.concatenate([v, s.reserva[c]]) for c, v in g.items()}
        me = s.vivos; me.clear_geometry(); me.vertices.add(len(g['co'])); me.vertices.foreach_set('co', g.pop('co').ravel()); [me.attributes.new(c, {3: 'FLOAT_VECTOR', 1: 'INT' if v.dtype == np.int32 else 'FLOAT'}[v.shape[1]], 'POINT').data.foreach_set('vector' if v.shape[1] == 3 else 'value', v.ravel()) for c, v in g.items()]; me.update_tag()


class Toca:
    """anda pela fita. O quadro seguinte é lido do disco enquanto a placa desenha o atual"""
    def __init__(s, pasta, K=0, fino='', area=False):
        s.pasta = pasta; s.ficha = json.load(open(f'{pasta}/ficha.json')); s.todos = [f - 1 for f in s.ficha['quadros']]; s.cena = bpy.context.scene; s.M = {n: le_malha(bpy.data.objects[n].data) for n in s.ficha['malhas']}; s.onde = 0; s.des = Descanso(pasta, K, len(s.todos), fino, area) if K and os.path.exists(f'{pasta}/descanso.npz') else None; s.roda = {}; s.fila, s.pede = {}, queue.Queue(); s.tem = threading.Condition(); threading.Thread(target=s.le, daemon=True).start()
    def le(s):
        """lê de uma vez os quadros da fita entre um quadro desenhado e o próximo. O que um quadro mais adiante escreve por inteiro não é lido antes: começar do meio do plano custa pouco"""
        while True:
            L = s.pede.get(); Z = [np.load(f'{s.pasta}/mov/q{f:05d}.npz') for f in L]; D = [dict(lista=json.loads(bytes(z['lista']))) for z in Z]; fim = {}
            nome = lambda x, j: (x['ob'], x['at'], j) if 'at' in x else ('foto', *x['no'])
            for i, d in enumerate(D):
                for x in d['lista']:
                    if x['que'] in ('tudo', 'foto'): fim.update({nome(x, j): i for j in x.get('c', [0])})
            for i, (f, z, d) in enumerate(zip(L, Z, D)):
                d['lista'] = [x for x in d['lista'] if x['que'] not in ('tudo', 'foto') or any(fim[nome(x, j)] == i for j in x.get('c', [0]))]
                for x in d['lista']:
                    if x['que'] in ('tudo', 'parte', 'foto'): d.update({x[k]: z[x[k]] for k in ('i', 'v') if k in x})
                    elif x['que'] in ('emenda', 'malha'): d.update({v: z[v] for v in x['v'].values()})
                    if x['que'] == 'tudo' and 'f' in x: d[x['v']] = solta(d[x['v']], x['f'], x['t'])
                with s.tem: s.fila[f] = d; s.tem.notify_all()
    def adianta(s, ate):
        """pede ao leitor tudo o que falta até o quadro `ate`"""
        L = [f for f in s.todos[s.onde + 1:s.todos.index(ate) + 1] if f not in s.fila]
        if L: s.fila.update({f: None for f in L}); s.pede.put(L)
    def vai(s, f):
        k = s.todos.index(f); assert k >= s.onde, 'a fita só anda para a frente'; s.adianta(f); mexeu = {}; nos, objs, ce, fotos = {}, {}, None, {}
        for g in s.todos[s.onde + 1:k + 1]:
            with s.tem: s.tem.wait_for(lambda: s.fila.get(g) is not None); d = s.fila.pop(g)
            for x in d['lista']:
                q = x['que']
                if q == 'emenda': a = s.M[x['ob']]; n = len(a['co']); s.M[x['ob']] = {c: np.concatenate([a[c][:x['i']], d[v], a[c][n - x['j']:]]) if c in a else d[v] for c, v in x['v'].items()}; mexeu.setdefault(x['ob'], set()).update(x['v'])
                elif q == 'malha': s.M[x['ob']] = {c: d[v] for c, v in x['v'].items()}; mexeu[x['ob']] = set(x['v'])
                elif q == 'tudo': s.M[x['ob']][x['at']][:, x['c']] = d[x['v']]; mexeu.setdefault(x['ob'], set()).add(x['at'])
                elif q == 'parte': s.M[x['ob']][x['at']][d[x['i']]] = d[x['v']]; mexeu.setdefault(x['ob'], set()).add(x['at'])
                elif q == 'nos': nos.update({tuple(v[:4]): v[4] for v in x['v']})
                elif q == 'foto': fotos[tuple(x['no'])] = (x, d[x['v']])
                elif q == 'objetos': objs.update(x['v'])
                elif q == 'cena': ce = x['v']
        s.onde = k
        for n, c in mexeu.items():
            if not (s.des and n == 'graos_vivos'): poe_malha(bpy.data.objects[n].data, s.M[n], c)
        if s.des: s.des.poe(s.M['graos_vivos'], k, 'graos_vivos' in mexeu); nos.update({('G|' + s.des.nova, *c[1:]): v for c, v in nos.items() if c[0] == 'G|' + s.des.velha and c[1] == 'T'})
        poe_nos([[*c, v] for c, v in nos.items()]); poe_objetos(objs); ce and poe_cena(s.cena, ce)
        for c, (x, v) in fotos.items():                                                                   # cinco fotos por nó, em roda: a que volta a ser escrita já saiu da memória do Cycles há quadros
            no = arvore(c[0]).nodes[c[1]]; r = s.roda.setdefault(c, []); usa = r.pop(0) if len(r) >= 5 else None; im = nova_foto(x, v, usa); r.append(im); no.image = im
        if s.cena.frame_current != f: s.cena.frame_current = f


def pares(cena, mudam):
    """o Cycles cola a posição do objeto na malha quando ela tem um dono só, e aí reenvia a malha inteira cada vez que o objeto ou a tinta dele é tocada (toda a costa, a cada quadro, por causa do relógio das ondas). Com um segundo dono
    (um cisco, 3 m debaixo da areia) e a tinta presa no objeto em vez de na malha, a malha vai uma vez e fica"""
    n = 0
    for o in list(cena.objects):
        if o.type != 'MESH' or o.name in mudam or len(o.modifiers) or o.data.users != 1 or o.hide_render or not len(o.data.polygons): continue
        L = [s.material for s in o.material_slots]; g = bpy.data.objects.new(o.name + '_par', o.data)
        for x in (o, g):
            for s, m in zip(x.material_slots, L): s.link = 'OBJECT'; s.material = m
        for i in range(len(o.data.materials)): o.data.materials[i] = None
        g.location = (0, 0, -3); g.scale = (1e-5,) * 3; g.cycles.use_motion_blur = False; g.hide_viewport = True; cena.collection.objects.link(g); n += 1
    print('PARES', n, 'malhas de um dono só ganharam um segundo dono', flush=True)


T0 = time.time()


def abre(pasta):
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f'{pasta}/cena.blend'), load_ui=False, use_scripts=True); print('PRONTO aberto em %.1f s' % (time.time() - t), flush=True); return bpy.context.scene


def desenha(cena, op, quadros, diz):
    """o laço de render da cena pronta: troca os números, desenha, grava"""
    t0 = time.time(); fita = Toca(op['pronto'], int(op.get('junta', 0)), op.get('fino', ''), op.get('area') == '1'); fi = fita.ficha; assert fi['res'] == op['res'] or op.get('forca') == '1', f"esta cena foi sorteada para {fi['res']}"; faltam = [f + 1 for f in quadros if f not in fita.todos]; assert not faltam, f'quadros que não estão na fita: {faltam[:9]}'
    for o in bpy.data.objects:
        if op.get('some') and o.name in op['some'].split('+'): o.hide_render = True; print('SOME', o.name, flush=True)
    op.get('pares') == '1' and pares(cena, set(fi['malhas']) | {'graos_descanso'})
    for k, v in fi['regras'].items():
        x, p = k.split('.'); x = getattr(cena, x)
        if getattr(x, p) != v: setattr(x, p, v)
    espia = Espia('RENDER') if op.get('espia') == '1' else None; tempos = []; ext = {'jpg': 'jpg', 'exr': 'exr'}.get(op['formato'], 'png'); fila = [f for f in quadros if op['refaz'] == '1' or not os.path.exists(f'{op["saida"]}/{op["prefixo"]}{f + 1:05d}.{ext}')]
    diz('CENA PRONTA: plano montado em %.1f s (aberto pronto; fita de %d quadros)' % (time.time() - T0, len(fita.todos))); diz('PRONTO para', len(fila), 'quadros; limpeza na placa:', cena.cycles.denoising_use_gpu, '; persistente:', cena.render.use_persistent_data); S = op.get('sinal', ''); avisa = lambda x: S and open(f'{S}_{x}', 'w').close(); avisa('pronto')
    for i, f in enumerate(fila):
        while S and not os.path.exists(f'{S}_vai{i}'): time.sleep(.05)
        arq = f'{op["saida"]}/{op["prefixo"]}{f + 1:05d}.{ext}'; t1 = time.time(); fita.vai(f); t2 = time.time(); i + 1 < len(fila) and fita.adianta(fila[i + 1]); cena.render.filepath = arq
        try: bpy.ops.render.render(write_still=True)
        except RuntimeError: os.path.exists(arq) and os.remove(arq); raise                                 # placa sem memória: o quadro estragado não fica no disco
        s = time.time() - t1; tempos.append(s); avisa(f'fim{i}')
        diz('QUADRO', f + 1, fi['plano'], '%.2f s' % s, '(areia %.2f)' % (t2 - t1), 'memória no pico %.1f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20))
    if len(tempos) > 1: diz('MEDIDA %s %s amostras %s: %.2f s por quadro (sem contar o primeiro, que levou %.1f); pior %.2f' % (op.get('nome', ''), op['res'], op['amostras'], np.mean(tempos[1:]), tempos[0], max(tempos[1:])))
    espia and espia.para()
