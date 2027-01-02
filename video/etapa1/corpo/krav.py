# krav.py: o boneco articulado do Krávi. Conta em numpy puro (serve fora do Blender); o que mexe em objeto so roda dentro do Blender
#
#   esq = le_esqueleto('krav_esqueleto.json')
#   M   = mundo(esq, angulos, M_corpo)            angulos = {'pata_E1_mero': [graus], ...}; M_corpo = 4x4 do corpo no mundo
#   ang = ik_pata(esq, 'E1', M_corpo, alvo, dedo_dir)   angulos que poem a ponta da pata no alvo (metros, mundo)
#   obj = carrega('corpo_krav_v1.blend', 'perto')  objetos pelo nome da peca; peso = perto | medio | multidao
#   posa(obj, M)                                   poe o bicho numa pose
#   anima(obj, 'andar.npz')                        grava as chaves lineares quadro a quadro (o desfoque de movimento funciona)
#
# Duas matrizes, para ninguem confundir:
#   M[peca]  leva a coordenada do corpo NA POSE DO ESCANEAMENTO para o mundo (formula do contrato, secao 3)
#   objeto   matrix_world do objeto = M[peca] . T(pivo), porque a origem do objeto fica na junta. E ESTA que vai em 'mundo' do .npz
import json, math
import numpy as np

PATAS = ['E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4']      # ordem das patas em 'ponta' e 'apoio'
SEGMENTOS = ['coxa', 'mero', 'carpo', 'propodo', 'dactilo']
SEG_PINCA = ['base', 'mero', 'carpo', 'palma', 'dedo']


def le_esqueleto(x):
    e = json.load(open(x)) if isinstance(x, str) else dict(x)
    p = e['pecas']; ordem = []
    def poe(n):
        if n in ordem: return
        if p[n].get('pai') in p: poe(p[n]['pai'])
        ordem.append(n)
    for n in p: poe(n)
    e['ordem'] = ordem
    return e


def gira(eixo, graus):
    a = np.asarray(eixo, float); a = a / np.linalg.norm(a); t = math.radians(graus); c, s = math.cos(t), math.sin(t); x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def leva(R=None, t=(0, 0, 0)):
    M = np.eye(4); M[:3, 3] = t
    if R is not None: M[:3, :3] = R
    return M


def junta(pivo, eixos, graus):
    """T(pivo) R1 R2 ... T(-pivo)"""
    R = np.eye(3)
    for a, g in zip(eixos, graus): R = R @ gira(a, g)
    p = np.asarray(pivo, float)
    return leva(R, p - R @ p)


def angulo_de(esq, angulos, nome):
    n = len(esq['pecas'][nome].get('eixos', []))
    g = np.atleast_1d(angulos.get(nome, [0.] * n)).astype(float)
    return g if len(g) == n else np.zeros(n)


def mundo(esq, angulos, M_corpo=None):
    """{peca: 4x4} que leva a pose do escaneamento para o mundo"""
    M = {}; C = np.eye(4) if M_corpo is None else np.asarray(M_corpo, float)
    for n in esq['ordem']:
        p = esq['pecas'][n]; pai = M[p['pai']] if p.get('pai') in M else C
        M[n] = pai @ junta(p['pivo'], p['eixos'], angulo_de(esq, angulos, n)) if p.get('eixos') else pai.copy()
    return M


def do_objeto(esq, M, nome):
    """matrix_world do objeto da peca (origem na junta)"""
    return M[nome] @ leva(t=esq['pecas'][nome]['pivo'])


def leva_ponto(M, p):
    return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]


def ponta(esq, M, membro):
    """ponto que toca o chao (pata) ou a ponta do dedo que abre (pinca). membro = 'E1' ou 'pinca_E'"""
    n = 'pata_%s_dactilo' % membro if membro in PATAS else membro + '_dedo'
    return leva_ponto(M[n], esq['pecas'][n]['ponta'])


def prende(esq, nomes, g):
    L = np.array([l for n in nomes for l in esq['pecas'][n]['limites']], float)
    return np.clip(g, L[:, 0], L[:, 1])


