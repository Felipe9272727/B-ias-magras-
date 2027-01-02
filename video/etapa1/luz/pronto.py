"""pronto.py: a cena de um plano montada UMA vez e tocada depois, sem montar nada.
  congela=<pasta>   (num processador qualquer, de graça) monta como sempre, passa por todos os quadros pedidos e grava cena.blend, fotos/ e, em mov/, só o que muda de um quadro para o outro
  pronto=<pasta>    (na placa) abre o arquivo em segundos e, por quadro, só troca os números que mudam: nenhum bloco roda, nenhuma conta de areia é refeita
Uma pasta vale para UM plano e UM tamanho de imagem (o sorteio dos grãos depende dos dois). Os quadros são os mesmos números que os blocos calcularam, bit a bit.
Quem quiser conferir o que o Blender refaz a cada quadro liga espia=1."""
import hashlib, json, os, queue, shutil, threading, time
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
    return d


def poe_malha(me, d, quais):
    """escreve os números. Se a nuvem de pontos mudou de tamanho, ela é refeita no lugar (a malha continua a mesma para o Blender, e por isso nada em volta é refeito)"""
    if len(me.vertices) != len(d['co']):
        assert not len(me.polygons), f'{me.name}: só nuvem de pontos muda de tamanho'
        me.clear_geometry(); me.vertices.add(len(d['co'])); quais = list(d)
    for k in quais:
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


def nova_foto(x, v):
    h, w = v.shape[:2]; p = np.ones((h, w, 4), np.float32); p[..., :3] = v[..., :1]
    for j, i in enumerate(x['canais']): p[..., i] = v[..., j]
    im = bpy.data.images.new(x['nome'], w, h, alpha=True, float_buffer=x['real'], is_data=x['cor'] == 'Non-Color'); im.colorspace_settings.name = x['cor']; im.alpha_mode = x['alfa']; im.pixels.foreach_set(p.ravel()); im.update(); return im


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
            if s.visto == cena.frame_current: return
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


# ---------- gravar ----------
class Fita:
    """guarda, quadro a quadro, a diferença para o quadro anterior"""
    def __init__(s, pasta): s.pasta = pasta; s.caixa, s.lista = {}, []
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
    if a.keys() != b.keys() or any(a[k].shape[0] != b[k].shape[0] for k in a):
        i, j = emenda(a, b) if a.keys() == b.keys() else (0, 0); n0, n1 = len(a['co']), len(b['co']); fita.lista.append(dict(que='emenda', ob=nome, i=i, j=j, v={k: fita.poe(b[k][i:n1 - j]) for k in b})); a = {k: np.concatenate([a[k][:i], b[k][i:n1 - j], a[k][n0 - j:]]) for k in b} if i + j else b
    n = 0
    for k in b:
        if igual(a[k], b[k]): continue
        x = a[k] if b[k].dtype == bool else a[k].view(f'u{a[k].itemsize}'); y = b[k] if b[k].dtype == bool else b[k].view(f'u{b[k].itemsize}'); m = np.flatnonzero((x != y).any(1)); n = max(n, len(m))
        fita.lista.append(dict(que='tudo', ob=nome, at=k, v=fita.poe(b[k])) if len(m) > .6 * len(b[k]) else dict(que='parte', ob=nome, at=k, i=fita.poe(m.astype(np.int32)), v=fita.poe(b[k][m])))
    return n


