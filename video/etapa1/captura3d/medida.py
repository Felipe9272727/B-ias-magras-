"""Prepara o json do 2D para o ajuste: a medida dos ossos do animal filmado (com a folga dela), o peso e o erro de cada ponto, os avisos de quem marcou
e a procura de ponto que pulou ou de duas patas vizinhas trocadas (o erro na imagem não pega troca: o osso cai em cima de uma pata, só que da outra).
    python3 medida.py <pontos.json> <medida.json> <saida.json>"""
import json, math, os, sys
d, m = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
d.update({k: m[k] for k in ('ossos', 'folga_ossos', 'forma', 'folga_forma', 'erro_px')})
P, fps, t0 = d['pontos'], float(d['fps']), float(d['t0'])
n = len(P['casco_fe'])
q = lambda t: round((t - t0) * fps)
# ---- avisos de quem marcou (avisos.json): ponto com confiança 0 num intervalo
av = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), 'avisos.json')))
for a in av.get('%s v%s' % (d.get('trecho'), d.get('versao')), []):
    i, j = max(0, q(a['de'])), min(n, q(a['ate']) + 1)
    for p in a['patas']:
        for x in a['juntas']:
            for k in range(i, j):
                P[f'{p}_{x}'][k] = [None, None, 0, 0]
        s = d['apoio'].get(p)
        if s:
            d['apoio'][p] = s[:i] + '?' * (j - i) + s[j:]
    print('aviso aplicado:', a)
mao = {(q_, k) for q_, V in P.items() for k, p in enumerate(V) if p[0] is not None and p[3] in (.7, .35)} if d.get('trecho') != 'lado1' or d.get('versao', 1) >= 2 else set()     # marcado à mão
regra = av.get('regras', {}).get(d.get('trecho'), {})
print('ENTROU:', d.get('trecho'), 'versão', d.get('versao'), '| apoio decidido em %.0f%%' % (100 * sum(c in '#.' for s in d['apoio'].values() for c in s) / (8 * n)))
pouso = []                                                       # a ponta pode ter ficado presa no lugar onde o pé ainda ia pisar
if d.get('versao') in regra.get('pouso_suspeito', []):
    for p, s in d['apoio'].items():
        s, c = list(s), s
        for k in range(1, n):
            if c[k] == '#' and c[k - 1] != '#':
                pouso += [(p, j) for j in range(max(0, k - 4), min(n, k + 3))]
                for j in range(max(0, k - 2), min(n, k + 3)):
                    s[j] = '?'
        d['apoio'][p] = ''.join(s)
if regra.get('ombro_px'):                                        # casco_te e casco_td são o ombro do contorno: dizem só que o tampo aparece um pouco, com erro grande
    d['erro_px'] = {**d['erro_px'], 'casco_te': regra['ombro_px'], 'casco_td': regra['ombro_px']}
# ---- peso
for nome, V in P.items():
    fora = nome.startswith('pinca') or (nome.startswith('olho') and nome.endswith('ponta'))     # te e td são o ombro do contorno: andam na casca
    for p in V:
        if fora or p[0] is None:
            p[:] = [None, None, 0, 0]
        else:                                                     # de 0,30 a 0,45 pode estar errado: pesa pouco
            p[3] = round(max(.04, min(1., (p[3] - .28) / .32)) * p[3] ** .5, 3)
for p, k in pouso:
    P[f'{p}_ponta'][k][3] = round(.25 * P[f'{p}_ponta'][k][3], 3)
if d.get('trecho') == 'lado1' and d.get('versao', 1) >= 2:            # arrancada do corpo inteiro, movimento real (aviso do 2D): nada perde peso aqui
    mao |= {(q_, k) for q_, V in P.items() for k in range(len(V)) if 149.385 < float(d['t0']) + k / float(d['fps']) < 149.655}
