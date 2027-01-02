# esqueleto.py <pecas.npz> <saida.json>: eixo, pivo, limite e ponta de cada peca, tirados da beira de cada junta. So numpy.
# Sinal dos angulos, igual nos dois lados: + leva a pata para a FRENTE (coxa, base, propodo), para CIMA (mero da pata), ESTICA (carpo, dactilo) ou ABRE (dedo, mero da pinca)
import sys, os, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
import junta as jt
from recorte import voltas_da_borda
SEGM = ['coxa', 'mero', 'carpo', 'propodo', 'dactilo']; SEGP = ['base', 'mero', 'carpo', 'palma', 'dedo']
ARFA = 22.   # vivo, a frente do bicho fica uns 20 a 25 graus mais alta que no escaneamento
CIMA = np.array([0, -np.sin(np.radians(ARFA)), np.cos(np.radians(ARFA))])          # o "para cima" do mundo, visto do corpo
PISA = {1: (.085, -.034), 2: (.110, .008), 3: (.092, .050), 4: (.055, .070)}; ALTO = .0325   # onde a ponta pisa (para fora, para tras), do centro do casco


def le(arq):
    z = np.load(arq, allow_pickle=False); return {str(n): {c: z['%s_%s' % (c, n)] for c in 'VFUMR'} for n in z['nomes']}


def chave(V): return np.ascontiguousarray(np.asarray(V, np.float32)).view('V12').ravel()


def beira(P, filha, mae):
    """laco da filha que encosta na mae, no sentido das faces da filha"""
    k = set(chave(P[mae]['V']).tolist()); V = P[filha]['V']; b = [l for l in voltas_da_borda(P[filha]['F']) if np.mean([q in k for q in chave(V[l]).tolist()]) > .6]
    assert b, 'sem junta entre %s e %s' % (filha, mae); return V[max(b, key=lambda l: np.linalg.norm(np.ptp(V[l], axis=0)))].astype(float)


def corpo_no_mundo(alto=ALTO, arfa=ARFA):
    t = np.radians(-arfa); M = np.eye(4); M[1:3, 1:3] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]; M[2, 3] = alto; return M


def angulo(u, v): return float(np.degrees(np.arccos(np.clip(jt.uni(u) @ jt.uni(v), -1, 1))))


def sinal(a, p, ponto, quer):
    """vira o eixo para o giro positivo levar 'ponto' para 'quer'"""
    return a if np.cross(a, ponto - p) @ quer > 0 else -a


