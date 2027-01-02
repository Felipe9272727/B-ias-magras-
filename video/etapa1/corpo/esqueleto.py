# esqueleto.py <pecas.npz> <saida.json>: eixos, pivo, limites e ponta de cada peca, tirados da beira de cada junta. So numpy.
# Contrato (mudanca de 02/01): coxa = giro em volta do "para cima" do mundo (igual nos dois lados); mero = elevacao (sobe o joelho) + torcao (em volta dele mesmo);
# carpo e dactilo = normal da pata, + ESTICA; propodo = para o lado, + leva a ponta para a FRENTE. Pinca: base = gira para a FRENTE e SOBE; mero = ABRE para fora e torcao;
# carpo = ESTICA; palma = leva a ponta para a FRENTE; dedo = ABRE
import sys, os, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
import junta as jt
from recorte import voltas_da_borda
SEGM = ['coxa', 'mero', 'carpo', 'propodo', 'dactilo']; SEGP = ['base', 'mero', 'carpo', 'palma', 'dedo']
ARFA = 22.   # vivo, a frente do bicho fica uns 20 a 25 graus mais alta que no escaneamento
CIMA = np.array([0, -np.sin(np.radians(ARFA)), np.cos(np.radians(ARFA))])          # o "para cima" do mundo, visto do corpo
ALTO = .0325
FAIXA = dict(coxa=(-65, 65), elevacao=(-15, 85), torcao=(-110, 110), joelho=(4, 115), propodo=(-18, 18), unha=(-18, 50))   # graus; joelho e unha = quanto dobram para dentro


def le(arq):
    z = np.load(arq, allow_pickle=False); P = {str(n): {c: z['%s_%s' % (c, n)] for c in 'VFUMR'} for n in z['nomes']}
    for c in z.files:
        if c.startswith('L_'): P[c[2:]]['L'] = z[c].astype(float)   # laco de peca que ja foi fechada
    return P


def chave(V): return np.ascontiguousarray(np.asarray(V, np.float32)).view('V12').ravel()


def beira(P, filha, mae):
    """laco da filha que encosta na mae, no sentido das faces da filha"""
    if 'L' in P[filha]: return P[filha]['L']
    k = set(chave(P[mae]['V']).tolist()); V = P[filha]['V']; b = [l for l in voltas_da_borda(P[filha]['F']) if np.mean([q in k for q in chave(V[l]).tolist()]) > .6]
    assert b, 'sem junta entre %s e %s' % (filha, mae); return V[max(b, key=lambda l: np.linalg.norm(np.ptp(V[l], axis=0)))].astype(float)


def corpo_no_mundo(alto=ALTO, arfa=ARFA):
    t = np.radians(-arfa); M = np.eye(4); M[1:3, 1:3] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]; M[2, 3] = alto; return M


def angulo(u, v): return float(np.degrees(np.arccos(np.clip(jt.uni(u) @ jt.uni(v), -1, 1))))


def giro_de(a, u, v):
    """graus, com sinal, que levam u para v em volta do eixo a"""
    u = u - (u @ a) * a; v = v - (v @ a) * a; return float(np.degrees(np.arctan2(np.cross(u, v) @ a, u @ v)))


def sinal(a, p, ponto, quer):
    """vira o eixo para o giro positivo levar 'ponto' para 'quer'"""
    return a if np.cross(a, ponto - p) @ quer > 0 else -a


