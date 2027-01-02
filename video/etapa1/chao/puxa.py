"""O caminho da pinça que leva a areia de volta ao buraco, no relógio da cena A (cena_a/tempo.json). Metros e segundos.
Serve à simulação da areia e a quem anima o bicho.

    gesto('pinca_D', 13.4) -> dict(ponta, rumo, inclina, fase, modo), ou None quando a pinça está livre
      ponta    meio da beira de baixo da pá: a pinça fechada, deitada de lado, encosta uns 26 mm dela na areia
      rumo     para onde ela empurra, no plano do chão (a palma fica do lado do bicho, os dedos do lado da câmera)
      inclina  graus que o alto da pinça cai para trás do rumo (deitada na entrada, mais em pé no arrasto, abre quando solta)
      rola     graus que a pinça tomba no comprimento: + é a ponta dos dedos mais funda e a palma alta (entra só a ponta, rastro estreito),
               - é a palma apoiada e a ponta saindo (rastro raso no fim)
      fase     'vai' (por cima, pode vir de onde estiver), 'arrasta' (com peso) ou 'solta' (sobe e volta por cima)
    ponta(quem, t) -> só (ponta, rumo); também responde pela pata que assenta no fim
    provisao(t) -> matriz 4x4 da trouxa: pendurada até encostar, cede, os dedos abrem, ela tomba e para sozinha. Entre encostar e abrir, a
                   pinça segura na origem dessa matriz
Com o arquivo do andar (`usa_andar`), a simulação usa as patas de verdade; com maos=True, também as pinças.
"""
import json, os
import numpy as np
import chao, trouxa

MARCOS = chao.relogio()['marcos']
_d = chao.relogio()['dentro_de_cada_puxada']; VAI, ARRASTA = _d['vai_por_cima_ate_a_areia'], _d['entra_e_arrasta_com_peso']          # o resto do tempo é soltar e subir
# de onde, até onde (x, y), quanto a beira da pá corre abaixo (-) do chão em volta, curva do caminho. Cada puxada busca areia em outro lugar.
# 1: a D leva o lado dela e para antes do meio, a outra ponta da trouxa fica de fora. 2: a E vem por trás, trava um instante e cobre quase tudo. 3: a E de novo, curta, só na ponta que sobrou
PUXA = [dict(de=(-.0560, -.0110), ate=(-.0090, .0100), z=-.0030, curva=-.1), dict(de=(.0730, -.0180), ate=(.0060, .0080), z=-.0030, curva=.15, trava=(.46, .15)), dict(de=(.0420, -.0440), ate=(.0130, -.0060), z=-.0030, curva=0.)]          # passadas do bloco ANDAR (andar_maos_v1d): é onde o braço chega com folga. Entram pela frente e empurram para o corpo
ALISA = [dict(de=(-.0320, -.0100), ate=(.0040, .0120), z=-.0004, curva=-.15), dict(de=(-.0180, -.0250), ate=(-.0020, .0140), z=-.0004, curva=0.), dict(de=(.0300, -.0120), ate=(.0000, .0180), z=-.0004, curva=.15)]
ROLA = (8., -5.)  # graus: como entra e como sai do arrasto
GIRA_PA = 16.       # graus que a pinça vira em volta da vertical durante o arrasto
FUNDO_NA_ENTRADA = .50          # a parte do fundo que já vale logo que ela crava
SOBE = .0008        # quanto a pinça alivia no fim da alisada
APERTO = dict(quem=None, onde=(-.006, -.008), fundo=.0045)          # relógio 3: nenhuma pata assenta mais a areia da cova
MEIA = {'puxa': .0150, 'alisa': .0165}  # meia largura da pá
CEDE = ()          # toques de ajuda na beira, que ninguém vê: nenhum. A areia só se mexe por onde a pinça passa


SULCO = .35          # e quanto agarra a areia por onde a pinça arrasta: revirada, a beira do rastro desmancha sozinha
SOLTO = .6          # quanto o grão do monte cavado agarra no vizinho (1 = igual à areia firme)


