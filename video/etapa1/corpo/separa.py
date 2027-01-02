# separa.py: corta cada membro nas juntas, da ponta para a raiz. Devolve, por face, o nome da peca, e as linhas de corte
import json, os
import numpy as np
from scipy.spatial import cKDTree
from malha import grafo, anda, media_vizinho, relevo, pedacos, pares
import recorte as rc

AQUI = os.path.dirname(os.path.abspath(__file__))
SEGM = ['dactilo', 'propodo', 'carpo', 'mero', 'coxa']


def segs(m): return SEGP if m.startswith('pinca') else SEGM


def depois(m, i):
    """peca vizinha do lado do corpo"""
    t = segs(m); return 'corpo' if i == len(t) - 1 else '%s_%s' % (m, t[i + 1])



class Bicho:
    def __init__(s, V, F, U, M, diz=print):
        s.V, s.F, s.U, s.M, s.diz = V, F, U, M, diz; s.nome = np.full(len(F), 0); s.nomes = ['corpo']
        s.J = json.load(open(AQUI + '/juntas.json')); s.conta()

    def conta(s):
        """refaz grafo e relevo (depois de partir triangulos a malha muda)"""
        s.G = grafo(s.V, s.F); s.A = media_vizinho(len(s.V), s.F)
        s.rf, s.N = relevo(s.V, s.F, s.A, 6); s.rl, _ = relevo(s.V, s.F, s.A, 25); s.custo = rc.custo_sulco(s.rf, s.rl)

    def raiz(s, face_mask):
        return np.unique(s.F[face_mask])

    def junta(s, fonte, ralo, nome, alisa=6):
        """corta entre fonte e ralo (faces), parte os triangulos na linha e da 'nome' ao lado da fonte que ainda tinha o nome do ralo"""
        lado, c = rc.corte_minimo(s.V, s.F, fonte, ralo, s.custo)
        # fica so o pedaco ligado as sementes, e devolve ilhas perdidas ao lado certo
        lt = pedacos(len(s.V), s.F)[1]; perto_f = np.isin(lt[s.F[:, 0]], np.unique(lt[s.F[fonte][:, 0]]))   # ilha solta, longe do membro, nao vira membro
        for alvo, sem in ((True, fonte), (False, ralo)):
            k, lb = pedacos(len(s.V), s.F[lado == alvo]); boas = np.unique(lb[s.F[sem][:, 0]])
            p = lb[s.F[:, 0]]; fora = (lado == alvo) & ~np.isin(p, boas) & (perto_f | alvo); lado[fora] = not alvo
        perto = np.zeros(len(s.V), bool); a, b, f1, f2, _, _ = pares(s.F); q = lado[f1] != lado[f2]; perto[a[q]] = perto[b[q]] = True
        for _ in range(alisa + 2): perto = (s.A @ perto.astype(float)) > 0
        f = rc.alisa_lado(s.V, s.F, s.A, lado, alisa, perto)
        return lado, f, c

    def aplica(s, f, nome, dono=None):
        """parte na linha f = 0 e batiza o lado positivo"""
        if nome not in s.nomes: s.nomes.append(nome)
        V, F, cs, _, lado, _ = rc.parte_triangulos(s.V, s.F, dict(U=s.U, M=s.M, n=s.nome), f)
        s.V, s.F, s.U, s.M, s.nome = V, F, cs['U'], cs['M'], cs['n']; pos = lado if dono is None else lado & (s.nome == s.nomes.index(dono)); s.nome[pos] = s.nomes.index(nome); s.conta()

    def linha(s, a, b):
        """lacos onde a peca a encosta na peca b (pontos em ordem)"""
        ia, ib = s.nomes.index(a), s.nomes.index(b); F = s.F[(s.nome == ia)]
        pb = np.zeros(len(s.V), bool); pb[s.F[s.nome == ib]] = True
        r = [l for l in rc.voltas_da_borda(F) if pb[l].mean() > .6]
        return r