def resolve(esq, nomes, M_corpo, ponto, alvo, direcao=None, dir_alvo=None, inicio=None, preferida=None,
            peso_dir=.25, peso_pref=.002, voltas=80, tol=2e-5, meio=()):
    """minimos quadrados amortecidos numa corrente de pecas. ponto = no fim da corrente (pose zero).
    direcao = vetor na pose zero preso na ultima peca; dir_alvo = para onde ele deve apontar no mundo.
    meio = [(peca, ponto no mundo, peso)]: por onde a junta dessa peca deve passar (o joelho, o tornozelo); peso 1 = tao firme quanto o alvo.
    devolve (angulos em graus, um vetor; erro em metros)"""
    P = esq['pecas']; ks = [(n, i) for n in nomes for i in range(len(P[n]['eixos']))]; m = len(ks); corte = {}
    for k, (n, _) in enumerate(ks): corte.setdefault(n, k)
    Lim = np.radians(np.array([P[n]['limites'][i] for n, i in ks], float))
    pref = np.zeros(m) if preferida is None else np.radians(np.asarray(preferida, float)); wp = np.array([peso_pref * (40. if n.endswith('propodo') else 1.) for n, _ in ks]) ** .5   # o propodo so sai do meio quando precisa
    q = np.clip(pref if inicio is None else np.radians(np.asarray(inicio, float)), Lim[:, 0], Lim[:, 1])
    alvo = np.asarray(alvo, float); esc = .03   # metro -> radiano: 3 cm de alavanca
    if dir_alvo is not None: dir_alvo = np.asarray(dir_alvo, float) / np.linalg.norm(dir_alvo); direcao = np.asarray(direcao, float) / np.linalg.norm(direcao)
    base = np.asarray(M_corpo, float)
    def frente(q):
        M = base.copy(); ax = []; pv = []; k = 0
        for n in nomes:
            p = np.asarray(P[n]['pivo'], float); R = np.eye(3); w = leva_ponto(M, p)
            for a in P[n]['eixos']:
                a = np.asarray(a, float); a = a / np.linalg.norm(a)
                ax.append(M[:3, :3] @ R @ a); pv.append(w); R = R @ gira(a, math.degrees(q[k])); k += 1
            M = M @ leva(R, p - R @ p)
        return M, np.array(ax), np.array(pv)
    lam = 1e-3; M, ax, pv = frente(q)
    def erro(M, q, pv):
        r = [(alvo - leva_ponto(M, ponto)) / esc]
        if dir_alvo is not None: r.append(peso_dir * (dir_alvo - M[:3, :3] @ direcao))
        for n, X, w in meio: r.append(w * (np.asarray(X, float) - pv[corte[n]]) / esc)
        r.append(wp * (pref - q)); return np.concatenate(r)
    r = erro(M, q, pv); custo = r @ r
    for _ in range(voltas):
        t = leva_ponto(M, ponto); J = [np.cross(ax, t - pv).T / esc]
        if dir_alvo is not None: J.append(peso_dir * np.cross(ax, M[:3, :3] @ direcao).T)
        for n, X, w in meio:
            k = corte[n]; K = np.zeros((3, m)); K[:, :k] = np.cross(ax[:k], pv[k] - pv[:k]).T; J.append(w * K / esc)
        J.append(np.diag(wp)); J = np.concatenate(J)
        g = J.T @ r; solto = ~(((q <= Lim[:, 0] + 1e-9) & (g < 0)) | ((q >= Lim[:, 1] - 1e-9) & (g > 0)))
        if not solto.any(): break
        H = J[:, solto].T @ J[:, solto]; andou = False
        for _ in range(8):
            d = np.zeros(m); d[solto] = np.linalg.solve(H + lam * np.eye(len(H)), g[solto])
            q2 = np.clip(q + np.clip(d, -.35, .35), Lim[:, 0], Lim[:, 1]); M2, ax2, pv2 = frente(q2); r2 = erro(M2, q2, pv2); c2 = r2 @ r2
            if c2 < custo: andou = True; break
            lam = min(lam * 6, 1e3)
        if not andou: break
        passo = np.abs(q2 - q).max(); q, M, ax, pv, r, custo = q2, M2, ax2, pv2, r2, c2; lam = max(lam / 4, 1e-7)
        if passo < 1e-6: break
    for _ in range(15):   # acerto final: leva a ponta exatamente ao alvo, mexendo o minimo nas juntas
        t = leva_ponto(M, ponto); e = alvo - t
        if np.linalg.norm(e) < tol: break
        J = np.cross(ax, t - pv).T; solto = ((q > Lim[:, 0] + 1e-6) | (J.T @ e > 0)) & ((q < Lim[:, 1] - 1e-6) | (J.T @ e < 0)); J = J * (solto / (1 + 30 * wp ** 2)); d = J.T @ np.linalg.solve(J @ J.T + 1e-9 * np.eye(3), e)
        q = np.clip(q + np.clip(d, -.12, .12), Lim[:, 0], Lim[:, 1]); M, ax, pv = frente(q)
    return np.degrees(q), float(np.linalg.norm(alvo - leva_ponto(M, ponto)))