def monta(P, J):
    """J = juntas.json (pontas e correcoes a mao em J[membro]['eixo'])"""
    S = {'corpo': dict(pai=None, pivo=[0, 0, 0], eixos=[], limites=[])}; T = {}; V0 = J['_pontas']; avisos = []
    def poe(n, pai, p, eixos, lim, **k): S[n] = dict(pai=pai, pivo=np.round(p, 6).tolist(), eixos=[np.round(jt.uni(a), 6).tolist() for a in eixos], limites=[[round(float(x), 1) for x in l] for l in lim], **k)
    def juntas(m, segs):
        d = {}
        for k, s in enumerate(segs):
            B = beira(P, '%s_%s' % (m, s), 'corpo' if k == 0 else '%s_%s' % (m, segs[k - 1])); c, e, L, _ = jt.laco(B); q, forca = jt.condilos(B, e); mao = J.get(m, {}).get('eixo', {}).get(s); harm = jt.uni(q[1] - q[0])
            if mao: q = np.array(mao) / 1000
            R = np.linalg.norm(B - c, axis=1); d[s] = dict(p=q.mean(0) if k else c, a=jt.uni(q[1] - q[0]), harm=harm, forca=forca, L=L, e=e, c=c, raio=(float(R.min()), float(R.max())), mao=bool(mao))
        return d
    for m in sorted({n.rsplit('_', 1)[0] for n in P if n.startswith('pata')}):
        n = {s: '%s_%s' % (m, s) for s in SEGM}; d = juntas(m, SEGM); pt = np.array(V0[m]); p = lambda s: d[s]['p']; pts = np.array([p('mero'), p('carpo'), p('propodo'), p('dactilo'), pt]); cen = pts.mean(0); nf = jt.uni(sum(np.cross(a - cen, b - cen) for a, b in zip(pts, pts[1:])))
        dm = jt.uni(p('carpo') - p('mero')); nf = nf if np.cross(nf, dm) @ CIMA > 0 else -nf; fora = {}
        def no_osso(a, s, antes):   # o eixo visto de dentro da pata (ao longo do osso, na normal, atravessado), com a direita espelhada: da para comparar mesmo com as patas em poses diferentes
            e = np.array([1. if m[5] == 'E' else -1., 1, 1]); q = pts * e; cq = q.mean(0); nn = jt.uni(sum(np.cross(x - cq, y - cq) for x, y in zip(q, q[1:]))); o = jt.uni((p(s) - p(antes)) * e); nn = jt.uni(nn - (nn @ o) * o); v = np.array([a * e @ o, a * e @ nn, a * e @ np.cross(nn, o)]); return v * np.sign(v[np.argmax(np.abs(v))])
        local = {}
        for s, antes in (('carpo', 'mero'), ('dactilo', 'propodo')):   # a dobradica de verdade fica no par de condilos; sem condilo claro, ou longe demais da normal da pata, vale a normal
            a = d[s]['a'] * np.sign(d[s]['a'] @ nf); fora[s] = angulo(a, nf); local[s] = no_osso(a, s, antes); k = 1. if d[s]['mao'] else float(np.clip((36 - fora[s]) / 8, 0, 1) * np.clip((d[s]['forca'] - 2e-4) / 2e-4, 0, 1)); d[s]['a'] = jt.uni(a * k + nf * (1 - k)); fora[s + '_usado'] = angulo(d[s]['a'], nf)
            if k < 1: avisos.append('%s %s: condilos a %.0f graus da normal (relevo %.2f mm), uso %.0f%% deles' % (m, s, fora[s], d[s]['forca'] * 1000, k * 100))
        a = d['propodo']['a']; eixo_p = jt.uni(p('dactilo') - p('propodo')); ideal = jt.uni(np.cross(nf, eixo_p)); fora['propodo'] = angulo(a * np.sign(a @ ideal), ideal); local['propodo'] = no_osso(a, 'propodo', 'carpo'); d['propodo']['a'] = sinal(ideal, p('propodo'), pt, np.array([0, -1., 0]))
        el = 90 - angulo(dm, CIMA); dobra = {'carpo': -giro_de(d['carpo']['a'], dm, p('propodo') - p('carpo')), 'dactilo': -giro_de(d['dactilo']['a'], p('dactilo') - p('propodo'), pt - p('dactilo'))}; f = FAIXA
        poe(n['coxa'], 'corpo', p('coxa'), [CIMA], [f['coxa']]); poe(n['mero'], n['coxa'], p('mero'), [np.cross(dm, CIMA), dm], [[x - el for x in f['elevacao']], f['torcao']])
        poe(n['carpo'], n['mero'], p('carpo'), [d['carpo']['a']], [[dobra['carpo'] - f['joelho'][1], dobra['carpo'] - f['joelho'][0]]]); poe(n['propodo'], n['carpo'], p('propodo'), [d['propodo']['a']], [f['propodo']])
        poe(n['dactilo'], n['propodo'], p('dactilo'), [d['dactilo']['a']], [[dobra['dactilo'] - f['unha'][1], dobra['dactilo'] - f['unha'][0]]], ponta=pt.round(6).tolist())
        T[m] = {s: dict(pivo=(d[s]['p'] * 1000).round(2).tolist(), eixo=np.array(S[n[s]]['eixos'][0]).round(4).tolist(), beira=d[s]['harm'].round(4).tolist(), volta=round(d[s]['L'] * 1000, 1), raio=[round(x * 1000, 1) for x in d[s]['raio']], forca=round(d[s]['forca'] * 1000, 2), da_normal=round(fora.get(s, 0), 1), no_osso=local[s].round(2).tolist() if s in local else None) for s in SEGM}
        T[m]['geral'] = dict(comprimentos=[round(float(np.linalg.norm(x - y)) * 1000, 2) for x, y in zip([p('coxa'), *pts[:4]], pts)], elevacao=round(el, 1), tomba=round(90 - angulo(nf, CIMA), 1), joelho=round(dobra['carpo'], 1), unha=round(dobra['dactilo'], 1), pulso=round(angulo(p('propodo') - p('carpo'), eixo_p), 1))
    for m in sorted({n.rsplit('_', 1)[0] for n in P if n.startswith('pinca')}):
        lado = -1. if m[-1] == 'D' else 1.; n = {s: '%s_%s' % (m, s) for s in SEGP}; fora = np.array([lado, 0, 0]); frente = np.array([0, -1., 0]); tip, fixo = np.array(V0[m]), np.array(V0[m + '_fixo'])
        d = juntas(m, SEGP[:1]) if False else {}; d.update({s: None for s in SEGP})
        for k, s in enumerate(SEGP[1:]):
            B = beira(P, n[s], n[SEGP[k]]); c, e, L, _ = jt.laco(B); q, forca = jt.condilos(B, e); mao = J.get(m, {}).get('eixo', {}).get(s); harm = jt.uni(q[1] - q[0])
            if mao: q = np.array(mao) / 1000
            R = np.linalg.norm(B - c, axis=1); d[s] = dict(p=q.mean(0), a=jt.uni(q[1] - q[0]), harm=harm, c=c, L=L, e=e, forca=forca, raio=(float(R.min()), float(R.max())))
        pega = (tip + fixo) / 2; p = lambda s: d[s]['p']
        d['mero']['a'] = sinal(d['mero']['a'], p('mero'), p('carpo'), fora); d['carpo']['a'] = sinal(d['carpo']['a'], p('carpo'), pega, p('carpo') - p('mero')); d['palma']['a'] = sinal(d['palma']['a'], p('palma'), pega, frente); d['dedo']['a'] = sinal(d['dedo']['a'], p('dedo'), tip, tip - fixo)
        raiz = np.array(J[m]['raiz']) / 1000; d['base'] = dict(p=raiz, L=0, forca=0, raio=(0, 0)); a1 = sinal(CIMA, raiz, p('mero'), frente); a2 = sinal(frente, raiz, p('mero'), CIMA)
        poe(n['base'], 'corpo', raiz, [a1, a2], [[-15, 75], [-20, 45]]); poe(n['mero'], n['base'], p('mero'), [d['mero']['a'], p('carpo') - p('mero')], [[-10, 80], [-40, 40]]); poe(n['carpo'], n['mero'], p('carpo'), [d['carpo']['a']], [[-60, 60]])
        poe(n['palma'], n['carpo'], p('palma'), [d['palma']['a']], [[-40, 40]], pega=pega.round(6).tolist(), ponta_fixa=fixo.round(6).tolist()); poe(n['dedo'], n['palma'], p('dedo'), [d['dedo']['a']], [[1 - angulo(tip - p('dedo'), fixo - p('dedo')), 28]], ponta=tip.round(6).tolist())
        T[m] = {s: dict(pivo=(d[s]['p'] * 1000).round(2).tolist(), eixo=np.round(d[s].get('a', a1), 4).tolist(), beira=np.round(d[s].get('harm', a1), 4).tolist(), volta=round(d[s]['L'] * 1000, 1), raio=[round(x * 1000, 1) for x in d[s]['raio']], forca=round(d[s]['forca'] * 1000, 2)) for s in SEGP}
        T[m]['geral'] = dict(comprimentos=[round(float(np.linalg.norm(x - y)) * 1000, 2) for x, y in zip([d[s]['p'] for s in SEGP], [p('mero'), p('carpo'), p('palma'), p('dedo'), tip])], boca_mm=round(float(np.linalg.norm(tip - fixo)) * 1000, 2), abertura_graus=round(angulo(tip - p('dedo'), fixo - p('dedo')), 1))
    if 'abdome' in P:   # dobradica de lado a lado, na linha de cima da parte que levanta
        l = beira(P, 'abdome', 'corpo'); c = jt.laco(l)[0]; y = l[l[:, 2] > -.002]; poe('abdome', 'corpo', [0, float(y[:, 1].mean()) if len(y) else .03, float(y[:, 2].mean()) if len(y) else -.001], [[1, 0, 0]], [[-25, 4]])
    for m in ('olho_D', 'olho_E'):
        if m in P: l = beira(P, m, 'corpo'); c = jt.laco(l)[0]; poe(m, 'corpo', c, [[1, 0, 0], [0, 1, 0]], [[-80, 40], [-60, 60]], ponta=np.round(V0[m], 6).tolist())
    T['avisos'] = avisos; return dict(unidade='m', largura_carapaca=.08, sinais=dict(coxa='+ gira em volta do para cima do mundo, regra da mao direita, igual nos dois lados', mero='1: + sobe o joelho; 2: torcao em volta do proprio mero', carpo='+ estica', dactilo='+ estica (para fora)', propodo='+ ponta para a frente', pinca_base='1: + para a frente; 2: + sobe', pinca_mero='1: + abre para fora; 2: torcao', pinca_carpo='+ estica', pinca_palma='+ ponta para a frente', pinca_dedo='+ abre'), pecas=S, poses={}), T


