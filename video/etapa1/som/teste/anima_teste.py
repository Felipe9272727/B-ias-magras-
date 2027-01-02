# anima_teste.py <saida.npz> <tempo.json>: movimento INVENTADO, so para testar o som no formato do contrato ate o bloco ANDAR publicar o dele. Os tempos saem do relogio da cena.
# Numeros do estudo do caranguejo real: passo de 0,8 casco, cada pata no seu tempo, ~0,72 do ciclo no chao, corpo aos arrancos.
import sys, json, numpy as np
R = json.load(open(sys.argv[2])); m = R['marcos']; f0, f1 = list(R['dentro_de_cada_puxada'].values())[:2]
Q, DUR, L, rng = 30, R['duracao'], .08, np.random.default_rng(3); N = int(Q * DUR); T = np.arange(N) / Q; PARA, FREIA = m['parado'], m['comeca_a_frear']
FASE = {'E1': .77, 'E2': .055, 'E3': .465, 'E4': .81, 'D1': .135, 'D2': .59, 'D3': 0., 'D4': .435}      # tabela 2.3 do estudo; D vai na frente
Y = {'1': -.034, '2': -.012, '3': .012, '4': .034}; AB = {'1': .088, '2': .118, '3': .122, '4': .094}; X0, X1, Y0 = .44, .015, .065


def onda(t, per, amp): return sum(a * np.sin(2 * np.pi * t / p + rng.uniform(0, 6.28)) for p, a in zip(per, amp))
def rampa(t, a, b): u = np.clip((t - a) / max(1e-6, b - a), 0, 1); return u * u * (3 - 2 * u)


t = np.linspace(0, DUR, int(DUR * 1000) + 1)                                                                # relogio fino, 1 ms
v = np.clip(1 + onda(t, (.83, 1.9, 3.1), (.28, .3, .25)), .3, None) * np.clip(t / .3, 0, 1) * np.clip((PARA - t) / (PARA - FREIA), 0, 1) ** .7      # arrancos sem compasso fixo, freada no fim
x = X0 + (X1 - X0) * np.cumsum(v) / v.sum(); fi = (X0 - x) / (.8 * L)                                       # fi = ciclos andados
ponta = np.zeros((N, 8, 3)); apoio = np.zeros((N, 8), bool); g = np.clip((T * 1000).astype(int), 0, len(t) - 1)
for i, (n, f) in enumerate(FASE.items()):
    lado = 1 if n[0] == 'E' else -1; dx, y, du = lado * AB[n[1]], Y[n[1]] + Y0, .72 + rng.uniform(-.04, .04); ph = np.maximum.accumulate(fi + f + onda(t, (1.3, 2.7, 4.3), (.03, .05, .05))); c = np.floor(ph); u = ph - c      # a pata adianta e atrasa sozinha
    casa = lambda c: X0 - .8 * L * (c - f) + dx - du * .8 * L / 2                                            # onde a pata planta no ciclo c
    ar = np.clip((u - du) / (1 - du), 0, 1); px = np.where(u < du, casa(c), casa(c) + (casa(c + 1) - casa(c)) * ar); pz = np.where(u < du, 0, .014 * np.sin(np.pi * ar)); py = np.full(len(t), y); no = u < du
    k = int(PARA * 1000); a = np.arange(len(t)) >= k
    if not no[k]: d = int(rng.uniform(.08, .26) * 1000); r = np.clip((np.arange(len(t)) - k) / d, 0, 1); pz = np.where(a, pz[k] * (1 - r ** 1.6), pz); no = np.where(a, r >= 1, no)      # parou com a pata no ar: ela desce sozinha
    else: pz = np.where(a, 0, pz); no = no | a
    px = np.where(a, px[k], px); p0, p1 = m['muda_de_postura']; s0, s1 = m['pata_assenta']
    for q, b, e, quem in ((1, p0 + .05, p0 + .30, 'E2'), (2, p0 + .42, p0 + .63, 'D3'), (3, p0 + .71, p0 + .97, 'D2'), (4, s0 - .36, s0, 'D1'), (5, s1 - .02, s1 + .05, 'D1')):      # acerta a postura; no fim, uma pata vai ao meio, assenta e volta
        if quem == n:
            B, E = int(b * 1000), int(e * 1000); r = np.linspace(0, 1, E - B); alvo = (-.006, -.004) if q == 4 else (px[0 * B + int((s0 - .5) * 1000)], y) if q == 5 else (px[B] + .007, py[B] - .003)
            pz[B:E] = .012 * np.sin(np.pi * r) ** .7; no[B:E] = False; px[B:E] = px[B] + (alvo[0] - px[B]) * r; py[B:E] = py[B] + (alvo[1] - py[B]) * r; px[E:], py[E:] = alvo
    ponta[:, i] = np.stack([px[g], py[g], pz[g]], 1); apoio[:, i] = no[g]
pecas = ['corpo', 'pinca_E_palma', 'pinca_E_dedo', 'pinca_D_palma', 'pinca_D_dedo', 'provisao']; M = np.tile(np.eye(4), (N, 6, 1, 1)); bx = x[g]; quique = .0016 * np.abs(np.sin(2 * np.pi * fi[g]))
M[:, 0, 0, 3], M[:, 0, 1, 3], M[:, 0, 2, 3] = bx, Y0, .035 + quique
for l, sg in (('E', 1), ('D', -1)):
    a = pecas.index(f'pinca_{l}_palma'); mao = np.stack([bx + sg * .018, np.full(N, Y0 - .05), .03 + quique], 1); W = np.zeros(N)
    if l == 'E': b = rampa(T, *m['pinca_desce']) * (1 - rampa(T, *m['pinca_sai'])); mao = mao * (1 - b[:, None]) + np.array([0, 0, .006]) * b[:, None]; W = 26 * rampa(T, *m['dedo_abre']) * (1 - rampa(T, m['pinca_sai'][1], m['pinca_sai'][1] + .3))
    for q, p, e in m['puxadas'] + m['alisa']:                                                                # a pinca vai por cima, entra na areia, arrasta, solta
        if q[-1] == l: i0 = p + f0 * (e - p); i1 = i0 + f1 * (e - p); z = np.clip((T - i0) / (i1 - i0), 0, 1); d = np.stack([sg * (.066 - .054 * z), np.full(N, 0.), np.full(N, .001)], 1); w = (rampa(T, p, i0) * (1 - rampa(T, i1, e)))[:, None]; mao = mao * (1 - w) + d * w
    M[:, a, :3, 3] = M[:, a + 1, :3, 3] = mao; an = np.radians(W); M[:, a + 1, 0, 0] = M[:, a + 1, 2, 2] = np.cos(an); M[:, a + 1, 0, 2] = np.sin(an); M[:, a + 1, 2, 0] = -np.sin(an)
k = int(m['trouxa_encosta'] * Q); M[:, 5, :3, 3] = np.where((T < m['trouxa_encosta'])[:, None], M[:, 1, :3, 3], M[k, 1, :3, 3])
np.savez_compressed(sys.argv[1], qps=Q, pecas=np.array(pecas), mundo=M.astype(np.float32), ponta=ponta.astype(np.float32), apoio=apoio)
s = np.sort(np.nonzero(apoio[1:] & ~apoio[:-1])[0]) / Q; s = s[s < PARA + .4]; print('quadros', N, 'pousos andando', len(s), 'por segundo', round(len(s) / PARA, 1), 'maior silencio', round(float(np.diff(s).max()), 2), 's; no chao em media', round(float(apoio[30:180].sum(1).mean()), 2), 'x final', round(float(bx[-1]), 3))
