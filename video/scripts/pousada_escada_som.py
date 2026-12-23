# som do teste da escada: chuva abafada, cada pisada na madeira, lareira e musica. Usa as ferramentas do pousada_som.py
# uso: python3 pousada_escada_som.py eventos.json <sfx> <musica> saida.wav
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pousada_som.py')).read()
def trecho(a, b=None): i = src.index(a); return src[i:src.index(b, i) if b else None]
exec(src[:src.index('# chuva:')]); exec(trecho('def pisa(', 'def agua(')); exec(trecho('def ataque(', "musica('investigations'"))
surda = norm(filtro(ruido(DUR + 1)[:N], 60, 520, 1)); MIX += (surda * curva([(0, 0), (0.4, 1), (DUR - 0.4, 1), (DUR, 0)]) * 0.17)[:, None]
for p in E['passos']:
    q = p['quem']; corre = q in ('desce', 'sobe', 'persegue'); pesado = q in ('espreita', 'persegue', 'cozinheiro'); v = (0.32 if corre else 0.2) * (0.9 + 0.2 * G.random())
    x = pisa(corre, pesado); poe(x, p['t'], v, p['x'] / 8)
    if p['escada']: n = len(x); d = np.arange(n) / R; poe(np.sin(2 * np.pi * (168 + 20 * G.random()) * d) * np.exp(-d / 0.03), p['t'], v * 0.55, p['x'] / 8)
    if p['tipo'] == 'salto': poe(pisa(True, True), p['t'], 0.6, p['x'] / 8)
    if q == 'espreita' and G.random() < 0.6:  # degrau que range
        d = T(0.42); tr = np.zeros(len(d)); t = 0.03
        while t < 0.4: tr[int(t * R)] = 0.5 + 0.5 * G.random(); t += 1 / (60 + 90 * t + 14 * G.random())
        poe(norm(sum(np.convolve(tr, np.sin(2 * np.pi * f * T(0.03)) * np.exp(-T(0.03) / 0.006))[:len(d)] * a for f, a in ((520, 1), (980, 0.7), (1700, 0.4)))), p['t'] + 0.06, 0.07, p['x'] / 8)
for _ in range(26): poe(norm(filtro(ruido(0.02), 1500, 9000, 1) * np.exp(-T(0.02) / 0.003)), 14 + 1.95 * G.random(), 0.05 + 0.08 * G.random(), 0.2)
s = musica('run-amok', 0.1, 5.5, 2, 40, 0.085); musica('investigations', 5.5, 9.6, 0, 12, 0.07, 0.05, 0.05); musica('run-amok', 9.6, 14, s + 5, s + 20, 0.088); musica('investigations', 14, DUR, 0, 12, 0.07, 0.05, 0.6)
exec(trecho('# teto:'))