def compara(T):
    """esquerda contra direita (espelhada) e vizinha contra vizinha: osso dobrando no lugar errado aparece aqui"""
    r = list(T.get('avisos', [])); esp = lambda v: np.array(v) * [-1, 1, 1]
    for b in ['pata_%%s%d' % i for i in (1, 2, 3, 4)] + ['pinca_%s']:
        if b % 'D' not in T or b % 'E' not in T: continue
        D, E = T[b % 'D'], T[b % 'E']
        for s in [k for k in D if k != 'geral']:
            g = angulo(esp(D[s]['eixo']), E[s]['eixo']); g = min(g, 180 - g); h = angulo(esp(D[s]['beira']), E[s]['beira']); h = min(h, 180 - h); lo = D[s].get('no_osso'), E[s].get('no_osso'); w = angulo(*map(np.array, lo)) if lo[0] else -1
            r.append('%-9s %-8s eixo E x D %5.1f | cru da beira %5.1f, visto do osso %5.1f %s %s | pivo E x D %5.1f mm | volta D %5.1f E %5.1f | raio D %s E %s | relevo %.2f %.2f | da normal D %s E %s' % (b % '*', s, g, h, min(w, 180 - w), lo[0], lo[1], np.linalg.norm(esp(D[s]['pivo']) - E[s]['pivo']), D[s]['volta'], E[s]['volta'], D[s]['raio'], E[s]['raio'], D[s]['forca'], E[s]['forca'], D[s].get('da_normal'), E[s].get('da_normal')))
        r.append('%-9s D %s\n          E %s' % (b % '*', json.dumps(D['geral']), json.dumps(E['geral'])))
    return r


def pontas(J, base):
    """pontos de ponta de cada membro, em metros"""
    r = {m: base[J[m]['ponta']].astype(float) for m in J if isinstance(J[m], dict) and 'ponta' in J[m]}; r.update({m + '_fixo': base[J[m]['fixo']].astype(float) for m in J if isinstance(J[m], dict) and 'fixo' in J[m]}); return r


if __name__ == '__main__':
    P = le(sys.argv[1]); J = json.load(open(AQUI + '/juntas.json')); J['_pontas'] = pontas(J, np.load(os.environ['PH'] + '/corpo_base_v0.npz')['V']); E, T = monta(P, J); json.dump(E, open(sys.argv[2], 'w'), indent=1); json.dump(T, open(sys.argv[2].replace('.json', '_medidas.json'), 'w'), indent=1)
    for m in T: print(m, json.dumps(T[m])) if isinstance(T[m], list) else [print('%-8s %-8s' % (m, s), json.dumps(T[m][s])) for s in T[m]]
    print('\n'.join(compara(T)))