def monta(P, J):
    """J = juntas.json (pontas e correcoes a mao em J[membro]['eixo'])"""
    S = {'corpo': dict(pai=None, pivo=[0, 0, 0], eixos=[], limites=[])}; T = {}; W = corpo_no_mundo(); R = W[:3, :3]
    V0 = J['_pontas']
    for m in sorted({n.rsplit('_', 1)[0] for n in P if n.startswith('pata')}):
        i = int(m[-1]); lado = -1. if m[5] == 'D' else 1.; n = {s: '%s_%s' % (m, s) for s in SEGM}; B = {s: beira(P, n[s], 'corpo' if s == 'coxa' else n[SEGM[k - 1]]) for k, s in enumerate(SEGM)}; pt = np.array(V0[m]); d = {}
        for s in SEGM[1:]:
            c, e, L, _ = jt.laco(B[s]); q, forca = jt.condilos(B[s], e); mao = J.get(m, {}).get('eixo', {}).get(s)
            if mao: q = np.array(mao) / 1000
            d[s] = dict(p=q.mean(0), a=jt.uni(q[1] - q[0]), q=q, forca=forca, L=L, e=e, c=c)
        A = lambda s: d[s]['a']; p = lambda s: d[s]['p']
        d['carpo']['a'] = sinal(A('carpo'), p('carpo'), pt, p('carpo') - p('mero')); d['dactilo']['a'] = sinal(A('dactilo'), p('dactilo'), pt, p('dactilo') - p('propodo'))
        if A('dactilo') @ A('carpo') < 0: T.setdefault('avisos', []).append(m + ': carpo e dactilo esticam para lados opostos')
        ns = jt.uni(A('carpo') + A('dactilo') * np.sign(A('dactilo') @ A('carpo'))); harm = d['mero']['a'] * np.sign(d['mero']['a'] @ ns); d['mero']['harm'] = harm
        d['propodo']['a'] = sinal(A('propodo'), p('propodo'), pt, np.array([0, -1., 0]))
        # plano da pata em pe, no mundo: vertical, passando pelo quadril e pelo ponto onde ela pisa
        H = R @ p('mero') + W[:3, 3]; f = np.array([lado * PISA[i][0], PISA[i][1], 0]); t = f - H; t[2] = 0; t = jt.uni(t); nt = R.T @ np.cross(t, [0, 0, 1.]); mm = jt.uni(nt - ns); a = jt.uni(CIMA - (CIMA @ mm) * mm); u, v = ns - (ns @ a) * a, nt - (nt @ a) * a; fi = float(np.degrees(np.arctan2(np.cross(u, v) @ a, u @ v)))
        c, e, L, _ = jt.laco(B['coxa']); a = sinal(a, c, p('carpo'), np.array([0, -1., 0])); fi = fi if a @ CIMA > 0 else -fi; d['coxa'] = dict(p=c, a=a, L=L, e=e, c=c, giro_em_pe=fi)
        d['mero']['a'] = jt.uni(ns * .5 + harm * .5) if angulo(harm, ns) < 30 else ns
        T[m] = {s: dict(pivo=(d[s]['p'] * 1000).round(2).tolist(), eixo=d[s]['a'].round(4).tolist(), volta=round(d[s]['L'] * 1000, 1), forca=round(d[s].get('forca', 0) * 1000, 2)) for s in SEGM}
        T[m]['geral'] = dict(comprimentos=[round(float(np.linalg.norm(x - y)) * 1000, 2) for x, y in zip([d['coxa']['p'], p('mero'), p('carpo'), p('propodo'), p('dactilo')], [p('mero'), p('carpo'), p('propodo'), p('dactilo'), pt])], giro_em_pe=round(fi, 1), coxa_x_cima=round(angulo(a * np.sign(a @ CIMA), CIMA), 1), mero_x_plano=round(angulo(harm, ns), 1), carpo_x_dactilo=round(angulo(A('carpo'), A('dactilo')), 1), propodo_x_dactilo=round(angulo(A('propodo'), A('dactilo')), 1), propodo_x_perna=round(angulo(A('propodo'), p('dactilo') - p('propodo')), 1))
        dob = lambda x, y, z: round(180 - angulo(y - x, z - y), 1)
        T[m]['geral']['abertura'] = dict(joelho=dob(p('mero'), p('carpo'), p('propodo')), pulso=dob(p('carpo'), p('propodo'), p('dactilo')), unha=dob(p('propodo'), p('dactilo'), pt)); T[m]['geral']['mero_inclina'] = round(90 - angulo(p('carpo') - p('mero'), CIMA), 1)
        for k, s in enumerate(SEGM): S[n[s]] = dict(pai='corpo' if k == 0 else n[SEGM[k - 1]], pivo=d[s]['p'].round(6).tolist(), eixos=[d[s]['a'].round(6).tolist()], limites=[[-180, 180]])
        S[n['dactilo']]['ponta'] = pt.round(6).tolist()
    for m in sorted({n.rsplit('_', 1)[0] for n in P if n.startswith('pinca')}):
        lado = -1. if m[-1] == 'D' else 1.; n = {s: '%s_%s' % (m, s) for s in SEGP}; fora = np.array([lado, 0, 0]); frente = np.array([0, -1., 0]); d = {}; tip, fixo = np.array(V0[m]), np.array(V0[m + '_fixo'])
        for k, s in enumerate(SEGP[1:]):
            B = beira(P, n[s], n[SEGP[k]]); c, e, L, _ = jt.laco(B); q, forca = jt.condilos(B, e); mao = J.get(m, {}).get('eixo', {}).get(s); d[s] = dict(harm=jt.uni(q[1] - q[0]), c=c, L=L, e=e, forca=forca)
            if mao: q = np.array(mao) / 1000
            d[s].update(p=q.mean(0), a=jt.uni(q[1] - q[0]), q=q)
        pega = (tip + fixo) / 2; p = lambda s: d[s]['p']
        d['mero']['a'] = sinal(d['mero']['a'], p('mero'), p('carpo'), fora); d['carpo']['a'] = sinal(d['carpo']['a'], p('carpo'), pega, p('carpo') - p('mero')); d['palma']['a'] = sinal(d['palma']['a'], p('palma'), pega, frente); d['dedo']['a'] = sinal(d['dedo']['a'], p('dedo'), tip, tip - fixo)
        raiz = np.array(J[m]['raiz']) / 1000; d['base'] = dict(p=raiz, L=0, forca=0); a1 = sinal(CIMA, raiz, p('mero'), frente); a2 = sinal(frente, raiz, p('mero'), CIMA)
        for k, s in enumerate(SEGP): S[n[s]] = dict(pai='corpo' if k == 0 else n[SEGP[k - 1]], pivo=d[s]['p'].round(6).tolist(), eixos=[a1.round(6).tolist(), a2.round(6).tolist()] if k == 0 else [d[s]['a'].round(6).tolist()], limites=[[-180, 180]] * (2 if k == 0 else 1))
        S[n['dedo']]['ponta'] = tip.round(6).tolist(); S[n['palma']]['pega'] = pega.round(6).tolist(); S[n['palma']]['ponta_fixa'] = fixo.round(6).tolist()
        T[m] = {s: dict(pivo=(d[s]['p'] * 1000).round(2).tolist(), eixo=np.round(d[s].get('a', a1), 4).tolist(), beira=np.round(d[s].get('harm', a1), 4).tolist(), volta=round(d[s]['L'] * 1000, 1), forca=round(d[s]['forca'] * 1000, 2)) for s in SEGP}
        T[m]['geral'] = dict(comprimentos=[round(float(np.linalg.norm(x - y)) * 1000, 2) for x, y in zip([d[s]['p'] for s in SEGP], [p('mero'), p('carpo'), p('palma'), p('dedo'), tip])], boca_mm=round(float(np.linalg.norm(tip - fixo)) * 1000, 2), abertura_graus=round(angulo(tip - p('dedo'), fixo - p('dedo')), 1))
    return dict(unidade='m', largura_carapaca=.08, pecas=S, poses={}), T