def congela(cena, op, quadros, troca, plano, antes, qps):
    """chamado com o plano já montado. `antes`: os ajustes de render logo depois do `ajusta`, para guardar só o que a montagem mudou"""
    t0 = time.time(); pasta = op['congela']; os.makedirs(f'{pasta}/mov', exist_ok=True); os.makedirs(f'{pasta}/fotos', exist_ok=True); fita = Fita(pasta); troca(quadros[0]); bpy.context.view_layer.update()
    usa = lambda: {o.name: o for o in bpy.data.objects if o.type == 'MESH' and not (o.hide_render and o.name in fora)}; fora = {o.name for o in bpy.data.objects if o.hide_render}; M = {n: le_malha(o.data) for n, o in usa().items()}; base = {}; num, foto = le_nos(); obj, ce = le_objetos(), le_cena(cena); primeiro = (dict(num), dict(obj), dict(ce)); fotos = {k: v.name for k, v in foto.items()}; volta = {}; nomes = set(obj); pesa = {}; espia = Espia('VIEWPORT'); tam = []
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
                base.setdefault(n, M[n]); k = grava_malha(fita, n, M[n], d); M[n] = d; pesa.setdefault(n, []).append(k)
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
    espia.para(); print('CONGELA o que mudou de número:', {n: (len(v), 'quadros, até', max(v), 'de', len(M[n]['co'])) for n, v in pesa.items()}, '; outros marcados:', {k: sorted(v)[:12] for k, v in espia.outros.items()}, flush=True)
    for n, d in base.items(): poe_malha(bpy.data.objects[n].data, d, list(d))                                  # volta tudo ao primeiro quadro, e só então salva
    poe_nos([[*k, v] for k, v in primeiro[0].items() if num.get(k) != v]); poe_objetos({n: v for n, v in primeiro[1].items() if obj[n] != v}); poe_cena(cena, primeiro[2])
    for k, (x, v) in volta.items(): arvore(k[0]).nodes[k[1]].image = nova_foto(x, v)
    for o in bpy.data.objects: o.hide_viewport = True                                                          # a cópia da cena que serve à tela não precisa ser calculada: só a do render
    guarda_fotos(pasta); mudou = {k: v for k, v in regras(cena).items() if antes.get(k) != v}; cena.frame_current = quadros[0]
    json.dump(dict(plano=plano, res=op['res'], qps=qps, quadros=[f + 1 for f in quadros], malhas=sorted(base), regras=mudou, blocos=op.get('_blocos', []), pedido={k: v for k, v in op.items() if k[0] != '_'}), open(f'{pasta}/ficha.json', 'w'), indent=1)
    t = time.time(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{pasta}/cena.blend'), compress=op.get('aperta', '1') == '1', relative_remap=False); print('CONGELADO em', round(time.time() - t0), 's (salvar: %.1f s); cena %d MB, movimento %d MB, fotos %d MB; ajustes que a montagem mudou: %s' % (time.time() - t, os.path.getsize(f'{pasta}/cena.blend') / 2 ** 20, sum(tam) / 2 ** 20, sum(os.path.getsize(f'{pasta}/fotos/{x}') for x in os.listdir(f'{pasta}/fotos')) / 2 ** 20, mudou), flush=True)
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
class Toca:
    """anda pela fita. O quadro seguinte é lido do disco enquanto a placa desenha o atual"""
    def __init__(s, pasta):
        s.pasta = pasta; s.ficha = json.load(open(f'{pasta}/ficha.json')); s.todos = [f - 1 for f in s.ficha['quadros']]; s.cena = bpy.context.scene; s.M = {n: le_malha(bpy.data.objects[n].data) for n in s.ficha['malhas']}; s.onde = 0; s.velhas = []; s.fila, s.pede = {}, queue.Queue(); s.tem = threading.Condition(); threading.Thread(target=s.le, daemon=True).start()
    def le(s):
        while True:
            f = s.pede.get(); z = np.load(f'{s.pasta}/mov/q{f:05d}.npz'); d = {k: z[k] for k in z.files}; d['lista'] = json.loads(bytes(d['lista']))
            with s.tem: s.fila[f] = d; s.tem.notify_all()
    def adianta(s, ate):
        """pede ao leitor tudo o que falta até o quadro `ate`"""
        for f in s.todos[s.onde + 1:s.todos.index(ate) + 1]:
            if f not in s.fila: s.fila[f] = None; s.pede.put(f)
    def vai(s, f):
        k = s.todos.index(f); assert k >= s.onde, 'a fita só anda para a frente'; s.adianta(f); mexeu = {}; nos, objs, ce, fotos = {}, {}, None, {}
        for g in s.todos[s.onde + 1:k + 1]:
            with s.tem: s.tem.wait_for(lambda: s.fila.get(g) is not None); d = s.fila.pop(g)
            for x in d['lista']:
                q = x['que']
                if q == 'emenda': a = s.M[x['ob']]; n = len(a['co']); s.M[x['ob']] = {c: np.concatenate([a[c][:x['i']], d[v], a[c][n - x['j']:]]) if c in a else d[v] for c, v in x['v'].items()}; mexeu.setdefault(x['ob'], set()).update(x['v'])
                elif q == 'tudo': s.M[x['ob']][x['at']] = d[x['v']]; mexeu.setdefault(x['ob'], set()).add(x['at'])
                elif q == 'parte': s.M[x['ob']][x['at']][d[x['i']]] = d[x['v']]; mexeu.setdefault(x['ob'], set()).add(x['at'])
                elif q == 'nos': nos.update({tuple(v[:4]): v[4] for v in x['v']})
                elif q == 'foto': fotos[tuple(x['no'])] = (x, d[x['v']])
                elif q == 'objetos': objs.update(x['v'])
                elif q == 'cena': ce = x['v']
        s.onde = k
        for n, c in mexeu.items(): poe_malha(bpy.data.objects[n].data, s.M[n], c)
        poe_nos([[*c, v] for c, v in nos.items()]); poe_objetos(objs); ce and poe_cena(s.cena, ce)
        for c, (x, v) in fotos.items(): no = arvore(c[0]).nodes[c[1]]; s.velhas.append(no.image); no.image = nova_foto(x, v)
        while len(s.velhas) > 6: bpy.data.images.remove(s.velhas.pop(0))
        if s.cena.frame_current != f: s.cena.frame_current = f


def abre(pasta):
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f'{pasta}/cena.blend'), load_ui=False, use_scripts=True); print('PRONTO aberto em %.1f s' % (time.time() - t), flush=True); return bpy.context.scene


