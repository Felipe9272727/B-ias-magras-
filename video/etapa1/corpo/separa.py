# separa.py: corta cada membro nas juntas, da ponta para a raiz. Devolve, por face, o nome da peca, e as linhas de corte
import json, os
import numpy as np
from malha import grafo, anda, media_vizinho, relevo, pedacos, pares
import recorte as rc

AQUI = os.path.dirname(os.path.abspath(__file__))
SEGM = ['dactilo', 'propodo', 'carpo', 'mero', 'coxa']
LARG = 6          # mm de folga para juntar sementes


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
        for alvo, sem in ((True, fonte), (False, ralo)):
            k, lb = pedacos(len(s.V), s.F[lado == alvo]); boas = np.unique(lb[s.F[sem][:, 0]])
            p = lb[s.F[:, 0]]; fora = (lado == alvo) & ~np.isin(p, boas); lado[fora] = not alvo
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
            dentro = corpo.copy(); idx = np.flatnonzero(dentro); sub = Bsub(B, idx)
            lado, f, c = sub.junta(fonte[idx], ralo[idx], seg)
            ja = np.isin(B.nome, [B.nomes.index(n) for n in B.nomes if n.startswith(m + '_')]); f[np.unique(B.F[ja])] = 1.   # o que ja foi cortado fica do lado de la inteiro
            B.aplica(f, '%s_%s' % (m, seg), dono='corpo')
            ls = B.linha('%s_%s' % (m, seg), 'corpo'); B.diz('  ', seg, 'custo', round(c * 1000, 2), 'lacos', [len(l) for l in ls], 'comprimento mm', [round(comprimento(B.V, l) * 1000, 1) for l in ls])


class Bsub(Bicho):
    """vista de so algumas faces, com os mesmos pontos"""
    def __init__(s, B, idx):
        s.V, s.F, s.A, s.custo = B.V, B.F[idx], B.A, B.custo


def comprimento(V, l):
    p = V[l]; return float(np.linalg.norm(p - np.roll(p, -1, 0), axis=1).sum())
