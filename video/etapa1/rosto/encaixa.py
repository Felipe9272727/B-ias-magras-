"""encaixa.py: põe o rosto no corpo articulado. Serve para todos os blocos.
    import krav, encaixa
    obj, esq = encaixa.bicho('corpo_krav_v8.blend', 'corpo_esqueleto_v8.json', 'rosto_v1.blend', 'rosto_esqueleto.json', peso='perto', veste=True)
    krav.posa(obj, krav.mundo(esq, {**esq['poses']['descanso'], **vida.rosto(t, eventos)}, M_corpo), esq)
    encaixa.veste(obj, semente, molhado=.3, ...)     chama pele.krav_casca só nas peças com foto: a pele trocaria córnea e cerda por couro
    Com veste=True o preparo da pele (pele.prepara) já foi feito. NÃO chamar pele.prepara depois do corte: a lima dela encolhe a beira aberta uns 2 mm e abre uma fenda no dorso.
obj = {peça: objeto} do bicho inteiro; esq = um esqueleto só (olhos do corpo saem, entram os do rosto)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recorte

MIRA = (-3., 22.)       # graus que a haste tomba para a frente (olhar baixo); medido em mira.py
def com_mira(c):
    """terceiro eixo do olho: a haste inteira tomba para a frente em volta do próprio pé. Entra aqui, e não no rosto_esqueleto, porque os arquivos do release não mudam. O krav.py zera calado o ângulo de tamanho errado: as poses ganham o terceiro número junto"""
    for l in 'ED':
        n = 'olho_' + l; p = c['pecas'][n]
        if len(p['eixos']) == 2: p['eixos'] = p['eixos'] + [[1., 0., 0.]]; p['limites'] = p['limites'] + [list(MIRA)]
        for a in c['poses'].values():
            if n in a: a[n] = (list(a[n]) + [0., 0., 0.])[:3]
    return c

def junta_esqueletos(corpo, rosto):
    """corpo e rosto: dicionário ou caminho. devolve um dicionário só (passar por krav.le_esqueleto)"""
    c, r = (json.load(open(x)) if isinstance(x, str) else json.loads(json.dumps({k: v for k, v in x.items() if k != 'ordem'})) for x in (corpo, rosto)); fora = lambda n: n.startswith(('olho_', 'dobra_olho_')); c['pecas'] = {k: v for k, v in c['pecas'].items() if not fora(k)}; c['pecas'].update(r['pecas']); c['poses'] = {p: {k: v for k, v in a.items() if not fora(k)} for p, a in c['poses'].items()}; [c['poses'].setdefault(p, a) for p, a in r['poses'].items()]; return com_mira(c)

def com_foto(obj):
    """tudo o que a pele veste: o corpo inteiro e as peças do rosto que têm foto"""
    return {n: o for n, o in obj.items() if not n.startswith(('cornea_', 'cerda_', 'antena_', 'antenula_'))}

def veste(obj, semente=0, clareza=0., molhado=0., areia=.35, espiral=0., **k):
    """pele.krav_casca no bicho inteiro, com a boca sempre mais úmida que a casca. nivel='foto' (só com o corpo já pronto da PELE): corpo lê as fotos assadas; o rosto não tem foto assada e segue no cálculo inteiro"""
    import pele
    P = com_foto(obj); era = pele.foto; pele.foto = lambda m: era(m) if 'foto_dados' in m.node_tree.nodes else m
    try: fora = pele.krav_casca(P, semente, clareza, molhado, areia, espiral, **k)
    finally: pele.foto = era
    for x in obj['corpo'].material_slots: x.link = 'DATA'      # com nivel='foto' a casca segue no cálculo inteiro: a foto dela é mais lisa que o rosto e mostrava a emenda
    pele.muda([o for n, o in P.items() if n.startswith(('boca_', 'palpo_', 'miolo_'))], molhado=min(1., max(.45, molhado + .25))); return fora

def _co(o, v=None):
    me = o.data
    if v is None: v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v
    me.vertices.foreach_set('co', v); me.update()

def prepara_rosto(obj):
    """preparo da pele nas peças do rosto. A malha já vem limpa: desfaz a lima da pele, que encolhe toda beira aberta"""
    import pele, bruto as B
    r = {n: o for n, o in com_foto(obj).items() if n.startswith(('rosto_', 'boca_', 'palpo_', 'miolo_', 'olho_'))}; antes = {n: _co(o) for n, o in r.items()}; pele.prepara(r, None, [], cima=B.gira((0, .45, .89))); [_co(r[n], v) for n, v in antes.items()]

def _corta(me, apaga):
    import bmesh
    X = np.empty(len(me.vertices) * 3, np.float32); me.attributes['pos_corpo'].data.foreach_get('vector', X); X = X.reshape(-1, 3); sai = np.asarray(apaga(np.array([X[list(p.vertices)].mean(0) for p in me.polygons])), bool); b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(sai)], context='FACES'); b.to_mesh(me); b.free(); return int(sai.sum())

def limpa_rosto(o):
    """tira a crosta de areia da pele no meio do rosto, entre os olhos e a boca: ela caía ali como remendo cinza de beira reta. Mexe só no que a pele gravou (suja, sulco e nuvens), não na foto"""
    me = o.data; n = len(me.vertices); X = np.empty(n * 3, np.float32); me.attributes['pos_corpo'].data.foreach_get('vector', X); p = recorte.no_arquivo(X.reshape(-1, 3).astype(float)); s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    xm = np.abs(p[:, 0] - .017); w = (s(.60, .46, xm) * s(.84, .90, p[:, 2]) * s(1.46, 1.32, p[:, 2]) * s(-.90, -1.02, p[:, 1]))[:, None]
    def le(k): v = np.empty(n * 4, np.float32); me.attributes[k].data.foreach_get('color', v); return v.reshape(-1, 4)
    def poe(k, v): me.attributes[k].data.foreach_set('color', v.astype(np.float32).ravel())
    nu = le('kr_n'); poe('kr_n', np.concatenate([nu[:, :2] * (1 - w) + np.minimum(nu[:, :2], .36) * w, nu[:, 2:] * (1 - w) + (.5 + (nu[:, 2:] - .5) * .4) * w], 1)); m = le('kr_m'); m[:, 1] *= 1 - w[:, 0]; poe('kr_m', m); a = le('kr_a'); a[:, 0] *= 1 - .5 * w[:, 0]; poe('kr_a', a); me.update(); print('LIMPA_ROSTO', int((w > .5).sum()), 'pontos sem crosta', flush=True)

def _some(obj):
    """apaga peças que só serviram de medida, com malha, material e foto que ninguém mais usa. Sem isto os nomes ficam ocupados (a pele pronta viraria corpo.001 e a cena não acharia a peça) e sobra memória presa"""
    import bpy
    me = {o.data for o in obj.values()}; ma = {m for x in me for m in x.materials if m}; im = {n.image for m in ma if m.use_nodes for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}; [bpy.data.objects.remove(o) for o in obj.values()]
    for D, X in ((bpy.data.meshes, me), (bpy.data.materials, ma), (bpy.data.images, im)):
        for x in X:
            x.use_fake_user = False
            if not x.users: D.remove(x)

def assenta(obj, alcance=.004):
    """tira o degrau da emenda no dorso (a língua do meio aparecia como remendo de beira reta visto de cima): perto do corte a casca do corpo sobe ou desce até a altura da beira do rosto, sumindo em 4 mm. Por baixo do rosto ela fica 0,10 mm afundada. Peças na pose do escaneamento"""
    from mathutils.bvhtree import BVHTree
    s = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); r, c = obj['rosto_fixo'], obj['corpo']; Or, Oc = (np.array(o.matrix_world)[:3, 3] for o in (r, c)); X = _co(r).reshape(-1, 3).astype(float) + Or; me = r.data; f = np.empty(len(me.polygons) * 3, int) if all(len(p.vertices) == 3 for p in me.polygons) else None; Q = f.reshape(-1, 3) if f is not None else None
    if Q is not None: me.loops.foreach_get('vertex_index', f); Q = f.reshape(-1, 3)
    else: Q = [list(p.vertices) for p in me.polygons]
    cen = recorte.no_arquivo(np.array([X[q].mean(0) for q in Q])); vale = recorte.regiao(cen, .004) & (cen[:, 2] > 1.1); T = BVHTree.FromPolygons(X.tolist(), [list(map(int, q)) for q, k in zip(Q, vale) if k])
    P = _co(c).reshape(-1, 3).astype(float) + Oc; p = recorte.no_arquivo(P); k = np.flatnonzero(recorte.regiao(p, .18) & (p[:, 2] > 1.15)); g = np.full(len(P), np.nan); w = np.zeros(len(P)); N = np.zeros_like(P)
    for i in k:
        a, n, _, d = T.find_nearest(P[i].tolist(), alcance + .001)
        if a is None or n[2] < .25: continue
        v = np.array(a) - P[i]; h = float(v @ np.array(n)); lado = float(np.linalg.norm(v - h * np.array(n)))
        if abs(h) < .0007: g[i] = h - (.00003 if lado < 2e-5 else 0.); w[i] = 1 - s(lado / alcance); N[i] = n
    b = np.isfinite(g); e = np.empty(len(c.data.edges) * 2, int); c.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); e = e[b[e].all(1)]; i, j = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; m = np.maximum(1, np.bincount(i, minlength=len(P))); x = np.where(b, g, 0.); y = N.copy()
    for _ in range(5): x = np.where(b, .4 * x + .6 * np.bincount(i, x[j], len(P)) / m, 0.); y = .4 * y + .6 * np.stack([np.bincount(i, y[j, q], len(P)) / m for q in range(3)], 1)
    y /= np.maximum(1e-9, np.linalg.norm(y, axis=1, keepdims=True)); D = y * (x * w)[:, None]; _co(c, (P + D - Oc).astype(np.float32).ravel()); z = np.abs(x * w)[b] * 1000; print('ASSENTA', int(b.sum()), 'pontos do dorso; degrau antes (mm): mediana', round(float(np.median(np.abs(g[b & (w > .9)]))) * 1000, 3), '; mexeu até', round(float(z.max()), 3), '; sobra na beira (mm): maior', round(float(np.abs((g - x)[b & (w > .9)]).max()) * 1000, 3), flush=True)

def iguala_cor(obj):
    """a cor larga do rosto passa aos poucos para a do corpo na emenda do dorso; no fim da língua do meio a faixa laranja some em 7 mm, em vez de acabar numa reta. Sulco, quina e pó (kr_a, kr_m, kr_n) também vêm do corpo perto da beira: a pele toma a beira aberta do rosto por quina gasta e pintava ali um risco claro e reto de lado a lado do casco. Mexe só no que a pele gravou, depois do preparo; o grão da foto fica"""
    from mathutils.kdtree import KDTree
    s = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); r, c = obj['rosto_fixo'], obj['corpo']
    def le(o, k, t, n): v = np.empty(len(o.data.vertices) * n, np.float32); o.data.attributes[k].data.foreach_get(t, v); return v.reshape(-1, n)
    P = {n: recorte.no_arquivo(_co(o).reshape(-1, 3).astype(float) + np.array(o.matrix_world)[:3, 3]) for n, o in (('r', r), ('c', c))}; U = recorte.U * 1000; C = le(c, 'kr_cor', 'color', 4).astype(float); R = le(r, 'kr_cor', 'color', 4).astype(float)
    fora = np.flatnonzero((P['c'][:, 2] > 1.15) & recorte.regiao(P['c'], .16) & ~recorte.regiao(P['c'], .015)); fora = fora[::2]; T = KDTree(len(fora)); [T.insert(P['c'][i].tolist(), int(i)) for i in fora]; T.balance(); p = P['r']; k = np.flatnonzero((p[:, 2] > 1.15) & recorte.regiao(p, .12) & ~recorte.regiao(p, -.30)); W = np.zeros(len(p)); N = R.copy(); MA = {m: (le(c, m, 'color', 4).astype(float), le(r, m, 'color', 4).astype(float)) for m in ('kr_a', 'kr_m', 'kr_n')}; V = np.zeros(len(p)); NM = {m: v[1].copy() for m, v in MA.items()}
    for i in k:
        q = T.find_n(p[i].tolist(), 24); d = q[0][2] * U; x, y = p[i, 0] - recorte.MEIO, p[i, 1]; onda = .5 + .5 * np.sin(x * 61 + 2.1 * np.sin(y * 47)) * np.sin(y * 53 + 1.7 * np.sin(x * 39)); w = 1 - s((d - .4) / (2.0 + 1.8 * onda))
        if abs(x) < .20: w = max(w, 1 - s(((-.16 - y) * U - .6 * onda) / (5.5 + 2.5 * onda)))
        v = 1 - s((d - 2.6) / (2.0 + 1.2 * onda))
        if v > 0:
            V[i] = v; z = np.array([1 / (e + .006) for _, _, e in q[:8]]); z /= z.sum(); j8 = [j for _, j, _ in q[:8]]
            for m in MA: NM[m][i] = z @ MA[m][0][j8]
        if w > 0: W[i] = w; N[i, :3] = np.median([C[j, :3] for _, j, _ in q], 0)
    yb = lambda q: (np.abs(q[:, 0] - recorte.MEIO) > .3) & (np.abs(q[:, 0] - recorte.MEIO) < 1.2) & (q[:, 2] > 1.28); beira, resto, corpo_ = yb(p) & (V > .6), yb(p) & (V <= 0) & (p[:, 1] > -1.0), yb(P['c']) & (P['c'][:, 1] > -.70) & (P['c'][:, 1] < -.55)
    for nome, M_ in [(m, MA[m]) for m in ('kr_a', 'kr_m')] + [('kr_cor', (C, R))]: print('BEIRA', nome, 'rosto na beira', M_[1][beira].mean(0).round(3), 'rosto longe', M_[1][resto].mean(0).round(3), 'corpo', M_[0][corpo_].mean(0).round(3), flush=True)
    for m, (_, a) in MA.items(): r.data.attributes[m].data.foreach_set('color', (a * (1 - V[:, None]) + NM[m] * V[:, None]).astype(np.float32).ravel())
    R[:, :3] = R[:, :3] * (1 - W[:, None]) + N[:, :3] * W[:, None]; r.data.attributes['kr_cor'].data.foreach_set('color', R.astype(np.float32).ravel()); r.data.update(); print('IGUALA_COR', int((W > .05).sum()), 'pontos do rosto na cor do dorso', flush=True)

def bicho(corpo_blend, corpo_json, rosto_blend, rosto_json, peso='perto', colecao=None, veste=False, labio=.002, pronta=None):
    """veste=True já passa o preparo da pele, na ordem certa: corpo INTEIRO, só então o corte, e o rosto à parte. pronta = pele_krav_vN.blend (o corpo já preparado pela PELE): pula o preparo do corpo; corpo_blend tem de ser o corpo de onde ela saiu"""
    import krav
    esq = krav.le_esqueleto(junta_esqueletos(corpo_json, rosto_json)); obj = krav.carrega(corpo_blend, peso, colecao)
    pronta = pronta or (os.environ.get('PELE_PRONTA') if veste else None)
    if pronta:
        import bpy, pele, bruto as B
        cru = obj; obj = krav.carrega(pronta, peso, colecao); assert set(cru) == set(obj), set(cru) ^ set(obj); pele.tira_pelo([cru['corpo']]); v = _co(cru['corpo']); w = _co(obj['corpo']); assert len(v) == len(w), f'a pele pronta não saiu deste corpo: {len(w) // 3} pontos contra {len(v) // 3}'; d = np.linalg.norm((v - w).reshape(-1, 3), axis=1) * 1000; print('PELE PRONTA: dorso devolvido, mexeu até', round(float(d.max()), 2), 'mm em', int((d > .05).sum()), 'pontos', flush=True); assert d.max() < 4; _co(obj['corpo'], v); _some(cru); [setattr(o, 'name', n) for n, o in obj.items()]; trocado = [o.name for n, o in obj.items() if o.name != n and not colecao]; trocado and print('AVISO nome com sufixo (outro bicho na cena?):', trocado[:5], flush=True); veste = True
    elif veste:
        import bpy, pele, bruto as B
        ec = krav.le_esqueleto(corpo_json); krav.posa(obj, krav.mundo(ec, {}, np.eye(4)), ec); bpy.context.view_layer.update(); pele.tira_pelo(obj); casca = ('corpo',); antes = {n: _co(obj[n]) for n in casca}; pele.prepara(obj, None, pele.pontas_do_esqueleto(ec), cima=B.gira((0, .45, .89)), palma=B.PALMA, **(dict(juntas=pele.juntas_do_esqueleto(ec)) if hasattr(pele, 'juntas_do_esqueleto') else {})); [_co(obj[n], v) for n, v in antes.items()]   # a lima da pele afunda o dorso 1,7 mm e descola do rosto; o corpo já vem limpo
    corta = lambda X: recorte.apaga(X, recorte.FOLGA[peso]); inteiro = obj['corpo'].data.copy(); t = len(inteiro.polygons); n = krav.tira_rosto(obj, corta, labio)
    if n > .7 * t:   # a limpeza de lascas do krav.py (menos de 400 pontos) pode levar o corpo inteiro na malha rala: refaz só com o recorte
        print('TIRA_ROSTO', peso, 'levou', n, 'de', t, 'faces: refeito sem a limpeza de lascas', flush=True); obj['corpo'].data = inteiro; n = _corta(inteiro, corta)
    print('TIRA_ROSTO', peso, n, 'faces do corpo saíram', flush=True); obj.update(krav.carrega(rosto_blend, peso, colecao)); falta = [k for k in obj if k not in esq['pecas']]; assert not falta, falta
    if not os.environ.get('SEM_ASSENTA') and peso == 'perto': import bpy; krav.posa(obj, krav.mundo(esq, {}, np.eye(4)), esq); bpy.context.view_layer.update(); assenta(obj)
    if veste: krav.posa(obj, krav.mundo(esq, {}, np.eye(4)), esq); bpy.context.view_layer.update(); prepara_rosto(obj); limpa_rosto(obj['rosto_fixo']); os.environ.get('SEM_ASSENTA') or iguala_cor(obj)
    return obj, esq

def emenda(obj):
    """mede a emenda: distância (mm) de cada ponto da beira cortada do corpo até o rosto parado; positivo = o rosto passa por cima"""
    import bmesh
    from mathutils.bvhtree import BVHTree
    c, r = obj['corpo'].data, obj['rosto_fixo'].data; ro = np.array(obj['rosto_fixo'].matrix_world)[:3, 3]; co = np.array(obj['corpo'].matrix_world)[:3, 3]; b = bmesh.new(); b.from_mesh(r); t = BVHTree.FromBMesh(b); b.free(); b = bmesh.new(); b.from_mesh(c); q = np.array([v.co[:] for e in b.edges if len(e.link_faces) == 1 for v in e.verts]); b.free(); q = np.unique(q, axis=0) + co; reg = recorte.regiao(recorte.no_arquivo(q), .05); q = q[reg]; D = []
    for p in q - ro:
        x = t.find_nearest(p.tolist()); D.append(-np.dot(p - np.array(x[0]), np.array(x[1])) * 1000 if x[0] is not None and x[3] < .004 else np.nan)
    D = np.array(D); return q, D

def fresta(obj, alcance=.003):
    """de cada ponto da beira cortada do corpo, um raio atravessa a emenda: devolve (pontos, fração sem nada do rosto por cima nem por baixo = fresta vazada)"""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    b = bmesh.new(); b.from_mesh(obj['rosto_fixo'].data); t = BVHTree.FromBMesh(b); b.free(); ro = obj['rosto_fixo'].matrix_world.translation; co = obj['corpo'].matrix_world.translation; b = bmesh.new(); b.from_mesh(obj['corpo'].data); b.normal_update(); L = {v for e in b.edges if len(e.link_faces) == 1 for v in e.verts}; L = [(v.co + co, v.normal.copy()) for v in L]; b.free(); reg = recorte.regiao(recorte.no_arquivo(np.array([p[:] for p, _ in L])), .05); L = [x for x, k in zip(L, reg) if k]
    nada = [t.ray_cast(p - ro + n * alcance, -n, 2 * alcance)[0] is None for p, n in L]; return np.array([p[:] for p, _ in L]), np.array(nada)