def faixa(B, m, larga=6e-4):
    """faces do corpo coladas na linha de outro membro ja cortado. Ficam no corpo: sem essa tira, dois vizinhos dividem a mesma linha e os dois buracos viram um so"""
    corpo = B.nome == 0; meu = [0] + [i for i, n in enumerate(B.nomes) if n.startswith(m)]; outro = ~np.isin(B.nome, meu); pc, po = np.zeros(len(B.V), bool), np.zeros(len(B.V), bool); pc[B.F[corpo]] = True; po[B.F[outro]] = True; b = np.flatnonzero(pc & po)
    if not len(b): return np.zeros(len(B.F), bool)
    return corpo & np.isfinite(cKDTree(B.V[b]).query(B.V, distance_upper_bound=larga)[0])[B.F].any(1)


def patas(B, quais):
    for m in quais:
        J = B.J[m]; fonte0 = None; B.diz(m); pr = None
        for i, seg in enumerate(SEGM):
            lo, hi = np.array(J['janela'][seg]) / 1000
            if i == 0: src = np.array([J['ponta']])
            else:
                F = B.F[B.nome == B.nomes.index('%s_%s' % (m, SEGM[i - 1]))]; src = np.unique(np.concatenate([l for l in rc.voltas_da_borda(F)]))
            # so anda pelo que ainda e corpo (lado de dentro da junta anterior)
            corpo = B.nome == 0; livre = np.zeros(len(B.V), bool); livre[B.F[corpo]] = True
            ok = np.zeros(len(B.V)); ok[livre] = 1
            G = B.G.multiply(ok[:, None]).multiply(ok[None, :]).tocsr() if i else B.G; G.eliminate_zeros()
            d = anda(G, src, hi + .03); df = np.where(np.isfinite(d), d, 9)[B.F]
            fonte = corpo & (df.max(1) < lo) if i else (df.max(1) < lo); ralo = ~fonte & ((df.min(1) > hi) | ~corpo)
            if i: ralo = ralo & corpo   # o que ja virou peca fica fora da conta
            if i: fx = faixa(B, m); fonte &= ~fx; ralo |= fx
            dentro = corpo.copy(); idx = np.flatnonzero(dentro); sub = Bsub(B, idx)
            lado, f, c = sub.junta(fonte[idx], ralo[idx], seg)
            ja = np.isin(B.nome, [B.nomes.index(n) for n in B.nomes if n.startswith(m + '_')]); f[np.unique(B.F[ja])] = 1.   # o que ja foi cortado fica do lado de la inteiro
            B.aplica(f, '%s_%s' % (m, seg), dono='corpo')
            ls = B.linha('%s_%s' % (m, seg), 'corpo'); B.diz('  ', seg, 'custo', round(c * 1000, 2), 'lacos', [len(l) for l in ls], 'comprimento mm', [round(comprimento(B.V, l) * 1000, 1) for l in ls])


def tiro(B, olho, a, b):
    """face atingida por um raio no referencial simetrico do arquivo (frente/tras: a = x, b = z; baixo/cima: a = x, b = y)"""
    import mathutils
    g = np.radians(25.82); Rx = np.array([[1, 0, 0], [0, np.cos(g), -np.sin(g)], [0, np.sin(g), np.cos(g)]]); o3 = np.array([0., -.645, .425]); e = .08 / 2.875
    o, d = {'tras': ((a, 9, b), (0, -1, 0)), 'frente': ((a, -9, b), (0, 1, 0)), 'baixo': ((a, b, -9), (0, 0, 1)), 'cima': ((a, b, 9), (0, 0, -1)), 'dir': ((-9, a, b), (1, 0, 0)), 'esq': ((9, a, b), (-1, 0, 0))}[olho]
    h = B.bvh.ray_cast(mathutils.Vector((Rx @ np.array(o, float) - o3) * e), mathutils.Vector(Rx @ np.array(d, float)))
    assert h[2] is not None, 'tiro no vazio %s %s %s' % (olho, a, b)
    return h[2], np.array(h[0])


SEGP = ['dedo', 'palma', 'carpo', 'mero', 'base']
RAIO = {'palma': .006, 'carpo': .005, 'mero': .006, 'base': .0035}


