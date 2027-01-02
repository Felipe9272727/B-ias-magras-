"""Tabela de passos do bicho filmado, tirada direto da marcação 2D (ponta da pata, apoio e homografia da areia), sem passar pelo ajuste 3D das patas.
    python3 passos.py            lê pontos/<trecho>.json e escreve passos.csv e passos.json nesta pasta (só Python puro)
Do ajuste 3D entram só dois números por trecho: a elevação da câmera e quantos pontos da imagem valem uma largura de casco na areia (ESCALA)."""
import csv, json, math, os
AQUI = os.path.dirname(os.path.abspath(__file__))
PAT = [f'pata_{l}{i}' for l in 'ED' for i in '1234']
# elevação e rolagem da câmera (graus), foco, pontos por largura de casco; erro: quanto a elevação pode estar errada
CAM = dict(lado1=dict(elev=38.4, rola=-1.0, foco=8550., esc=414., nota='escala e câmera do ajuste 3D dos três trechos juntos (rodada 53252940843)'),
           freada1=dict(elev=36.5, rola=.8, foco=11125., esc=458., nota='idem'),
           lado2=dict(elev=34.0, rola=3.1, foco=11110., esc=400., nota='idem'),
           lado3=dict(elev=38.4, rola=-1.0, foco=8550., esc=None, nota='ainda sem ajuste 3D: câmera suposta igual à do lado1 (mesma cena, segundos antes); escala pela largura do casco visto de frente, na mesma razão do lado1'))
