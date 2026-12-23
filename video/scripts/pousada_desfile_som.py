# som do desfile: chuva abafada, estalo a cada entrada, queda da luz, trovao e musica
# uso: python3 pousada_desfile_som.py eventos.json <sfx> <musica> saida.wav
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pousada_som.py')).read()
def trecho(a, b=None): i = src.index(a); return src[i:src.index(b, i) if b else None]
exec(src[:src.index('# chuva:')]); exec(trecho('def bongo(', '\nk = 0')); exec(trecho('def acorde(', '\npoe(')); exec(trecho('def ataque(', "musica('investigations'"))
AP = E['APAGA']; surda = norm(filtro(ruido(DUR + 1)[:N], 60, 520, 1)); MIX += (surda * curva([(0, 0), (0.3, 1), (AP, 1), (AP + 0.2, 1.9), (DUR - 0.4, 1.9), (DUR, 0)]) * 0.17)[:, None]
w = sfx('whoosh'); iw = int(np.argmax(np.abs(w).max(1)))
for i, t in enumerate(E['cortes']): poe(w, t - iw / R + 0.02, 0.16, -0.3 if i % 2 else 0.3); poe(bongo(150), t + 0.13, 0.42); poe(bongo(260), t + 0.31, 0.26)
d = T(0.12); poe(norm(filtro(ruido(0.12), 900, 5000, 1) * np.exp(-d / 0.008)) * 0.5 + np.sin(2 * np.pi * 95 * d) * np.exp(-d / 0.04), AP, 0.6)
d = T(1.1); poe(np.sin(2 * np.pi * np.cumsum(130 * np.exp(-d * 1.7) + 24) / R) * np.exp(-d / 0.5), AP + 0.03, 0.35)
poe(acorde([m(26), m(38), m(39), m(45)], 2.0, 0.006, 0.7, 2200), AP + 1.5, 0.5)
n = int(2.2 * R); poe(norm(filtro(ruido(2.2), 250, 7000, 1) * env(n, 0.002, 0.1)) * 0.5 + norm(filtro(ruido(2.2), 28, 170, 2) * env(n, 0.05, 0.7)) * 0.9, AP + 1.55, 0.55)
musica('investigations', 0.02, AP, 0, 12, 0.095, 0.02, 0.04)
exec(trecho('# teto:'))
