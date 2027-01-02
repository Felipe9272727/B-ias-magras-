"""depois.py trecho [trecho...]  (so Python, sem numpy) -- acerta o json do rastreio com as marcas feitas a mao

1. Quadro marcado a mao em que o rastreio perdeu o ponto: entra a marca (conf 0,70; com '?' 0,35). Nada e inventado: a marca foi lida na imagem.
   Quadro marcado em que o rastreio caiu longe da marca certa (mais de 5% do casco): vale a marca.
2. Ponto marcado '-' (a imagem nao mostra) em TODOS os quadros: fica sem ponto.
3. Osso mais comprido que 1,3 vez o maior marcado a mao, ou ponta sem garra por perto: o ponto menos seguro sai.
   Canto de tras do casco e ponta do olho que fogem do lugar esperado em relacao a frente: saem.
4. apoio refeito no plano da areia (homografia), pela ponta e, onde ela falta, pela garra:
   '#' parado na areia   '.' andando   '?' nao da para saber
   Falha curta (ate 0,28 s) entre dois pontos no MESMO lugar da areia conta como pe parado; no lugar diferente conta como pe no ar.
"""
import json, math, sys, os
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import marcas as K


def leva(H, p):
    x, y = p
    w = H[2][0] * x + H[2][1] * y + H[2][2]
    return (H[0][0] * x + H[0][1] * y + H[0][2]) / w, (H[1][0] * x + H[1][1] * y + H[1][2]) / w