def joelho_em_pe(esq, pata, M_corpo, alvo, pende=0., cima=(0, 0, 1), anca=None):
    """a pata mora num plano quase em pe que passa pela anca e pelo pe. Devolve (joelho, tornozelo) no mundo. pende = graus que o joelho cai para a frente do bicho"""
    P = esq['pecas']; n = 'pata_%s_' % pata; J = {s: np.asarray(P[n + s]['pivo'], float) for s in SEGMENTOS}; pt = np.asarray(P[n + 'dactilo']['ponta'], float)
    L1, L2, L3 = np.linalg.norm(J['carpo'] - J['mero']), np.linalg.norm(J['dactilo'] - J['carpo']), np.linalg.norm(pt - J['dactilo']); H = leva_ponto(M_corpo, J['mero']) if anca is None else np.asarray(anca, float)
    cima = np.asarray(cima, float); d = np.asarray(alvo, float) - H; m = np.linalg.norm(d); a = d / m; b = cima - (cima @ a) * a; b /= np.linalg.norm(b); sg = 1. if pata[0] == 'E' else -1.; t = math.radians(pende)
    b = b * math.cos(t) + sg * np.cross(a, b) * math.sin(t); k = np.cross(a, b); u2 = cima - (cima @ k) * k; u2 /= np.linalg.norm(u2); u1 = a - (a @ u2) * u2; u1 /= np.linalg.norm(u1); x, y = d @ u1, d @ u2
    th = math.radians(float(np.interp(x / (L1 + L2 + L3), [.10, .45, .62, .80, 1.], [-14., -6., 6., 24., 46.]))); longe = .99 * (L1 + L2); beta = math.atan2(x, -y); fol = math.acos(max(-1., min(1., (m * m + L3 * L3 - longe ** 2) / (2 * L3 * m))))
    for _ in range(30):   # dactilo quase em pe, sem dobrar para fora
        th = min(max(th, beta - fol), beta + fol); A = np.array([x - L3 * math.sin(th), y + L3 * math.cos(th)]); D = np.linalg.norm(A); f = math.atan2(A[1], A[0]) + math.acos(max(-1., min(1., (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))); K = L1 * np.array([math.cos(f), math.sin(f)])
        dob = math.atan2(A[0] - K[0], K[1] - A[1]) - th; th += .5 * (dob - min(max(dob, math.radians(-7)), math.radians(44)))
    return H + K[0] * u1 + K[1] * u2, H + A[0] * u1 + A[1] * u2


def parte(esq, nomes, g):
    """vetor de graus -> {peca: [graus]}"""
    o = {}; k = 0
    for n in nomes:
        m = len(esq['pecas'][n]['eixos']); o[n] = [float(x) for x in g[k:k + m]]; k += m
    return o


def junta_graus(esq, nomes, angulos):
    return np.concatenate([angulo_de(esq, angulos, n) for n in nomes])


def ik_pata(esq, pata, M_corpo, alvo, dedo_dir=None, inicio=None, preferida='descanso', em_pe=None, **op):
    """angulos da pata ('E1'..'D4') que poem a ponta no alvo (mundo, metros).
    dedo_dir = para onde o dactilo aponta no mundo, da junta para a ponta (None = livre; (0, 0, -1) = em pe no chao).
    inicio = angulos do quadro anterior (deixa o movimento continuo).
    em_pe = None ou graus que o joelho pende para a frente: mantem a pata num plano em pe, com o joelho alto. devolve ({peca: [graus]}, erro em metros)"""
    nomes = ['pata_%s_%s' % (pata, s) for s in SEGMENTOS]; dac = esq['pecas'][nomes[-1]]
    if em_pe is not None:
        op['meio'] = [(nomes[2], None, .5), (nomes[4], None, .35)]; C = np.asarray(M_corpo, float); anca = None; c0 = leva_ponto(C, esq['pecas'][nomes[0]]['pivo']); eixo = C[:3, :3] @ np.asarray(esq['pecas'][nomes[0]]['eixos'][0], float); h0 = leva_ponto(C, esq['pecas'][nomes[1]]['pivo'])
        for _ in range(3):   # a anca anda um pouco com o giro da coxa
            kn, to = joelho_em_pe(esq, pata, C, alvo, em_pe, (0, 0, 1), anca); u = (C[:3, :3] @ np.subtract(esq['pecas'][nomes[2]]['pivo'], esq['pecas'][nomes[1]]['pivo'])); v = kn - (h0 if anca is None else anca); u = u - (u @ eixo) * eixo; v = v - (v @ eixo) * eixo; g = math.degrees(math.atan2(np.cross(u, v) @ eixo, u @ v)); lo, hi = esq['pecas'][nomes[0]]['limites'][0]; anca = c0 + gira(eixo, min(max(g, lo), hi)) @ (h0 - c0)
        op['meio'] = [(nomes[2], kn, .5), (nomes[4], to, .35)]
    pref = esq['poses'].get(preferida, {}) if isinstance(preferida, str) else (preferida or {})
    pref = junta_graus(esq, nomes, pref); ini = pref if inicio is None else junta_graus(esq, nomes, inicio) if isinstance(inicio, dict) else inicio
    g, e = resolve(esq, nomes, M_corpo, dac['ponta'], alvo, np.subtract(dac['ponta'], dac['pivo']), dedo_dir, ini, pref, **op)
    return parte(esq, nomes, g), e


def ik_pinca(esq, lado, M_corpo, alvo, palma_dir=None, abre=None, ponto=None, inicio=None, preferida='descanso', cotovelo=None, **op):
    """poe a boca da pinca (meio entre as duas pontas, ou 'ponto' na pose zero) no alvo. palma_dir = para onde a pinca aponta.
    abre = graus do dedo; cotovelo = por onde passa a junta mero-carpo (mundo). devolve ({peca: [graus]}, erro em metros)"""
    nomes = ['pinca_%s_%s' % (lado, s) for s in SEG_PINCA[:-1]]; pal = esq['pecas'][nomes[-1]]
    if cotovelo is not None: op['meio'] = [(nomes[2], cotovelo, .5)]
    pref = esq['poses'].get(preferida, {}) if isinstance(preferida, str) else (preferida or {})
    pr = junta_graus(esq, nomes, pref); ini = pr if inicio is None else junta_graus(esq, nomes, inicio) if isinstance(inicio, dict) else inicio
    pt = pal['pega'] if ponto is None else ponto
    g, e = resolve(esq, nomes, M_corpo, pt, alvo, np.subtract(pt, pal['pivo']), palma_dir, ini, pr, **op)
    a = parte(esq, nomes, g); d = 'pinca_%s_dedo' % lado
    a[d] = [float(prende(esq, [d], np.array([abre if abre is not None else angulo_de(esq, pref, d)[0]]))[0])]
    return a, e


# ---------- arquivo de animacao ----------
def grava_npz(arquivo, esq, quadros, M_corpo, qps=30, apoio=None, extras=None):
    """quadros = lista de {peca: [graus]}; M_corpo = (n,4,4); extras = {nome: (n,4,4)} para provisao e afins"""
    n = len(quadros); pec = list(esq['ordem']); W = np.zeros((n, len(pec) + len(extras or {}), 4, 4), np.float32); pt = np.zeros((n, 8, 3))
    for q in range(n):
        M = mundo(esq, quadros[q], M_corpo[q])
        for i, p in enumerate(pec): W[q, i] = do_objeto(esq, M, p)
        for i, p in enumerate(PATAS): pt[q, i] = ponta(esq, M, p)
    for j, (nome, X) in enumerate((extras or {}).items()): W[:, len(pec) + j] = X
    np.savez_compressed(arquivo, qps=qps, pecas=np.array(pec + list(extras or {})), mundo=W, ponta=pt.astype(np.float32),
                        apoio=np.zeros((n, 8), bool) if apoio is None else np.asarray(apoio, bool))


# ---------- dentro do Blender ----------
def carrega(arquivo, peso='perto', colecao=None):
    """traz as pecas do .blend e devolve {nome da peca: objeto}. Use sempre o dicionario: com dois bichos na cena o nome do objeto ganha .001"""
    import bpy
    with bpy.data.libraries.load(arquivo, link=False) as (de, pa):
        pa.objects = [o for o in de.objects if o.startswith('krav:')]; pa.meshes = [m for m in de.meshes if m.endswith('@' + peso)]
    col = colecao or bpy.context.scene.collection; r = {}
    malhas = {m.name.split('@')[0]: m for m in pa.meshes if m}
    for o in pa.objects:
        nome = o['peca']; o.data = malhas[nome]; o.name = nome; o.rotation_mode = 'QUATERNION'; o.parent = None; col.objects.link(o); r[nome] = o   # o nome do contrato; se ja ha outro bicho na cena, o Blender poe .001
    return r


def tira_rosto(obj, apaga, labio=.002):
    """abre o lugar do bloco ROSTO: apaga = funcao dele (rosto/recorte.py) que recebe o meio das faces em metros, na pose do escaneamento. Tira faces do 'corpo' e os olhos do escaneamento. labio = quanto a borda nova do dorso vira para baixo (m), para nao abrir fenda atras do rosto"""
    import bpy
    for n in [n for n in obj if n.startswith(('olho_', 'dobra_olho_'))]: bpy.data.objects.remove(obj.pop(n))
    m = obj['corpo'].data; k = len(m.vertices); X = np.empty(k * 3, np.float32); m.attributes['pos_corpo'].data.foreach_get('vector', X); X = X.reshape(-1, 3)
    f = np.empty(len(m.polygons) * 3, int); m.loops.foreach_get('vertex_index', f); d = np.zeros(k); m.attributes['dentro'].data.foreach_get('value', d); f = f.reshape(-1, 3); sai = np.asarray(apaga(X[f].mean(1)), bool) & (d[f].min(1) < .5)   # parede de dentro dos encaixes fica
    lab = np.arange(k); fica = f[~sai]   # lasca solta que sobra do recorte tambem sai: fica o maior pedaco e o que tiver pelo menos 4% dele (vale para qualquer peso)
    while True:
        novo = lab.copy(); np.minimum.at(novo, fica, lab[fica].min(1)[:, None]); novo = novo[novo]
        if (novo == lab).all(): break
        lab = novo
    quantas = np.bincount(lab[fica[:, 0]], minlength=k); sai = sai | (quantas[lab[f[:, 0]]] < .04 * quantas.max())
    import bmesh
    b = bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); N = {v: v.normal.copy() for v in b.verts}
    for e in b.edges: e.tag = len(e.link_faces) < 2
    bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(sai)], context='FACES'); sobe = lambda v: N[v].z > .1
    solta = {e for e in b.edges if len(e.link_faces) == 1 and not e.tag}; uv_ = list(b.loops.layers.uv.values()); tapou = 0
    while solta:   # furo pequeno que o recorte abriu na parede (via-se o chao por ele): fecha; a boca grande, que e do ROSTO, fica
        laco = [solta.pop()]; pilha = list(laco[0].verts)
        while pilha:
            for e in pilha.pop().link_edges:
                if e in solta: solta.discard(e); laco.append(e); pilha += e.verts
        if sum(e.calc_length() for e in laco) < .016 and len(laco) > 2:
            r_ = bmesh.ops.triangle_fill(b, use_beauty=True, edges=laco); nv = [f_ for f_ in r_['geom'] if isinstance(f_, bmesh.types.BMFace)]; tapou += bool(nv)
            for f_ in nv:
                f_.smooth = True
                for y in f_.loops:
                    z_ = next((w for w in y.vert.link_loops if w.face not in nv), None)
                    if z_:
                        for u in uv_: y[u].uv = z_[u].uv
    print('krav: furos pequenos fechados no recorte', tapou)
    beira = [e for e in b.edges if len(e.link_faces) == 1 and not e.tag and sobe(e.verts[0]) and sobe(e.verts[1])] if labio else []; pos = b.verts.layers.float_vector.get('pos_corpo'); uvs = list(b.loops.layers.uv.values()); fora = {}; novo = {}
    for e in beira:   # para onde a casca seguiria se nao tivesse sido cortada
        meio = e.link_faces[0].calc_center_median()
        for v in e.verts: fora.setdefault(v, []).append((v.co - meio).normalized())
    for v, d in fora.items():
        d = sum(d[1:], d[0].copy()); d -= N[v] * d.dot(N[v]); d = d.normalized() if d.length > 1e-9 else d; novo[v] = []
        for frente, baixo in ((.15, .35), (.2, 1.)):
            x = (d * frente - N[v] * baixo) * labio; w = b.verts.new(v.co + x, v)
            if pos: w[pos] = v[pos] + x
            novo[v].append(w)
    for e in beira:
        l = e.link_loops[0]; p, q = l.vert, l.link_loop_next.vert; cor = {x: {u: y[u].uv.copy() for u in uvs} for x, y in ((p, l), (q, l.link_loop_next))}; P_, Q_ = [p] + novo[p], [q] + novo[q]
        for k_ in range(2):
            for tri in ((Q_[k_], P_[k_], P_[k_ + 1]), (Q_[k_], P_[k_ + 1], Q_[k_ + 1])):
                fc = b.faces.new(tri, l.face); fc.smooth = True
                for y in fc.loops:
                    for u in uvs: y[u].uv = cor[p if y.vert in P_ else q][u]
    b.normal_update(); b.to_mesh(m); b.free(); return int(sai.sum())