def pincas(B, quais):
    from mathutils.bvhtree import BVHTree
    for m in quais:
        J = B.J[m]; B.diz(m); B.bvh = BVHTree.FromPolygons(B.V.tolist(), B.F.tolist()); sem = {}
        for seg in SEGP[1:]:   # manchas de semente em volta de cada tiro
            fs, ps = zip(*[tiro(B, *t) for t in J[seg]]); B.diz('   semente', seg, [(p * 1000).round(1).tolist() for p in ps])
            sem[seg] = anda(B.G, np.unique(B.F[list(fs)]), RAIO[seg]) < RAIO[seg]
        fx = anda(B.G, J['fixo'], .05); sem['palma'] |= fx < .036
        dd = anda(B.G, J['ponta'], .06); sem['dedo'] = dd < .030
        x = np.abs(B.V[:, 0]); esterno = (x < J.get('esterno_x', .0135)) | (B.V[:, 1] > .030) | (B.V[:, 2] > .012) & (x < .036)
        for q, lim in (('1', .100), ('2', .108), ('3', .102), ('4', .078)): esterno |= anda(B.G, B.J['pata_%s%s' % (m[-1], q)]['ponta'], .115) < lim   # pata que ainda nao foi cortada
        for i, seg in enumerate(SEGP[:4]):   # mero sai junto com a base: o lado de dentro dos dois esta colado no corpo
            alem = np.zeros(len(B.V), bool)
            for t in SEGP[i + 1:]: alem[:len(sem[t])] |= sem[t]
            dentro = np.zeros(len(B.V), bool); dentro[:len(sem[seg])] = sem[seg]; corpo = B.nome == 0
            te = np.zeros(len(B.V), bool); te[:len(esterno)] = esterno
            if seg == 'mero': dentro |= alem; alem[:] = False
            if i == 0: alem[:len(dd)] |= (dd > .052) & np.isfinite(dd) | (fx < .036)
            ante = np.zeros(len(B.V), bool)   # a linha da junta anterior tambem e semente do lado de la
            if i: ante[np.unique(B.F[B.nome == B.nomes.index('%s_%s' % (m, SEGP[i - 1]))])] = True
            fonte = corpo & (dentro | ante)[B.F].all(1); ralo = corpo & ~fonte & (alem | te)[B.F].all(1)
            tira = faixa(B, m); fonte &= ~tira; ralo |= tira
            idx = np.flatnonzero(corpo); sub = Bsub(B, idx)
            lado, f, c = sub.junta(fonte[idx], ralo[idx], seg)
            ja = np.isin(B.nome, [B.nomes.index(n) for n in B.nomes if n.startswith(m + '_')]); f[np.unique(B.F[ja])] = 1.
            B.aplica(f, '%s_%s' % (m, seg), dono='corpo'); conta_lacos(B, '%s_%s' % (m, seg), seg, c)


def conta_lacos(B, nome, seg, c):
    ls = B.linha(nome, 'corpo'); B.diz('  ', seg, 'custo', round(c * 1000, 2), 'lacos', [len(l) for l in ls], 'comprimento mm', [round(comprimento(B.V, l) * 1000, 1) for l in ls], 'centro mm', [(B.V[l].mean(0) * 1000).round(1).tolist() for l in ls])


def manchas(B, pontos, raio, so=None):
    """pontos da malha em volta de tiros dados no referencial do contrato: cada tiro = [x, y, z (mm), direcao x, y, z]. so = faces que o tiro enxerga"""
    from mathutils.bvhtree import BVHTree
    import mathutils
    idx = np.flatnonzero(so) if so is not None else np.arange(len(B.F)); bvh = BVHTree.FromPolygons(B.V.tolist(), B.F[idx].tolist()); fs = []
    for t in pontos:
        h = bvh.ray_cast(mathutils.Vector([q / 1000 for q in t[:3]]), mathutils.Vector(t[3:]))
        if h[2] is not None: fs.append(idx[h[2]])
    return anda(B.G, np.unique(B.F[fs]), raio) < raio