def _mole(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def puxadas():
    """[(quem, começo, fim, caminho, modo)] na ordem do relógio"""
    return [(q, a, b, c, 'puxa') for (q, a, b), c in zip(MARCOS['puxadas'], PUXA)] + [(q, a, b, c, 'alisa') for (q, a, b), c in zip(MARCOS['alisa'], ALISA)]


def gesto(quem, t):
    for q, t0, t1, c, modo in puxadas():
        if q != quem or not t0 <= t <= t1: continue
        a, b = np.array(c['de']), np.array(c['ate']); lado = np.array([a[1] - b[1], b[0] - a[0]]) * c['curva']; f = (t - t0) / (t1 - t0); n0, n1 = (float(chao.sem_cova(*p)) for p in (a, b)); chega = (float(chao.altura(*a, 0., parada=True)) if modo == 'puxa' else n0) + .0006; corta = lambda s: n0 * (1 - s) + n1 * s + c['z'] * (FUNDO_NA_ENTRADA + (1 - FUNDO_NA_ENTRADA) * _mole(s / .50)) + (.0026 * _mole((s - .70) / .30) if modo == 'puxa' else SOBE * _mole((s - .55) / .45))

        def lugar(u): return a + (b - a) * u + lado * 4 * u * (1 - u)

        def rumo(u): d = (b - a) + lado * 4 * (1 - 2 * u); return d / np.linalg.norm(d)

        def vira(d, s): k = np.radians(GIRA_PA * (.5 - _mole(s)) * np.sign(c['curva'])) * (modo == 'puxa'); return np.array([d[0] * np.cos(k) - d[1] * np.sin(k), d[0] * np.sin(k) + d[1] * np.cos(k)])
        rola = ROLA[0] * (modo == 'puxa')
        if f < VAI:                         # por cima: avança e desce já com a pá deitada
            u = f / VAI; w = _mole(u); p, d, z, inc, fase = a - rumo(0.) * .016 * (1 - w), vira(rumo(0.), 0.), chega + .030 * (1 - w) ** 1.4, 48., 'vai'
        elif f < VAI + ARRASTA:             # crava na primeira parte, arrasta devagar contra o peso
            u = (f - VAI) / ARRASTA; s = .32 * u + .68 * _mole(u)
            if 'trava' in c: a1, para = c['trava']; s = .50 * _mole(u / a1) if u < a1 + para else .50 + .50 * _mole((u - a1 - para) / (1 - a1 - para))          # a areia pesa: para um instante e vence
            p, d = lugar(s), vira(rumo(s), s); rola = (ROLA[0] * (1 - _mole(s / .42)) + ROLA[1] * _mole((s - .62) / .38)) * (modo == 'puxa'); z = chega + (corta(s) - chega) * _mole(s / .22); inc, fase = 48. - 30. * _mole(s / .35), 'arrasta'
        else:                               # solta na beira: cede um pouco para a frente, sobe e recua por cima
            u = (f - VAI - ARRASTA) / (1 - VAI - ARRASTA); z0 = corta(1.); d = rumo(1.); p = lugar(1.) + d * (.0030 * _mole(u / .35) - .018 * _mole((u - .30) / .70)); z = z0 + .0035 * _mole(u / .35) + .024 * _mole((u - .25) / .75); inc, fase = 18. + 26. * _mole(u / .6), 'solta'; d = vira(d, 1.); rola = ROLA[1] * (1 - _mole(u / .5)) * (modo == 'puxa')
        return dict(ponta=np.array([p[0], p[1], z]), rumo=d, inclina=float(inc), rola=float(rola), fase=fase, modo=modo)
    return None


def ponta(quem, t):
    if quem == APERTO['quem']:
        a, b = MARCOS['pata_assenta']
        if not a - .22 <= t <= b + .20: return None
        z = .0008 + .020 * (1 - _mole((t - a + .22) / .22)) - APERTO['fundo'] * _mole((t - a) / (.45 * (b - a))) + .022 * _mole((t - b) / .20); return np.array([*APERTO['onde'], z]), np.array([0., -1.])
    g = gesto(quem, t); return None if g is None else (g['ponta'], g['rumo'])


def rastro(x, y, tudo=False):
    """distância, no plano, até o caminho mais próximo de uma puxada; com `tudo`, também o das alisadas"""
    d = np.full(np.shape(x), 9.)
    for c in PUXA + (ALISA if tudo else []):
        a, b = np.array(c['de']), np.array(c['ate']); lado = np.array([a[1] - b[1], b[0] - a[0]]) * c['curva']
        for u in np.linspace(0, 1, 24): p = a + (b - a) * u + lado * 4 * u * (1 - u); d = np.minimum(d, np.hypot(x - p[0], y - p[1]))
    return d


# ---------------------------------------------------------------- a trouxa
AFUNDA = .0016                          # quanto a trouxa afunda na areia fofa enquanto tomba, já solta: não muda a hora nem a altura de soltar
ASSENTA = (12.8, 14.4, .004)               # e quanto ela ainda assenta debaixo do peso da areia, nas puxadas 2 e 3: de quando a quando, metros. Antes disso fica alta e à vista
GIRA = 1.1                              # como ela pende da pinça, em volta da vertical


def _tomba(w):
    """a trouxa encostada na areia: w = 0 em pé, com a pega em cima; w = 1 deitada"""
    C, raio = trouxa.bolas(); D = trouxa.deitada(); M = trouxa.solta(trouxa.pendurada((0, 0, 0), GIRA), w, D); R = M[:3, :3]; pe = D[:3, :3] @ C.mean(0) + D[:3, 3]
    q = C @ R.T; pega = D[:3, 3] - pe; pega = pega[:2] / (np.linalg.norm(pega[:2]) + 1e-9); q = q - q.mean(0) + [*(pe[:2] - pega * .0085 * (1 - _mole(w))), 0]                # em pé, ela se apoia do lado para onde a pega não cai
    z = float(np.max(chao.altura(q[:, 0], q[:, 1], 0., parada=True) - chao.monte(q[:, 0], q[:, 1]) - q[:, 2] + raio)) - .0006 - AFUNDA * _mole(w); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = q.mean(0) + [0, 0, z] - R @ C.mean(0); return M          # apoia no fundo da cova: a saia fofa do monte cede e não a levanta


def provisao(t):
    enc, (c0, c1), (s0, s1) = MARCOS['trouxa_encosta'], MARCOS['trouxa_cede_sob_a_pinca'], MARCOS['trouxa_se_acomoda_sozinha']
    if t < s0:                              # desce devagar e, ao encostar, encurta um pouco sob a pinça
        M = _tomba(0.); M[2, 3] += .030 * (1 - _mole((t - enc + .45) / .45)) ** 1.2 + (1. if t < enc - 1.2 else 0.); cede = .07 * _mole((t - c0) / (c1 - c0 - .08)); M[:3, 1] *= 1 - cede; M[2, 3] -= cede * .025; return M
    u = (t - s0) / (.62 * (s1 - s0)); v = np.clip((t - s0 - .62 * (s1 - s0)) / (.38 * (s1 - s0)), 0, 1)          # tomba acelerando, bate, volta um nada e para
    M = _tomba(.05 * u + .95 * u ** 2.8 if u < 1 else 1 - .045 * np.sin(np.pi * v) * (1 - v)); cede = .07 * (1 - _mole(u / .5)); M[:3, 1] *= 1 - cede; M[2, 3] -= cede * .025 + ASSENTA[2] * _mole((t - ASSENTA[0]) / (ASSENTA[1] - ASSENTA[0])); return M


# ---------------------------------------------------------------- formas que empurram a areia na simulação
PATAS = ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4'); N_PA = 20; N = 2 * N_PA + len(PATAS); N_CEDE = len(CEDE); BOLAS = len(trouxa.bolas()[1])
_andar = None
MAO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mao_krav.json')))          # a pinça de verdade (corpo_pecas_v1, bloco CORPO) em 13 formas na palma e 7 no dedo, em milímetros a partir da junta


def usa_andar(npz, maos=False):
    """as oito patas saem do arquivo do andar (`ponta`, `qps`, `mundo`, `pecas`); com `maos`, as duas pinças também, com a forma de verdade"""
    global _andar
    nomes = [str(p) for p in npz['pecas']]; W = npz['mundo']; _andar = dict(qps=float(npz['qps']), t0=float(npz['t0']) if 't0' in npz else 0.)
    if f'pata_{PATAS[0]}_dactilo' in nomes and 'ponta' in npz: _andar.update(ponta=np.asarray(npz['ponta'], float), junta=np.stack([np.asarray(W[:, nomes.index(f'pata_{p}_dactilo'), :3, 3], float) for p in PATAS], 1))          # arquivo só com as pinças também serve
    if maos: _andar['mao'] = {l: [(np.array(MAO[f'pinca_{l}_{p}']) / 1000, np.asarray(W[:, nomes.index(f'pinca_{l}_{p}')], float)) for p in ('palma', 'dedo')] for l in 'DE'}


def mao(l, t):
    """a pinça do bicho na hora t: (20, 8)"""
    K = []
    for c, W in _andar['mao'][l]: M = _quadro(W, t); R, p = M[:3, :3].T, M[:3, 3]; K.append(np.concatenate([c[:, :3] @ R + p, c[:, 3:6] @ R + p, c[:, 6:]], 1))
    return np.concatenate(K)


def _quadro(M, t): f = np.clip((t - _andar['t0']) * _andar['qps'], 0, len(M) - 1.001); i = int(f); return M[i] + (M[i + 1] - M[i]) * (f - i)


def eixos(g):
    """(comprimento da pá, da ponta para a palma; para cima; rumo), já tombada pelo `rola`"""
    d = np.array([*g['rumo'], 0.]); l = np.array([-d[1], d[0], 0]); l = l if l[1] > 0 else -l; i, k = np.radians(g['inclina']), np.radians(g.get('rola', 0.)); sobe = np.array([0, 0, np.cos(i)]) - d * np.sin(i); return l * np.cos(k) + sobe * np.sin(k), sobe * np.cos(k) - l * np.sin(k), d


def pa(g):
    """a pinça fechada e deitada de lado, em concha: quatro camadas de três pedaços. Dedo fino na ponta, mais grossa na palma, que fica do
    lado do bicho (+Y); o meio da beira é o ponto mais fundo e mais recuado, e por isso o rastro sai em calha, sem quina"""
    m = MEIA[g['modo']]; l, sobe, d = eixos(g); p = g['ponta'] + np.array([0, 0, .55 * m * abs(np.sin(np.radians(g.get('rola', 0.))))]); K = []
    for h, r0, r1 in ((0., .0014, .0030), (.0050, .0021, .0042), (.0100, .0027, .0050), (.0155, .0031, .0056)):
        S = np.array([-1., -.38, .38, 1.]); r = r0 + (r1 - r0) * (S + 1) / 2; sobra = .0030 * np.abs(S) ** 2.2 * (1 - h / .025); Q = p + l * (m * S)[:, None] + sobe * (h + r + sobra)[:, None] + d * (.0028 * S ** 2)[:, None]
        K += [[*Q[k], *Q[k + 1], r[k], r[k + 1]] for k in range(3)]
    return np.array(K)


def capsulas(t):
    """(N + bolas da trouxa + toques, 8): duas pinças de N_PA pedaços, oito patas, a trouxa e os toques de `CEDE`: ponta a, ponta b, raio a, raio b. Raio 0 = fora de cena"""
    K = np.zeros((N + BOLAS + N_CEDE, 8))
    for k, quem in ((0, 'pinca_D'), (N_PA, 'pinca_E')):
        if _andar and 'mao' in _andar: K[k:k + N_PA] = mao(quem[-1], t); continue
        g = gesto(quem, t)
        if g: F = pa(g); K[k:k + len(F)] = F
    for i, pata in enumerate(PATAS):
        k = 2 * N_PA + i; r = ponta(pata, t) if pata == APERTO['quem'] else None
        if r is not None: p = r[0]; K[k] = [p[0], p[1], p[2] + .0011, p[0] - .006, p[1] + .004, p[2] + .030, .0011, .0026]
        elif _andar and 'ponta' in _andar: p, j = _quadro(_andar['ponta'][:, i], t), _quadro(_andar['junta'][:, i], t); e = (j - p) / np.linalg.norm(j - p); K[k] = [*(p + e * .0010), *j, .0010, .0024]
    if t >= MARCOS['trouxa_encosta'] - .5: C, raio = trouxa.bolas(); M = provisao(t); w = C @ M[:3, :3].T + M[:3, 3]; K[N:N + BOLAS] = np.concatenate([w, w, raio[:, None], raio[:, None]], 1)
    for k, (n, atraso, lado, entra, dura) in enumerate(CEDE):        # encosta por trás da crista, empurra de leve para o buraco e some
        _, _, t1, c, _ = puxadas()[n]; h = t1 + atraso
        if h <= t <= h + dura: u = (t - h) / dura; b = np.array(c['ate']); r = np.hypot(*b); e = b / r; l = np.array([-e[1], e[0]]); q = e * (r + .0035 - entra * _mole(u)) + l * lado; z = -.0012; c_r = .0002 + .0015 * _mole(u / .35) * _mole((1 - u) / .15); K[N + BOLAS + k] = [*(q - l * .0035), z, *(q + l * .0035), z, c_r, c_r]
    return K