# ---- salto e troca: posição em relação ao meio da frente do casco, em larguras de casco
L = [math.dist(a[:2], b[:2]) for a, b in zip(P['casco_fe'], P['casco_fd']) if a[0] is not None and b[0] is not None]
L = sorted(L)[len(L) // 2] if L else float(d['largura_casco_px'])             # sem o canto direito à vista só há a escala aproximada


def rel(nome, k):
    a, p = P['casco_fe'][k], P[nome][k]
    if a[0] is None or p[0] is None:
        return None
    return (p[0] - a[0]) / L, (p[1] - a[1]) / L


def vai(nome, k):
    """onde a junta deveria estar no quadro k pelos dois quadros de antes"""
    a, b = rel(nome, k - 1), rel(nome, k - 2)
    return None if a is None else a if b is None else (1.6 * a[0] - .6 * b[0], 1.6 * a[1] - .6 * b[1])


PAT = [f'pata_{l}{i}' for l in 'ED' for i in '1234']
salto, troca, junto = [], [], []
GOLPE = .22 * 25 / fps                                            # desvio da reta, em larguras de casco por quadro: pata no ar, no pico, fica abaixo de .15
for k in range(2, n):
    for p in PAT:
        for x in ('joelho', 'tornozelo', 'garra', 'ponta'):
            a, b = vai(f'{p}_{x}', k), rel(f'{p}_{x}', k)
            if a and b and math.dist(a, b) > GOLPE:
                salto.append((p, x, k, round(math.dist(a, b), 2)))
    for p, r in zip(PAT, PAT[1:]):
        if p[5] != r[5]:
            continue
        fica, cruza, m_ = 0, 0, 0
        for x in ('tornozelo', 'garra', 'ponta'):
            a, b, c, e = vai(f'{p}_{x}', k), vai(f'{r}_{x}', k), rel(f'{p}_{x}', k), rel(f'{r}_{x}', k)
            if a and b and c and e:
                fica, cruza, m_ = fica + math.dist(a, c) + math.dist(b, e), cruza + math.dist(a, e) + math.dist(b, c), m_ + 1
        if m_ >= 2 and cruza < .6 * fica and fica / m_ > .16:
            troca.append((p, r, k, round(fica / m_, 2), round(cruza / m_, 2)))
# duas patas no mesmo lugar: as duas marcas estão em cima da mesma pata, uma delas está errada
for k in range(n):
    for p, r in zip(PAT, PAT[1:]):
        if p[5] == r[5]:
            e = [math.dist(a, b) for x in ('tornozelo', 'garra', 'ponta') for a, b in [(rel(f'{p}_{x}', k), rel(f'{r}_{x}', k))] if a and b]
            if len(e) >= 2 and sorted(e)[1] < .06 or len(e) == 1 and e[0] < .03:
                junto.append((p, r, k))
T = lambda k: round(t0 + k / fps, 2)
print('SALTO (junta, tempo, desvio em larguras de casco):', [(f'{p}_{x}', T(k), e) for p, x, k, e in salto])
print('TROCA provável de patas vizinhas (tempo, desvio se fica, desvio se troca):', [(p, r, T(k), a, b) for p, r, k, a, b in troca])
print('MESMO LUGAR, duas patas vizinhas na mesma marca:', [(p, r, T(k)) for p, r, k in junto])
for p, x, k, _ in salto:                                          # um salto: o quadro e o vizinho pesam pouco; o ajuste decide
    for j in (k - 1, k):
        if (f'{p}_{x}', j) in mao:                                # a mão viu a pata ali: o golpe é dela mesmo
            continue
        P[f'{p}_{x}'][j][3] = round(.25 * P[f'{p}_{x}'][j][3], 3)
for p, r, k in [x[:3] for x in troca] + junto:
    for y in (p, r):
        for x in ('tornozelo', 'garra', 'ponta'):
            for j in (k - 1, k):
                if (f'{y}_{x}', j) in mao:
                    continue
                P[f'{y}_{x}'][j][3] = round(.1 * P[f'{y}_{x}'][j][3], 3)
d['suspeitas'] = dict(salto=[(p, x, k) for p, x, k, _ in salto], troca=[(p, r, k) for p, r, k, _, _ in troca], junto=junto)
json.dump(d, open(sys.argv[3], 'w'))