def um(trecho, arq):
    J = json.load(open(arq))
    cab, MK = K.le(trecho)
    t0, fps, L = J['t0'], J['fps'], J['largura_casco_px']
    n = len(next(iter(J['pontos'].values())))
    postos = trocados = fora = 0
    for q, m in MK.items():
        P = J['pontos'].get(q)
        if P is None or not m:
            continue
        if all(v is None for v in m.values()):
            J['pontos'][q] = [[None, None, 0, 0.0]] * n
            continue
        ruim = {}
        for t, v in sorted(m.items()):
            k = round((t - t0) * fps)
            if v is None or not 0 <= k < n:
                continue
            ruim[k] = False
            certo = v[2] >= 0.99
            a = P[k]
            if a[0] is None:
                P[k] = [v[0], v[1], 1, 0.70 if certo else 0.35]
                postos += 1
            elif not certo and math.hypot(a[0] - v[0], a[1] - v[1]) > 0.10 * L:
                P[k] = [v[0], v[1], 1, 0.35]
                trocados += 1
            elif certo and math.hypot(a[0] - v[0], a[1] - v[1]) > 0.05 * L:
                P[k] = [v[0], v[1], 1, 0.70]
                trocados += 1
                ruim[k] = math.hypot(a[0] - v[0], a[1] - v[1]) > 0.08 * L
        # se na marca o rastreio estava em outro lugar, os quadros vizinhos dele tambem nao valem
        ks = sorted(ruim)
        for k in range(n):
            if k in ruim or not ks or P[k][0] is None:
                continue
            perto = min(ks, key=lambda i: abs(i - k))
            outro = [i for i in ks if (i - k) * (perto - k) < 0]
            if ruim[perto] or (outro and ruim[min(outro, key=lambda i: abs(i - k))] and len(outro) and abs(min(outro, key=lambda i: abs(i - k)) - k) <= 2):
                P[k] = [None, None, 0, 0.0]
                fora += 1
    # osso comprido demais: o rastreio agarrou a areia onde o pe ainda vai pisar (ou de onde ja saiu)
    NP = ('anca', 'joelho', 'tornozelo', 'garra', 'ponta')
    mao = lambda q, k: any(v is not None and round((t - t0) * fps) == k for t, v in MK[q].items())
    for p in J['apoio']:
        for a, b in zip(NP[:-1], NP[1:]):
            A, B = f'{p}_{a}', f'{p}_{b}'
            m = [math.hypot(MK[A][t][0] - MK[B][t][0], MK[A][t][1] - MK[B][t][1]) for t in MK[A] if MK[A][t] and MK[B].get(t)]
            if not m:
                continue
            for k in range(n):
                x, y = J['pontos'][A][k], J['pontos'][B][k]
                if x[0] is None or y[0] is None or math.hypot(x[0] - y[0], x[1] - y[1]) <= 1.3 * max(m):
                    continue
                for q, v in sorted(((A, x), (B, y)), key=lambda g: g[1][3] - 0.01 * (g[0] == A)):
                    if not mao(q, k):
                        J['pontos'][q][k] = [None, None, 0, 0.0]
                        fora += 1
                        break
        # ponta solta: sem garra no quadro nem a ate 2 quadros, ninguem garante que e a unha
        G, P = J['pontos'][f'{p}_garra'], J['pontos'][f'{p}_ponta']
        tem = [g[0] is not None for g in G]
        for k in range(n):
            if P[k][0] is not None and not mao(f'{p}_ponta', k) and not any(tem[max(0, k - 2):k + 3]):
                P[k] = [None, None, 0, 0.0]
                fora += 1
    for lado in 'ED':
        A, B = f'olho_{lado}_base', f'olho_{lado}_ponta'
        m = [math.hypot(MK[A][t][0] - MK[B][t][0], MK[A][t][1] - MK[B][t][1]) for t in MK[A] if MK[A][t] and MK[B].get(t)]
        for k in range(n):
            x, y = J['pontos'][A][k], J['pontos'][B][k]
            if m and x[0] is not None and y[0] is not None and not mao(B, k) and not 0.75 * min(m) <= math.hypot(x[0] - y[0], x[1] - y[1]) <= 1.25 * max(m):
                J['pontos'][B][k] = [None, None, 0, 0.0]
                fora += 1
    # cantos de tras e ponta do olho: o lugar deles em relacao ao canto da frente (ou a base do olho) muda devagar; longe disso o rastreio pegou a areia
    for B, A in (('casco_te', 'casco_fe'), ('casco_td', 'casco_fd'), ('olho_E_ponta', 'olho_E_base'), ('olho_D_ponta', 'olho_D_base')):
        PA, PB = J['pontos'][A], J['pontos'][B]
        ks = [k for k in range(n) if mao(B, k) and PA[k][0] is not None and PB[k][0] is not None]
        if len(ks) < 2:
            continue
        for k in range(n):
            if k in ks or mao(B, k) or PB[k][0] is None or PA[k][0] is None:
                continue
            i, j = max([q for q in ks if q < k] or ks[:1]), min([q for q in ks if q > k] or ks[-1:])
            g = 0 if i == j else (k - i) / (j - i)
            e = [(PB[i][c] - PA[i][c]) * (1 - g) + (PB[j][c] - PA[j][c]) * g for c in (0, 1)]
            if math.hypot(PB[k][0] - PA[k][0] - e[0], PB[k][1] - PA[k][1] - e[1]) > 0.06 * L:
                PB[k] = [None, None, 0, 0.0]
                fora += 1
    # dedo da pinca: comprimento muito fora do normal do proprio trecho = rastreio na areia
    for lado in 'ED':
        for d in ('ponta_fixa', 'ponta_movel'):
            A, B = f'pinca_{lado}_base_dedo', f'pinca_{lado}_{d}'
            c = {k: math.hypot(J['pontos'][A][k][0] - J['pontos'][B][k][0], J['pontos'][A][k][1] - J['pontos'][B][k][1]) for k in range(n) if J['pontos'][A][k][0] is not None and J['pontos'][B][k][0] is not None}
            if not c:
                continue
            m = sorted(c.values())[len(c) // 2]
            for k, v in c.items():
                if not 0.75 * m <= v <= 1.3 * m and J['pontos'][B][k][3] < 0.6 and not mao(B, k):
                    J['pontos'][B][k] = [None, None, 0, 0.0]
                    fora += 1
    J['pontos_tirados'] = fora
    HH = J['homografia']
    for p in J['apoio']:
        T = {}
        for parte in ('ponta', 'garra'):
            P = J['pontos'][f'{p}_{parte}']
            T[parte] = [leva(HH[k], P[k][:2]) if P[k][0] is not None else None for k in range(n)]
        s = ['?'] * n
        d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]) / L
        for parte, lim in (('ponta', 0.55), ('garra', 0.45)):
            G = T[parte]
            for k in range(n):
                if s[k] != '?' or G[k] is None:
                    continue
                v = [d(G[i], G[j]) * fps / (j - i) for i, j in ((k - 1, k), (k, k + 1), (k - 1, k + 1)) if 0 <= i and j < n and G[i] and G[j]]
                if v:
                    s[k] = '#' if min(v[-1], sum(v) / len(v)) < lim else '.'
        for k in range(1, n - 1):
            if s[k] != '?' and s[k - 1] == s[k + 1] != '?' and s[k] != s[k - 1]:
                s[k] = s[k - 1]
        for k, v in ((0, 1), (n - 1, n - 2)):
            if s[v] == '#' and s[k] == '.':
                s[k] = '?'
        for parte in ('ponta', 'garra'):
            G = T[parte]
            k = 0
            while k < n:
                if G[k] is None:
                    k += 1
                    continue
                j = k + 1
                while j < n and G[j] is None:
                    j += 1
                if j < n and 1 < j - k <= 7:
                    e = d(G[k], G[j])
                    c = '#' if e < 0.07 else '.' if e > 0.25 else None
                    for i in range(k + 1, j):
                        if c and s[i] == '?':
                            s[i] = c
                k = j
        J['apoio'][p] = ''.join(s)
    J['marcas_postas'], J['marcas_que_corrigiram'] = postos, trocados
    json.dump(J, open(arq, 'w'), separators=(',', ':'), ensure_ascii=False)
    print(f'{trecho}: {postos} pontos da mao onde o rastreio falhou, {trocados} corrigidos pela mao, {fora} tirados (rastreio em outro lugar)')
    for p, s in J['apoio'].items():
        print(f'  {p} {s}')
    tot = ''.join(J['apoio'].values())
    print(f'  apoio decidido em {100 * (1 - tot.count("?") / len(tot)):.0f}%')


if __name__ == '__main__':
    for a in sys.argv[1:]:
        um(a, f'{AQUI}/json/{a}.json')
