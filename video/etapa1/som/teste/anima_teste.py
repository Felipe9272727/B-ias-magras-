# anima_teste.py <saida.npz>: movimento INVENTADO, so para testar o som no formato do contrato ate o bloco ANDAR publicar o dele.
# Numeros do estudo do caranguejo real: passo de 0,8 casco, cada pata no seu tempo, ~0,72 do ciclo no chao, corpo aos arrancos, parada seca.
import sys, numpy as np
Q, DUR, L, rng = 30, 20., .08, np.random.default_rng(3); N = int(Q * DUR); T = np.arange(N) / Q
FASE = {'E1': .77, 'E2': .055, 'E3': .465, 'E4': .81, 'D1': .135, 'D2': .59, 'D3': 0., 'D4': .435}      # tabela 2.3 do estudo; D vai na frente
Y = {'1': -.034, '2': -.012, '3': .012, '4': .034}; AB = {'1': .088, '2': .118, '3': .122, '4': .094}
PARA, X0, X1 = 7., .46, .075

def onda(t, per, amp): return sum(a * np.sin(2 * np.pi * t / p + rng.uniform(0, 6.28)) for p, a in zip(per, amp))
t = np.linspace(0, DUR, int(DUR * 1000) + 1)                                                                # relogio fino, 1 ms
v = np.clip(1 + onda(t, (.83, 1.9, 3.1), (.28, .3, .25)), .3, None) * np.clip(t / .3, 0, 1) * np.clip((PARA - t) / .08, 0, 1)      # arrancos sem compasso fixo
x = X0 + (X1 - X0) * np.cumsum(v) / v.sum(); fi = (X0 - x) / (.8 * L)                                       # fi = ciclos andados
ponta = np.zeros((N, 8, 3)); apoio = np.zeros((N, 8), bool)
for i, (n, f) in enumerate(FASE.items()):
    lado = 1 if n[0] == 'E' else -1; dx, y, du = lado * AB[n[1]], Y[n[1]], .72 + rng.uniform(-.04, .04); ph = np.maximum.accumulate(fi + f + onda(t, (1.3, 2.7, 4.3), (.03, .05, .05))); m = np.floor(ph); u = ph - m      # a pata adianta e atrasa sozinha
    casa = lambda c: X0 - .8 * L * (c - f) + dx - du * .8 * L / 2                                            # onde a pata planta no ciclo c
    px = np.where(u < du, casa(m), casa(m) + (casa(m + 1) - casa(m)) * np.clip((u - du) / (1 - du), 0, 1)); pz = np.where(u < du, 0, .014 * np.sin(np.pi * np.clip((u - du) / (1 - du), 0, 1))); no = u < du
    k = int(PARA * 1000)
    if not no[k]:                                                                                            # parou com a pata no ar: ela desce sozinha, cada uma no seu tempo
        d = int(rng.uniform(.08, .26) * 1000); r = np.clip((np.arange(len(t)) - k) / d, 0, 1); a = np.arange(len(t)) >= k; pz = np.where(a, pz[k] * (1 - r ** 1.6), pz); px = np.where(a, px[k], px); no = np.where(a, r >= 1, no)
    else: a = np.arange(len(t)) >= k; pz = np.where(a, 0, pz); px = np.where(a, px[k], px); no = no | a
    if n in ('D1', 'D2'):                                                                                    # 15 a 18,2 s: duas patas puxam areia; a ultima assenta
        for a, b in ([(15.15, 15.75), (16.75, 17.3), (17.85, 18.2)] if n == 'D1' else [(15.95, 16.5)]):
            A, B = int(a * 1000), int(b * 1000); r = np.linspace(0, 1, B - A); pz[A:B] = .016 * np.sin(np.pi * r) ** .7; px[A:B] += .03 * np.sin(np.pi * r); no[A:B] = False
    g = np.clip((T * 1000).astype(int), 0, len(t) - 1); ponta[:, i] = np.stack([px[g], np.full(N, y), pz[g]], 1); apoio[:, i] = no[g]
def rampa(a, b): return np.clip((T - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((T - a) / (b - a), 0, 1))
pecas = ['corpo', 'pinca_E_palma', 'pinca_E_dedo', 'provisao']; M = np.tile(np.eye(4), (N, 4, 1, 1)); bx = np.interp(T, t, x); quique = .0016 * np.abs(np.sin(2 * np.pi * np.interp(T, t, fi)))
M[:, 0, 0, 3] = bx; M[:, 0, 2, 3] = .035 + quique; baixa = rampa(10.4, 12.) * (1 - rampa(12.9, 13.7)); mao = np.stack([bx - .02 - .05 * baixa, np.full(N, -.05), .03 + quique - .027 * baixa], 1)
M[:, 1, :3, 3] = M[:, 2, :3, 3] = mao; an = np.radians(24 * rampa(12.25, 12.6) * (1 - rampa(13.9, 14.1))); M[:, 2, 0, 0] = M[:, 2, 2, 2] = np.cos(an); M[:, 2, 0, 2] = np.sin(an); M[:, 2, 2, 0] = -np.sin(an)
M[:, 3, :3, 3] = np.where((T < 12)[:, None], mao, mao[int(12 * Q)])
np.savez_compressed(sys.argv[1], qps=Q, pecas=np.array(pecas), mundo=M.astype(np.float32), ponta=ponta.astype(np.float32), apoio=apoio)
s = np.sort(np.nonzero(apoio[1:] & ~apoio[:-1])[0]) / Q; s = s[s < 7.4]; print('quadros', N, 'pousos', len(s), 'por segundo', round(len(s) / 7, 1), 'maior silencio', round(float(np.diff(s).max()), 2), 's; no chao em media', round(float(apoio[30:200].sum(1).mean()), 2), 'x final', round(float(bx[-1]), 3))