med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else sum(sorted(v)[len(v) // 2 - 1:len(v) // 2 + 1]) / 2
mul = lambda A, v: [sum(a * b for a, b in zip(l, v)) for l in A]


class Chao:
    """do ponto na imagem para a areia, em larguras de casco: x = direita da imagem, y = para longe da câmera"""
    def __init__(s, c, H, tela, mais=0.):
        e, ro, s.f, s.H, s.t = math.radians(c['elev'] + mais), math.radians(c['rola']), c['foco'], H, tela
        d = c['foco'] / c['esc']
        R0 = [[1, 0, 0], [0, -math.sin(e), -math.cos(e)], [0, math.cos(e), -math.sin(e)]]
        Rr = [[math.cos(ro), -math.sin(ro), 0], [math.sin(ro), math.cos(ro), 0], [0, 0, 1]]
        s.R = [[sum(Rr[i][k] * R0[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        s.C = (0., -d * math.cos(e), d * math.sin(e))

    def raio(s, p, k):
        x, y, w = mul(s.H[k], [p[0], p[1], 1.])
        v = [(x / w - s.t[0] / 2) / s.f, (y / w - s.t[1] / 2) / s.f, 1.]
        D = [sum(s.R[i][j] * v[i] for i in range(3)) for j in range(3)]
        t = -s.C[2] / D[2]
        return (s.C[0] + t * D[0], s.C[1] + t * D[1]), (D[0] / D[2], D[1] / D[2])       # lugar no chão e quanto ele anda por unidade de altura


def trecho(nome):
    d, av = json.load(open(f'{AQUI}/pontos/{nome}.json')), json.load(open(f'{AQUI}/avisos.json'))
    P, t0, fps, ap = d['pontos'], float(d['t0']), float(d['fps']), dict(d['apoio'])
    n = len(P['casco_fe'])
    T = lambda k: round(t0 + k / fps, 2)
    for a in av.get(f"{nome} v{d.get('versao')}", []):
        i, j = max(0, round((a['de'] - t0) * fps)), min(n, round((a['ate'] - t0) * fps) + 1)
        for p in a['patas']:
            ap[p] = ap[p][:i] + '?' * (j - i) + ap[p][j:]
            for k in range(i, j):
                P[f'{p}_ponta'][k] = [None, None, 0, 0]
    suspeito = d.get('versao') in av['regras'].get(nome, {}).get('pouso_suspeito', [])
    c, H, tela = CAM[nome], d['homografia'], (d['largura'], d['altura'])
    G = [Chao(c, H, tela, m) for m in (0., -6., 6.)]
    linhas = []
    for p in PAT:
        V, s = P[f'{p}_ponta'], ap[p]
        g = [[q.raio(v[:2], k) for q in G] if v[0] is not None and v[3] >= .3 else None for k, v in enumerate(V)]
        # apoios: pedaços de '#'; dois pedaços sem '.' no meio e no mesmo lugar são um só
        A, k = [], 0
        while k < n:
            if s[k] == '#':
                j = k
                while j < n and s[j] == '#':
                    j += 1
                A.append([k, j])
                k = j
            else:
                k += 1

        def lugar(i, j, m=0):
            u = [g[k][m][0] for k in range(i + (3 if suspeito and i and j - i > 5 else 0), j) if g[k]]
            return (med([x[0] for x in u]), med([x[1] for x in u])) if len(u) >= 2 else None
        B = []
        for a in A:
            if B and '.' not in s[B[-1][1]:a[0]]:
                x, y = lugar(*B[-1]), lugar(*a)
                if x and y and math.dist(x, y) < .10 or a[0] - B[-1][1] <= 1:
                    B[-1][1] = a[1]
                    continue
            elif B and a[0] - B[-1][1] <= 2:                         # um ou dois quadros "no ar" e o pé no mesmo lugar: não foi passo
                x, y = lugar(*B[-1]), lugar(*a)
                if x and y and math.dist(x, y) < .10:
                    B[-1][1] = a[1]
                    continue
            B.append(a)
        B = [b for b in B if b[1] - b[0] >= 2]
        for q, b in enumerate(B):
            i, j = b
            u = [g[k][0][0] for k in range(i, j) if g[k]]
            x = lugar(i, j)
            anda = max([math.dist(a, x) for a in u[3 if suspeito and i else 0:]] or [0]) if x else None
            L = dict(trecho=nome, versao=d.get('versao'), sentido='PARA A FRENTE, nao serve de andar lateral' if d['frente'] == 'boca' else 'de lado, %s na frente' % d['frente'], pata=p[5:], pisa=T(i) if i else None, sai=T(j) if j < n else None, plantada_s=round((j - i) / fps, 2) if i and j < n else None,
                     ponta_anda_L=None if anda is None else round(anda, 2))
            if q + 1 < len(B):
                r = B[q + 1]
                ar = s[j:r[0]]
                L.update(pisa_depois=T(r[0]), voo_s=round((r[0] - j) / fps, 2), voo_duvida_s=round(ar.count('?') / fps, 2))
                F = [[lugar(*b, m), lugar(*r, m)] for m in range(3)]
                if F[0][0] and F[0][1]:
                    z = [math.dist(*f) for f in F]
                    L.update(passo_L=round(z[0], 2), passo_min=round(min(z), 2), passo_max=round(max(z), 2), passo_x=round(F[0][1][0] - F[0][0][0], 2), passo_y=round(F[0][1][1] - F[0][0][1], 2))
                    (ax, ay), (bx, by) = F[0]
                    ux, uy, alt = bx - ax, by - ay, []
                    for k in range(j, r[0]):
                        if g[k]:
                            (x0, y0), (wx, wy) = g[k][0]
                            D = -wx * uy + wy * ux                       # (x0, y0) + z w = A + e u
                            if abs(D) > .5 * math.hypot(ux, uy) * math.hypot(wx, wy) and math.hypot(ux, uy) > .12:
                                alt.append(((x0 - ax) * uy - (y0 - ay) * ux) / D)
                    alt = [h for h in alt if -.05 < h < .9]
                    if len(alt) >= 1:
                        L.update(altura_L=round(max(alt), 2), altura_pontos=len(alt))
                L['confianca_tempo'] = 'alta' if '?' not in ar and '.' in ar and min(b[1] - b[0], r[1] - r[0]) >= 3 else 'media' if ar.count('?') <= 2 and '.' in ar else 'baixa'
                if suspeito and L['confianca_tempo'] == 'alta':
                    L['confianca_tempo'] = 'media'
                beira = (ar[:1] == '?') + (ar[-1:] == '?')
                curto = min(b[1] - b[0], r[1] - r[0]) < 4
                f = 'alta' if not beira and ar.count('?') == 0 and not curto else 'media' if ar.count('?') <= 2 and ar.count('.') >= 1 else 'baixa'
                if suspeito and f == 'alta':
                    f = 'media'
                if F[0][0] is None or F[0][1] is None or '.' not in ar:
                    f = 'baixa'
            else:
                f = 'so apoio'
            if anda is not None and anda > .15:
                f = 'baixa'
            L['confianca'] = f
            linhas.append(L)
    return linhas


def casco(nome):
    """caminho do casco na areia pelo canto da frente à vista, e a velocidade em janela de 0,16 s"""
    d = json.load(open(f'{AQUI}/pontos/{nome}.json'))
    q, V = Chao(CAM[nome], d['homografia'], (d['largura'], d['altura'])), d['pontos']['casco_fe']
    X = [q.raio(v[:2], k)[0] if v[0] is not None and v[3] >= .3 else None for k, v in enumerate(V)]
    sai = []
    for k, x in enumerate(X):
        a, b = max(0, k - 2), min(len(X) - 1, k + 2)
        v = math.dist(X[a], X[b]) * d['fps'] / (b - a) if X[a] and X[b] else None
        sai.append(dict(trecho=nome, t=round(d['t0'] + k / d['fps'], 2), x_L=x and round(x[0] - X[0][0], 3), y_L=x and round(x[1] - X[0][1], 3), vel_L_s=v and round(v, 2)))
    return sai


if __name__ == '__main__':
    TR = [x for x in CAM if os.path.exists(f'{AQUI}/pontos/{x}.json')]
    larg = lambda x: med([math.dist(a[:2], b[:2]) for P in [json.load(open(f'{AQUI}/pontos/{x}.json'))['pontos']] for a, b in zip(P['casco_fe'], P['casco_fd']) if a[0] is not None and b[0] is not None])
    if 'lado3' in TR:
        CAM['lado3']['esc'] = round(414 * larg('lado3') / larg('lado1'))
        print('lado3: casco com %.0f pontos na imagem, lado1 com %.0f' % (larg('lado3'), larg('lado1')))
    T = [l for x in TR for l in trecho(x)]
    K = ['trecho', 'versao', 'sentido', 'pata', 'pisa', 'sai', 'plantada_s', 'pisa_depois', 'voo_s', 'voo_duvida_s', 'passo_L', 'passo_min', 'passo_max', 'passo_x', 'passo_y', 'altura_L', 'altura_pontos', 'ponta_anda_L', 'confianca', 'confianca_tempo']
    with open(f'{AQUI}/passos.csv', 'w', newline='') as a:
        w = csv.DictWriter(a, K)
        w.writeheader()
        w.writerows(T)
    Z = [l for x in TR for l in casco(x)]
    with open(f'{AQUI}/passos_casco.csv', 'w', newline='') as a:
        w = csv.DictWriter(a, list(Z[0]))
        w.writeheader()
        w.writerows(Z)
    json.dump(dict(camera=CAM, colunas=K, passos=T, casco=Z), open(f'{AQUI}/passos.json', 'w'), ensure_ascii=False, indent=1)
    for x in TR:
        print(x, 'velocidade do casco, L/s:', [(l['t'], l['vel_L_s']) for l in Z if l['trecho'] == x][2::4])
    for l in T:
        print(' '.join(str('-' if l.get(k) is None else l[k]).rjust(7) for k in K))
