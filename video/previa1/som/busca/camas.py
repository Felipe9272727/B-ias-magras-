# camas.py <pasta de flac> <saida.json> <id:familia,...>: procura em cada gravacao de fundo o pedaco mais parado e sem intruso (voz, bicho, motor) e escreve os cortes para o limpa.py
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from folha import le
from monta_som import janela, SR
from ouvido import Ouvido
C, sai, L = sys.argv[1:4]; F = json.load(open(C + '/fichas.json')); O = Ouvido(['wind']); R = {}
for z in L.split(','):
    i, fam = z.split(':'); x = le(f'{C}/{i}.flac', 1); K, M = O.minutos(x); M = np.array(M); v = 10 * np.log10(janela(x, 1., 1.) + 1e-12); q = np.abs(x[:len(x) // 2400 * 2400]).reshape(-1, 2400).max(1); est = 20 * np.log10(q / (np.array([np.median(q[max(0, k - 20):k + 21]) for k in range(len(q))]) + 1e-9) + 1e-9); dur = len(x) / SR; W = min(float(os.environ.get('JANELA', 60)), dur - 2); best = None      # est = quanto cada 50 ms salta do vizinho (batida no microfone)
    for a in np.arange(.5, max(.6, dur - W - .5), 2.):
        m = M[(M[:, 0] + 10 > a) & (M[:, 0] < a + W)]; s = v[int(a):int(a + W)]; intr = float(m[:, 1:4].max(0) @ (3, 3, 1)); es = float(est[int(a * 20):int((a + W) * 20)].max()); nota = float(np.std(s) * .5 + 4 * intr + max(0, es - 9) * .5)
        if best is None or nota < best[0]: best = (nota, float(a), m[:, 1:4].max(0).tolist(), float(np.std(s)), es)
    print(i, F[i]['licenca'], F[i]['autor'], '|', F[i]['titulo'][:50], f'| {dur:.0f} s | melhor {best[1]:.0f} a {best[1] + W:.0f} s: balanco {best[3]:.1f} dB, voz {best[2][0]}, bicho {best[2][1]}, motor {best[2][2]}, maior salto {best[4]:.0f} dB', flush=True)
    R[f'{fam}_{i}'] = dict(tipo='cama', nivel=-30, grave=150 if fam == 'vento' else 60, laco=3, calma=.4, de={i: [[round(best[1], 1), round(best[1] + W, 1)]]})
json.dump(R, open(sai, 'w'), indent=1)