def posa(obj, M, esq):
    import mathutils
    for n, o in obj.items():
        o.matrix_world = mathutils.Matrix(do_objeto(esq, M, n if n in M else esq['pecas'][n]['pai']).tolist())


def anima(obj, arquivo, primeiro=1, passo=1.0):
    """chaves lineares de lugar e giro em cada quadro, direto nas curvas (rapido). quadro = primeiro + i * passo"""
    import bpy, mathutils
    z = np.load(arquivo, allow_pickle=False); pec = [str(p) for p in z['pecas']]; W = z['mundo']; n = len(W); t = primeiro + np.arange(n) * passo
    for i, p in enumerate(pec):
        o = obj.get(p)
        if o is None: continue
        L = W[:, i, :3, 3]; Q = np.zeros((n, 4)); ant = None
        for k in range(n):
            q = mathutils.Matrix(W[k, i, :3, :3].tolist()).to_quaternion()
            if ant is not None and q.dot(ant) < 0: q.negate()
            Q[k] = q[:]; ant = q
        o.rotation_mode = 'QUATERNION'; o.animation_data_clear(); ac = bpy.data.actions.new('anda_' + p); o.animation_data_create().action = ac
        for cam, D in (('location', L), ('rotation_quaternion', Q)):
            for e in range(D.shape[1]):
                fc = ac.fcurves.new(cam, index=e); fc.keyframe_points.add(n)
                fc.keyframe_points.foreach_set('co', np.stack([t, D[:, e]], 1).astype(np.float32).ravel())
                fc.keyframe_points.foreach_set('interpolation', np.full(n, 1, np.int32)); fc.update()   # 1 = linear
    return float(z['qps']), n