def olhos(B, quais):
    """haste do olho, cortada no sulco da raiz"""
    for m in quais:
        J = B.J[m]; lo, hi = np.array(J['janela']) / 1000; d = anda(B.G, J['ponta'], hi + .03); df = np.where(np.isfinite(d), d, 9)[B.F]; corpo = B.nome == 0; fonte = corpo & (df.max(1) < lo); ralo = corpo & ~fonte & (df.min(1) > hi); idx = np.flatnonzero(corpo)
        lado, f, c = Bsub(B, idx).junta(fonte[idx], ralo[idx], m); B.aplica(f, m, dono='corpo'); conta_lacos(B, m, m, c)


def abdome(B):
    J = B.J['abdome']; corpo = B.nome == 0; dentro = manchas(B, J['dentro'], .0016, corpo); fora = manchas(B, J['fora'], .0016, corpo); fora |= (np.abs(B.V[:, 0]) > .021) | (B.V[:, 1] < -.006) | (B.V[:, 2] > .003)
    fx = faixa(B, 'abdome'); fonte = corpo & dentro[B.F].all(1) & ~fx; ralo = corpo & ~fonte & (fora[B.F].all(1) | fx); idx = np.flatnonzero(corpo); lado, f, c = Bsub(B, idx).junta(fonte[idx], ralo[idx], 'abdome'); B.aplica(f, 'abdome', dono='corpo'); conta_lacos(B, 'abdome', 'abdome', c)


def ischio(b, m, remendo):
    """corta o braco ja fechado na junta entre o isquio e o mero (o condilo branco); b e um Bicho so com o braco"""
    J = b.J[m]; sobe = manchas(b, J['mero_mm'], .004, remendo == 0); desce = manchas(b, J['base_mm'], .0035, remendo == 0)
    z_ = b.V[:, 2]; sobe |= z_ > J.get('mero_z', 0) / 1000; fonte = sobe[b.F].all(1); ralo = desce[b.F].all(1) & ~fonte; lado, f, c = b.junta(fonte, ralo, 'mero'); b.aplica(f, 'mero', dono='corpo'); conta_lacos(b, 'mero', 'isquio-mero', c)


class Bsub(Bicho):
    """vista de so algumas faces, com os mesmos pontos"""
    def __init__(s, B, idx):
        s.V, s.F, s.A, s.custo = B.V, B.F[idx], B.A, B.custo


def comprimento(V, l):
    p = V[l]; return float(np.linalg.norm(p - np.roll(p, -1, 0), axis=1).sum())


def arruma_ilhas(B, menor=1.5e-6):
    """pedacinhos soltos que sobraram entre dois cortes: passam para a peca que mais encosta neles; se nada encosta, saem"""
    ar = np.linalg.norm(np.cross(B.V[B.F[:, 1]] - B.V[B.F[:, 0]], B.V[B.F[:, 2]] - B.V[B.F[:, 0]]), axis=1) / 2; a, b, f1, f2, _, _ = pares(B.F); sai = np.zeros(len(B.F), bool)
    for i, n in enumerate(B.nomes):
        m = B.nome == i; lb = pedacos(len(B.V), B.F[m])[1][B.F[:, 0]]; lb = np.where(m, lb, -1); ids = np.unique(lb[m]); tam = {k: ar[lb == k].sum() for k in ids.tolist()}; maior = max(tam, key=tam.get)
        for k in ids.tolist():
            if k == maior: continue
            q = lb == k; viz = np.r_[B.nome[f2[q[f1] & ~q[f2]]], B.nome[f1[q[f2] & ~q[f1]]]]
            if tam[k] > menor: B.diz('   ilha grande fica em', n, 'faces', int(q.sum()), 'mm2', round(tam[k] * 1e6, 2), 'em mm', (B.V[B.F[q]].mean((0, 1)) * 1000).round(1).tolist()); continue
            if len(viz): B.nome[q] = np.bincount(viz).argmax()
            else: sai |= q
            B.diz('   ilhazinha de', n, 'faces', int(q.sum()), 'vai para', B.nomes[np.bincount(viz).argmax()] if len(viz) else 'fora', 'em mm', (B.V[B.F[q]].mean((0, 1)) * 1000).round(1).tolist())
    k = ~sai; B.F, B.U, B.M, B.nome = B.F[k], B.U[k], B.M[k], B.nome[k]