def desenha(cena, op, quadros, diz):
    """o laço de render da cena pronta: troca os números, desenha, grava"""
    t0 = time.time(); fita = Toca(op['pronto']); fi = fita.ficha; assert fi['res'] == op['res'] or op.get('forca') == '1', f"esta cena foi sorteada para {fi['res']}"; faltam = [f + 1 for f in quadros if f not in fita.todos]; assert not faltam, f'quadros que não estão na fita: {faltam[:9]}'
    for k, v in fi['regras'].items():
        x, p = k.split('.'); x = getattr(cena, x)
        if getattr(x, p) != v: setattr(x, p, v)
    espia = Espia('RENDER') if op.get('espia') == '1' else None; tempos = []; ext = {'jpg': 'jpg', 'exr': 'exr'}.get(op['formato'], 'png'); fila = [f for f in quadros if op['refaz'] == '1' or not os.path.exists(f'{op["saida"]}/{op["prefixo"]}{f + 1:05d}.{ext}')]
    diz('CENA PRONTA: aberta pronta, fita de %d quadros' % len(fita.todos))
    for i, f in enumerate(fila):
        arq = f'{op["saida"]}/{op["prefixo"]}{f + 1:05d}.{ext}'; t1 = time.time(); fita.vai(f); t2 = time.time(); i + 1 < len(fila) and fita.adianta(fila[i + 1]); cena.render.filepath = arq; bpy.ops.render.render(write_still=True); s = time.time() - t1; tempos.append(s)
        diz('QUADRO', f + 1, fi['plano'], '%.2f s' % s, '(areia %.2f)' % (t2 - t1))
    if len(tempos) > 1: diz('MEDIDA %s %s amostras %s: %.2f s por quadro (sem contar o primeiro, que levou %.1f); pior %.2f' % (op.get('nome', ''), op['res'], op['amostras'], np.mean(tempos[1:]), tempos[0], max(tempos[1:])))
    espia and espia.para()
