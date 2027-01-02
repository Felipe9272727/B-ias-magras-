# Acha toques isolados numa gravacao longa e escolhe os melhores e mais diferentes entre si; acha o trecho mais limpo para uma cama
import numpy as np
SR = 48000
def db(x): return 20 * np.log10(np.maximum(np.abs(x), 1e-9))
def alto(x, fc): n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** 8), n)
def rms(x, n): m = len(x) // n; return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-18)
FAIXA = [150, 500, 1200, 2500, 5000, 9000, 18000]

def toques(x, fc=150):
    "pico dB, subida ms (-20 dB ate o pico), queda ms, centro Hz, parte abaixo de 500 Hz, acima do fundo dB, instante s, silencio antes dB, silencio depois dB, 6 faixas dB"
    h = alto(x, fc); e = np.convolve(rms(h, 48), np.ones(3) / 3, 'same'); E = db(e); chao = np.percentile(db(rms(h, 960)), 10); R = []; i = 0
    while i < len(E):
        j = min(len(E), i + 60); k = i + int(E[i:j].argmax())
        if E[k] > chao + 12 and E[k] >= E[max(0, k - 30):k + 60].max() - 1e-9:
            a = k
            while a > 0 and E[a] > E[k] - 20 and k - a < 200: a -= 1
            b = k
            while b < len(E) - 1 and E[b] > E[k] - 20 and b - k < 600: b += 1
            s = h[max(0, k * 48 - 96):k * 48 + 1440]; P = np.abs(np.fft.rfft(s, 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / SR); ant = E[max(0, a - 60):max(1, a - 2)]; dep = E[min(len(E) - 1, b + 5):b + 90]
            R.append([E[k], k - a, b - k, (P * f).sum() / P.sum(), P[f < 500].sum() / P.sum(), E[k] - chao, k / 1000, E[k] - (ant.max() if len(ant) else chao), E[k] - (np.percentile(dep, 80) if len(dep) else chao)] + [10 * np.log10(P[(f >= u) & (f < v)].sum() / P.sum() + 1e-9) for u, v in zip(FAIXA, FAIXA[1:])]); i = k + 60
        else: i = j
    return np.array(R) if R else np.zeros((0, 15)), chao

def escolhe(x, n, o):
    "n toques: isolados, curtos, dentro das faixas pedidas, e o mais diferentes possivel entre si"
    R, chao = toques(x, o.get('grave', 150)); ce, ca, su = o.get('centro', [300, 16000]), o.get('cai', [3, 90]), o.get('sobe_ate', 60); T = o.get('trechos')
    k = (R[:, 5] > o.get('acima', 16)) & (R[:, 7] > o.get('antes', 15)) & (R[:, 8] > o.get('depois', 15)) & (R[:, 3] > ce[0]) & (R[:, 3] < ce[1]) & (R[:, 2] >= ca[0]) & (R[:, 2] <= ca[1]) & (R[:, 1] <= su) & (R[:, 6] > .1)
    if T: k &= np.any([(R[:, 6] >= a) & (R[:, 6] <= b) for a, b in T], 0)
    C = R[k]
    if not len(C): return [], len(R), 0
    F = np.column_stack([np.log2(C[:, 3]) * 1.5, np.log2(C[:, 2] + 3), C[:, 9:] / 7, C[:, 0] / 14]); q = C[:, 5] + C[:, 7] * .5; S = [int(q.argmax())]; d = np.linalg.norm(F - F[S[0]], axis=1)
    while len(S) < min(n, len(C)): w = d + np.minimum(q, np.percentile(q, 70)) / 40; w[S] = -1; S.append(int(w.argmax())); d = np.minimum(d, np.linalg.norm(F - F[S[-1]], axis=1))
    return sorted(round(float(C[i, 6]), 3) for i in S), len(R), len(C)

def trechos(x, dmin=.06, dmax=3., junta=.05, acima=12, fc=150):
    "pedacos de som separados por silencio: [inicio, fim, pico dB, acima do fundo dB, centro Hz, ms ate o pico]"
    h = alto(x, fc); E = db(np.convolve(rms(h, 240), np.ones(3) / 3, 'same')); chao = np.percentile(E, 10); on = E > chao + acima; R = []; i = 0; g = int(junta / .005)
    while i < len(E):
        if not on[i]: i += 1; continue
        j = i
        while True:
            z = np.nonzero(on[j + 1:j + 1 + g])[0]
            if not len(z): break
            j += 1 + int(z[-1])
        d = (j + 1 - i) * .005
        if dmin <= d <= dmax and (i + 1) * 240 < len(h): w = h[i * 240:(j + 1) * 240]; P = np.abs(np.fft.rfft(w, max(4096, len(w)))) ** 2; f = np.fft.rfftfreq(max(4096, len(w)), 1 / SR); R.append([round(i * .005, 3), round((j + 1) * .005, 3), round(float(E[i:j + 1].max()), 1), round(float(E[i:j + 1].max() - chao)), int((P * f).sum() / P.sum()), int(E[i:j + 1].argmax() * 5)])
        i = j + 1
    return R, round(float(chao), 1)