def compara(T):
    """esquerda contra direita (espelhada) e vizinha contra vizinha: osso dobrando no lugar errado aparece aqui"""
    r = []; esp = lambda v: np.array(v) * [-1, 1, 1]
    for b in ['pata_%%s%d' % i for i in (1, 2, 3, 4)] + ['pinca_%s']:
        if b % 'D' not in T or b % 'E' not in T: continue
        D, E = T[b % 'D'], T[b % 'E']
        for s in [k for k in D if k != 'geral']:
            g = angulo(esp(D[s]['eixo']), E[s]['eixo']); g = min(g, 180 - g); r.append('%-9s %-8s eixo E x D %5.1f graus | pivo E x D %5.1f mm | volta %5.1f %5.1f' % (b % '*', s, g, np.linalg.norm(esp(D[s]['pivo']) - E[s]['pivo']), D[s]['volta'], E[s]['volta']))
        r.append('%-9s comprimentos D %s  E %s' % (b % '*', D['geral']['comprimentos'], E['geral']['comprimentos']))
    return r


if __name__ == '__main__':
    P = le(sys.argv[1]); J = json.load(open(AQUI + '/juntas.json')); base = np.load(os.environ['PH'] + '/corpo_base_v0.npz')['V']; J['_pontas'] = {m: base[J[m]['ponta']].astype(float) for m in J if isinstance(J[m], dict) and 'ponta' in J[m]}; J['_pontas'].update({m + '_fixo': base[J[m]['fixo']].astype(float) for m in J if isinstance(J[m], dict) and 'fixo' in J[m]})
    E, T = monta(P, J); json.dump(E, open(sys.argv[2], 'w'), indent=1)
    for m in T: print(m, json.dumps(T[m])) if isinstance(T[m], list) else [print('%-8s %-8s' % (m, s), json.dumps(T[m][s])) for s in T[m]]
    print('\n'.join(compara(T)))
