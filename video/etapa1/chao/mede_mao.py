"""Confere a mão do bicho nas três puxadas e nas três alisadas antes de simular a areia. Só precisa de numpy; roda em menos de um minuto.

    python3 video/etapa1/chao/mede_mao.py andar_cenaA_vXX.npz          # a mão do arquivo
    python3 video/etapa1/chao/mede_mao.py ideal                        # a pá ideal, que serve de régua

Mede só os instantes em que a pá ideal está dentro da areia. Uma linha por instante:
  fundo    o ponto mais baixo da mão contra o chão sem monte e sem cova (chao.sem_cova), em mm; entre parênteses, o da pá ideal
  lado     distância do CENTRO da parte baixa da mão (até 1 mm acima do ponto mais fundo ou do chão) até o caminho, em mm. A mão tem uns 3 cm de largura: é o centro que tem de ficar perto, não cada ponto
  atraso   quanto esse centro está atrás (+) ou à frente (-) do ponto pedido naquela hora, em mm
  face     quanto da faixa de 3 cm da pá ideal a mão fecha rente ao chão (até 3 mm de altura), em %. É isso que empurra a areia
Limites aferidos com a pá ideal, que passa em tudo. É uma triagem: quem decide é a simulação, porque uma puxada também leva a areia que a anterior deixou.
"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, puxa

LIMITE = dict(puxa=dict(lado=5., atraso=10., face=70., fundo=(-4.5, -1.)), alisa=dict(lado=8., atraso=15., face=70., fundo=(-2., .3)))


def casca(K):
    """pontos da metade de baixo das formas que têm raio"""
    K = K[K[:, 6] > 0]; s = np.linspace(0, 1, 9)[None, :, None]; P = K[:, None, :3] * (1 - s) + K[:, None, 3:6] * s; r = K[:, None, 6] * (1 - s[..., 0]) + K[:, None, 7] * s[..., 0]; Q = [P + np.stack([0 * r, 0 * r, -r], -1)]
    for c in (.5, .85, 1.):
        for g in np.arange(8) * np.pi / 4: Q.append(P + np.stack([r * c * np.cos(g), r * c * np.sin(g), -r * np.sqrt(1 - c * c)], -1))
    return np.concatenate([q.reshape(-1, 3) for q in Q])


def linha(c):
    a, b = np.array(c['de']), np.array(c['ate']); n = np.array([a[1] - b[1], b[0] - a[0]]) * c['curva']; u = np.linspace(0, 1, 200)[:, None]; return a + (b - a) * u + n * 4 * u * (1 - u)


def mede(K, g, L):
    P = casca(K); P = P[P[:, 2] < max(.012, P[:, 2].min() + .002)]; h = (P[:, 2] - chao.sem_cova(P[:, 0], P[:, 1])) * 1e3; d = g['rumo'] / np.linalg.norm(g['rumo']); toca = h < max(0., h.min()) + 1.; i = np.hypot(*(L - g['ponta'][:2]).T).argmin(); e = L[min(i + 1, 199)] - L[max(i - 1, 0)]; e = e / np.linalg.norm(e); n = np.array([-e[1], e[0]])
    baixo = P[h < 3.][:, :2] - L[i]; perto = baixo[np.abs(baixo @ e) < .030] @ n * 1e3 if len(baixo) else np.zeros(0); faixa = np.histogram(perto, np.arange(-15, 15.1, 2.5))[0] > 0; r = dict(fundo=float(h.min()), face=100. * faixa.mean())
    cel = np.unique(np.round(P[toca, :2] / .001).astype(int), axis=0) * .001; m = (cel.min(0) + cel.max(0)) / 2; j = np.hypot(*(L - m).T).argmin(); r.update(lado=float(np.hypot(*(L[j] - m)) * 1e3), atraso=float((i - j) / 199 * np.hypot(*np.diff(L, axis=0).T).sum() * 1e3))
    return r


if __name__ == '__main__':
    chao.usa('A'); ideal = sys.argv[1] == 'ideal'; passou = True
    if not ideal: puxa.usa_andar(np.load(sys.argv[1], allow_pickle=False), maos=True)
    for k, (q, t0, t1, c, modo) in enumerate(puxa.puxadas()):
        L, ruim, tot = linha(c), 0, 0; print(f'\n{modo} {k % 3 + 1}  {q}  {t0:.2f} a {t1:.2f} s')
        for t in np.linspace(t0, t1, 25):
            g = puxa.gesto(q, t); p = mede(puxa.pa(g), g, L)
            if p['fundo'] > (-1.2 if modo == 'puxa' else 0.) or g['fase'] != 'arrasta': continue
            m = p if ideal else mede(puxa.mao(q[-1], t), g, L); tot += 1; erro = []; l = LIMITE[modo]
            if m['lado'] > l['lado']: erro.append('longe do caminho')
            if abs(m['atraso']) > l['atraso']: erro.append('atrasada' if m['atraso'] > 0 else 'adiantada')
            if m['face'] < l['face']: erro.append('face estreita')
            if m['fundo'] < l['fundo'][0]: erro.append('fundo demais')
            if m['fundo'] > l['fundo'][1]: erro.append('raso demais')
            ruim += bool(erro); print(f"  {t:6.2f}  fundo {m['fundo']:5.1f} ({p['fundo']:4.1f})  lado {m['lado']:4.0f}  atraso {m['atraso']:4.0f}  face {m['face']:3.0f}%  {', '.join(erro)}")
        print(f'  -> {tot - ruim} de {tot} instantes bons'); passou &= ruim == 0
    print('\nPASSA' if passou else '\nNAO PASSA')
