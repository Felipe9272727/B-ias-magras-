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
            peso_dir=.25, peso_pref=.002, voltas=80, tol=2e-5):
    """minimos quadrados amortecidos numa corrente de pecas. ponto = no fim da corrente (pose zero).
    direcao = vetor na pose zero preso na ultima peca; dir_alvo = para onde ele deve apontar no mundo.
    devolve (angulos em graus, um vetor; erro em metros)"""
    P = esq['pecas']; ks = [(n, i) for n in nomes for i in range(len(P[n]['eixos']))]; m = len(ks)
    Lim = np.radians(np.array([P[n]['limites'][i] for n, i in ks], float))
    pref = np.zeros(m) if preferida is None else np.radians(np.asarray(preferida, float))
    q = np.clip(pref if inicio is None else np.radians(np.asarray(inicio, float)), Lim[:, 0], Lim[:, 1])
    alvo = np.asarray(alvo, float); esc = .03   # metro -> radiano: 3 cm de alavanca
    if dir_alvo is not None: dir_alvo = np.asarray(dir_alvo, float) / np.linalg.norm(dir_alvo); direcao = np.asarray(direcao, float) / np.linalg.norm(direcao)
    pai = P[nomes[0]].get('pai'); base = np.asarray(M_corpo, float)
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
    def erro(M, q):
        r = [(alvo - leva_ponto(M, ponto)) / esc]
        if dir_alvo is not None: r.append(peso_dir * (dir_alvo - M[:3, :3] @ direcao))
        r.append(peso_pref ** .5 * (pref - q)); return np.concatenate(r)
    r = erro(M, q); custo = r @ r
    for _ in range(voltas):
        t = leva_ponto(M, ponto); J = [np.cross(ax, t - pv).T / esc]
        if dir_alvo is not None: J.append(peso_dir * np.cross(ax, M[:3, :3] @ direcao).T)
        J.append(peso_pref ** .5 * np.eye(m)); J = np.concatenate(J)
        g = J.T @ r; solto = ~(((q <= Lim[:, 0] + 1e-9) & (g < 0)) | ((q >= Lim[:, 1] - 1e-9) & (g > 0)))
        if not solto.any(): break
        H = J[:, solto].T @ J[:, solto]; andou = False
        for _ in range(8):
            d = np.zeros(m); d[solto] = np.linalg.solve(H + lam * np.eye(len(H)), g[solto])
            q2 = np.clip(q + np.clip(d, -.35, .35), Lim[:, 0], Lim[:, 1]); M2, ax2, pv2 = frente(q2); r2 = erro(M2, q2); c2 = r2 @ r2
            if c2 < custo: andou = True; break
            lam = min(lam * 6, 1e3)
        if not andou: break
        passo = np.abs(q2 - q).max(); q, M, ax, pv, r, custo = q2, M2, ax2, pv2, r2, c2; lam = max(lam / 4, 1e-7)
        if passo < 1e-6: break
    return np.degrees(q), float(np.linalg.norm(alvo - leva_ponto(M, ponto)))


def parte(esq, nomes, g):
    """vetor de graus -> {peca: [graus]}"""
    o = {}; k = 0
    for n in nomes:
        m = len(esq['pecas'][n]['eixos']); o[n] = [float(x) for x in g[k:k + m]]; k += m
    return o


def junta_graus(esq, nomes, angulos):
    return np.concatenate([angulo_de(esq, angulos, n) for n in nomes])


def ik_pata(esq, pata, M_corpo, alvo, dedo_dir=None, inicio=None, preferida='descanso', **op):
    """angulos da pata ('E1'..'D4') que poem a ponta no alvo (mundo, metros).
    dedo_dir = para onde o dactilo aponta no mundo, da junta para a ponta (None = livre; (0, 0, -1) = em pe no chao).
    inicio = angulos do quadro anterior (deixa o movimento continuo). devolve ({peca: [graus]}, erro em metros)"""
    nomes = ['pata_%s_%s' % (pata, s) for s in SEGMENTOS]; dac = esq['pecas'][nomes[-1]]
    pref = esq['poses'].get(preferida, {}) if isinstance(preferida, str) else (preferida or {})
    pref = junta_graus(esq, nomes, pref); ini = pref if inicio is None else junta_graus(esq, nomes, inicio) if isinstance(inicio, dict) else inicio
    g, e = resolve(esq, nomes, M_corpo, dac['ponta'], alvo, np.subtract(dac['ponta'], dac['pivo']), dedo_dir, ini, pref, **op)
    return parte(esq, nomes, g), e


def ik_pinca(esq, lado, M_corpo, alvo, palma_dir=None, abre=None, ponto=None, inicio=None, preferida='descanso', **op):
    """poe a boca da pinca (meio entre as duas pontas, ou 'ponto' na pose zero) no alvo. palma_dir = para onde a pinca aponta.
    abre = graus do dedo. devolve ({peca: [graus]}, erro em metros)"""
    nomes = ['pinca_%s_%s' % (lado, s) for s in SEG_PINCA[:-1]]; pal = esq['pecas'][nomes[-1]]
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
def carrega(arquivo, peso='perto', prefixo='', colecao=None):
    """traz as pecas do .blend e devolve {nome da peca: objeto}. prefixo separa dois bichos na mesma cena ('taru_')"""
    import bpy
    with bpy.data.libraries.load(arquivo, link=False) as (de, pa):
        pa.objects = [o for o in de.objects if o.startswith('krav:')]; pa.meshes = [m for m in de.meshes if m.endswith('@' + peso)]
    col = colecao or bpy.context.scene.collection; r = {}
    malhas = {m.name.split('@')[0]: m for m in pa.meshes if m}
    for o in pa.objects:
        nome = o['peca']; o.data = malhas[nome]; o.name = prefixo + nome; o.rotation_mode = 'QUATERNION'; o.parent = None; col.objects.link(o); r[nome] = o
    return r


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
