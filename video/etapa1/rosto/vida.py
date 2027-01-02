"""vida.py: os gestos do rosto, com os tempos medidos nos vídeos reais (relatório 1, seções 9.5 e 9.9). Só numpy.
    from vida import rosto
    ang = rosto(t, eventos, semente)      t em segundos; devolve {peca: [graus]} para juntar com as patas e passar a krav.mundo
eventos = lista de (início em s, gesto[, lado]):
    'abre'      as duas placas: abrem em 0,15 s, fecham em 0,15, o conjunto tomba e volta em 0,4
    'mastiga'   três batidas de uma placa, 0,23 s cada, uma a cada 0,30 (lado 'E' ou 'D'; sem lado, sorteia)
    'varre'     palpos varrendo, um de cada vez, 0,45 s por varrida, seis varridas
    'cospe'     uma placa: abre em 0,30, fica meio aberta 0,50, fecha em 0,08
    'come'      a cena toda: abre, três batidas, palpos por 3 s
    'olho'      um olho recolhe em 0,07 s, fica 0,23, volta em 0,18 freando (lado; 'ED' = os dois). Só quando algo encosta ou passa perto: não é piscada
Sem evento, o rosto fica parado, que é o normal do bicho; só a antênula dá um toque curto de vez em quando (tremor=0 desliga)."""
import numpy as np
ABERTA, BATIDA, CUSPE = 72., 60., 58.        # graus no eixo 1 da placa

def sobe(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def pulso(t, abre, fica, fecha): return sobe(t / abre) * (1 - sobe((t - abre - fica) / fecha)) if fecha > 0 else sobe(t / abre)
def volta(t, desce, fica, sobe_):
    """recolhida: desce rápido, espera, volta rápido e freia até o lugar exato"""
    if t <= 0: return 0.
    if t < desce: return float(sobe(t / desce))
    if t < desce + fica: return 1.
    x = (t - desce - fica) / sobe_; return float((1 - min(x, 1)) ** 2.4)

def rosto(t, eventos=(), semente=0, recolhe=(150., 150.), tremor=1.):
    """recolhe = graus do olho deitado (E, D): usar poses['olho_recolhe'] do rosto_esqueleto.json"""
    a = {k + l: [0., 0.] for k in ('boca_', 'palpo_', 'olho_', 'antena_', 'antenula_') for l in 'ED'}; rg = np.random.default_rng(900 + int(semente)); deita = dict(E=recolhe[0], D=recolhe[1]); fila = []
    for n, e in enumerate(eventos):
        t0, g = e[0], e[1]; lado = e[2] if len(e) > 2 else 'ED'[int(np.random.default_rng([semente, n]).integers(2))]
        if g == 'come': fila += [(t0, 'abre', lado), (t0 + .62, 'mastiga', lado), (t0 + 1.62, 'varre', lado)]
        else: fila.append((t0, g, lado))
    def soma(p, i, v): a[p][i] += float(v)
    for t0, g, lado in fila:
        q = t - t0
        if q < 0: continue
        if g == 'abre' and q < 1.0:
            p = pulso(q - .04, .15, .02, .15)   # a ponta dos palpos ergue 0,04 s antes
            for l, f in (('E', 1.), ('D', .97)): soma('boca_' + l, 0, ABERTA * f * p); soma('boca_' + l, 1, 13 * pulso(q - .32, .18, .04, .20)); soma('palpo_' + l, 0, 26 * pulso(q, .13, .03, .16) - 10 * pulso(q - .32, .18, .04, .20)); soma('palpo_' + l, 1, 8 * p)
        elif g == 'mastiga' and q < .95:
            outro = 'D' if lado == 'E' else 'E'
            for k, f in enumerate((1., .88, .94)): p = pulso(q - .30 * k, .10, .02, .12); soma('boca_' + lado, 0, BATIDA * f * p); soma('palpo_' + lado, 1, 10 * p); soma('boca_' + outro, 0, 5 * p)
        elif g == 'varre' and q < 2.8:
            for k in range(6): l = 'ED'[(k + (lado == 'D')) % 2]; p = pulso(q - .45 * k, .20, .0, .25); soma('palpo_' + l, 0, 30 * p); soma('palpo_' + l, 1, 14 * np.sin(np.clip((q - .45 * k) / .45, 0, 1) * 2 * np.pi) * .5)
        elif g == 'cospe' and q < .95: p = sobe(q / .30) * (1 - .25 * sobe((q - .30) / .12)) * (1 - sobe((q - .80) / .08)); soma('boca_' + lado, 0, CUSPE * p); soma('palpo_' + lado, 0, 18 * p)
        elif g == 'olho' and q < .55:
            for l in lado: p = volta(q, .07, .23, .18 + .03 * (l == 'D')); soma('olho_' + l, 0, deita[l] * p); soma('antena_' + l, 0, (-8 if l == 'E' else 8) * p)
    if tremor:   # toque da antênula: rajada curta, depois segundos sem nada
        for l in 'ED':
            r = np.random.default_rng([semente, 7, ord(l)]); ini = np.cumsum(r.uniform(2.2, 6.5, 400)); k = np.searchsorted(ini, t) - 1
            if k >= 0 and t - ini[k] < .42: q = (t - ini[k]) / .42; a['antenula_' + l][0] += tremor * 9 * np.sin(q * np.pi) * np.sin(2 * np.pi * 7 * (t - ini[k])); a['antenula_' + l][1] += tremor * 6 * np.sin(q * np.pi) * np.sin(2 * np.pi * 7 * (t - ini[k]) + 1)
    return {k: [float(x) for x in v] for k, v in a.items()}

if __name__ == '__main__':
    for g in ('abre', 'mastiga', 'varre', 'cospe', 'olho'): print(g, [(round(t, 2), {k: [round(x) for x in v] for k, v in rosto(t, [(0, g, 'E')], tremor=0).items() if any(v)}) for t in (0, .05, .1, .15, .2, .25, .3, .4, .5, .8, 1.)])
