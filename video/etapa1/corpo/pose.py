# pose.py <esqueleto.json>: acha os angulos de cada pose pelos alvos (onde a ponta pisa, para que lado o joelho pende, onde fica a pinca). So numpy.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import krav


def corpo(p):
    """4x4 do corpo no mundo: alto = centro do casco (m), arfa = frente erguida, rola, gira (graus)"""
    M = np.eye(4); M[:3, :3] = krav.gira((0, 0, 1), p.get('gira', 0)) @ krav.gira((0, 1, 0), p.get('rola', 0)) @ krav.gira((1, 0, 0), -p.get('arfa', 22.)); M[:3, 3] = [p.get('x', 0), p.get('y', 0), p.get('alto', .0325)]; return M


def melhor(f, n, D, lo, hi, semente=5):
    """varias partidas: a pose zero e a do bicho encolhido, e dela a conta pode cair no joelho virado"""
    rg = np.random.default_rng(semente); R = []
    for k in range(n): R.append(f(None if k == 0 else rg.uniform(lo, hi) * .85))
    return min(R, key=lambda r: r[2])


def pata(esq, M, q, alvo, pende, inicio=None, n=14):
    nomes = ['pata_%s_%s' % (q, s) for s in krav.SEGMENTOS]; L = np.array([l for m in nomes for l in esq['pecas'][m]['limites']], float); mg = 6.
    def f(ini):
        a, e = krav.ik_pata(esq, q, M, alvo, inicio=np.zeros(len(L)) if ini is None else ini, preferida={}, em_pe=pende); g = krav.junta_graus(esq, nomes, a); kn, to = krav.joelho_em_pe(esq, q, M, alvo, pende); W = krav.mundo(esq, a, M); j = krav.leva_ponto(W[nomes[1]], esq['pecas'][nomes[2]]['pivo'])
        nota = max(0, e - 2e-4) * 3e4 + np.linalg.norm(j - kn) * 1e3 + (np.maximum(0, g - L[:, 1] + mg) + np.maximum(0, L[:, 0] + mg - g)).sum() / mg * 1.5 + 8e-5 * (g ** 2).sum(); return a, dict(erro_mm=round(e * 1000, 2), joelho_mm=(j * 1000).round(1).tolist(), fora_mm=round(float(np.linalg.norm(j - kn)) * 1000, 1)), nota
    return melhor(f, n, len(L), L[:, 0], L[:, 1])


def pinca(esq, M, lado, alvo, rumo, abre, n=30, ponto=None, cotovelo=None, **op):
    nomes = ['pinca_%s_%s' % (lado, s) for s in krav.SEG_PINCA[:-1]]; L = np.array([l for m in nomes for l in esq['pecas'][m]['limites']], float); mg = 6.
    def f(ini):
        a, e = krav.ik_pinca(esq, lado, M, alvo, rumo, abre, ponto, np.zeros(len(L)) if ini is None else ini, {}, cotovelo, **op); g = krav.junta_graus(esq, nomes, a); W = krav.mundo(esq, a, M); pal = esq['pecas'][nomes[-1]]; u = W[nomes[-1]][:3, :3] @ np.subtract(pal['pega'], pal['pivo']); u /= np.linalg.norm(u); r = np.array(rumo, float); r /= np.linalg.norm(r); des = float(np.degrees(np.arccos(np.clip(u @ r, -1, 1)))); cot = krav.leva_ponto(W[nomes[1]], esq['pecas'][nomes[2]]['pivo'])
        nota = max(0, e - 2e-4) * 3e4 + des * .12 + (0 if cotovelo is None else np.linalg.norm(cot - cotovelo) * 350) + (np.maximum(0, g - L[:, 1] + mg) + np.maximum(0, L[:, 0] + mg - g)).sum() / mg * 1.5 + 2e-4 * (g ** 2).sum(); return a, dict(erro_mm=round(e * 1000, 2), desvio_graus=round(des, 1), cotovelo_mm=(cot * 1000).round(1).tolist()), nota
    return melhor(f, n, len(L), L[:, 0], L[:, 1])


def calcula(esq, alvos):
    """{pose: {corpo, patas: {1: [fora, tras, pende]}, pincas: {E: {pos, rumo, abre}}, outros: {peca: graus}}} -> ({pose: {peca: graus}}, relatorio)"""
    R, rel = {}, {}
    for nome, p in alvos.items():
        M = corpo(p['corpo']); a = {}; r = {}; inv = lambda X: X
        for q in krav.PATAS:
            if 'pata_%s_coxa' % q not in esq['pecas']: continue
            t = (p.get('patas') or {}).get(q) or (p.get('patas') or {}).get(q[1]); sg = 1. if q[0] == 'E' else -1.; x = pata(esq, M, q, [sg * t[0], t[1], t[3] if len(t) > 3 else 0.], t[2]); a.update(x[0]); r[q] = dict(x[1], graus={k.split('_')[-1]: [round(v, 1) for v in g] for k, g in x[0].items()})
        for l in 'ED':
            if 'pinca_%s_base' % l not in esq['pecas']: continue
            t = (p.get('pincas') or {}).get(l) or (p.get('pincas') or {}).get('*')
            if not t: continue
            sg = 1. if l == 'E' else -1.; x = pinca(esq, M, l, np.array(t['pos']) * [sg, 1, 1], np.array(t['rumo']) * [sg, 1, 1], t['abre'], cotovelo=None if 'cotovelo' not in t else np.array(t['cotovelo']) * [sg, 1, 1]); a.update(x[0]); r['pinca_' + l] = dict(x[1], graus={k.split('_')[-1]: [round(v, 1) for v in g] for k, g in x[0].items()})
        for n, g in (p.get('outros') or {}).items():
            if n in esq['pecas']: a[n] = g
        R[nome] = {k: [round(float(v), 2) for v in g] for k, g in a.items()}; rel[nome] = r
    return R, rel


if __name__ == '__main__':
    e = krav.le_esqueleto(sys.argv[1]); al = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/ajustes.json'))['alvos']; P, rel = calcula(e, al)
    for n in rel:
        for q in rel[n]: print(n, q, json.dumps(rel[n][q]))
    e['poses'] = P; e['corpo_na_pose'] = {n: al[n]['corpo'] for n in al}; e.pop('ordem'); json.dump(e, open(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], 'w'), indent=1)
