"""O caminho da pinça que leva a areia de volta ao buraco, no relógio da cena A (cena_a/tempo.json). Metros e segundos.
Serve à simulação da areia e a quem anima o bicho.

    gesto('pinca_D', 13.4) -> dict(ponta, rumo, inclina, fase, modo), ou None quando a pinça está livre
      ponta    meio da beira de baixo da pá: a pinça fechada, deitada de lado, encosta uns 26 mm dela na areia
      rumo     para onde ela empurra, no plano do chão (a palma fica do lado do bicho, os dedos do lado da câmera)
      inclina  graus que o alto da pinça cai para trás do rumo (deitada na entrada, mais em pé no arrasto, abre quando solta)
      fase     'vai' (por cima, pode vir de onde estiver), 'arrasta' (com peso) ou 'solta' (sobe e volta por cima)
    ponta(quem, t) -> só (ponta, rumo); também responde pela pata que assenta no fim
    provisao(t) -> matriz 4x4 da trouxa: pendurada até encostar, cede, os dedos abrem, ela tomba e para sozinha. Entre encostar e abrir, a
                   pinça segura na origem dessa matriz
Com o arquivo do andar (`usa_andar`), a simulação usa as patas de verdade; com pincas=True, também as pinças.
"""
import numpy as np
import chao, trouxa

MARCOS = chao.relogio()['marcos']
_d = chao.relogio()['dentro_de_cada_puxada']; VAI, ARRASTA = _d['vai_por_cima_ate_a_areia'], _d['entra_e_arrasta_com_peso']          # o resto do tempo é soltar e subir
# de onde, até onde (x, y), altura da beira da pá no meio do arrasto, curva do caminho. Cada puxada busca areia em outro lugar.
PUXA = (dict(de=(-.0790, .0070), ate=(-.0205, .0020), z=-.0026, curva=.06), dict(de=(.0720, -.0050), ate=(.0215, -.0015), z=-.0046, curva=.10), dict(de=(-.0580, -.0330), ate=(-.0165, -.0095), z=-.0026, curva=-.08))
ALISA = (dict(de=(.0700, .0180), ate=(-.0060, .0010), z=-.0004, curva=.14), dict(de=(-.0700, .0360), ate=(.0080, .0040), z=-.0002, curva=.16))
APERTO = dict(quem='D1', onde=(-.006, -.008), fundo=.0045)
MEIA = {'puxa': .0130, 'alisa': .0150}  # meia largura da pá
# a beira da areia recém-empurrada que cede sozinha depois que a pinça já saiu: hora, lugar (x, y) e quanto entra. Um toque que ninguém vê
CEDE = ((14.20, -.0300, .0085, .0022), (14.42, -.0315, -.0060, .0020))


def _mole(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def puxadas():
    """[(quem, começo, fim, caminho, modo)] na ordem do relógio"""
    return [(q, a, b, c, 'puxa') for (q, a, b), c in zip(MARCOS['puxadas'], PUXA)] + [(q, a, b, c, 'alisa') for (q, a, b), c in zip(MARCOS['alisa'], ALISA)]


def gesto(quem, t):
    for q, t0, t1, c, modo in puxadas():
        if q != quem or not t0 <= t <= t1: continue
        a, b = np.array(c['de']), np.array(c['ate']); lado = np.array([a[1] - b[1], b[0] - a[0]]) * c['curva']; f = (t - t0) / (t1 - t0); chega = float(chao.altura(*a, 0., parada=True)) + .0006

        def lugar(u): return a + (b - a) * u + lado * 4 * u * (1 - u)

        def rumo(u): d = (b - a) + lado * 4 * (1 - 2 * u); return d / np.linalg.norm(d)
        if f < VAI:                         # por cima: avança e desce já com a pá deitada
            u = f / VAI; w = _mole(u); p, d, z, inc, fase = a - rumo(0.) * .016 * (1 - w), rumo(0.), chega + .030 * (1 - w) ** 1.4, 48., 'vai'
        elif f < VAI + ARRASTA:             # crava na primeira parte, arrasta devagar contra o peso
            u = (f - VAI) / ARRASTA; s = .32 * u + .68 * _mole(u); p, d = lugar(s), rumo(s); z = chega + (c['z'] - chega) * _mole(s / .22) + (.0022 * _mole((s - .70) / .30) if modo == 'puxa' else 0); inc, fase = 48. - 30. * _mole(s / .35), 'arrasta'
        else:                               # solta na beira: cede um pouco para a frente, sobe e recua por cima
            u = (f - VAI - ARRASTA) / (1 - VAI - ARRASTA); z0 = c['z'] + (.0022 if modo == 'puxa' else 0); d = rumo(1.); p = lugar(1.) + d * (.0030 * _mole(u / .35) - .018 * _mole((u - .30) / .70)); z = z0 + .0035 * _mole(u / .35) + .024 * _mole((u - .25) / .75); inc, fase = 18. + 26. * _mole(u / .6), 'solta'
        return dict(ponta=np.array([p[0], p[1], z]), rumo=d, inclina=float(inc), fase=fase, modo=modo)
    return None


def ponta(quem, t):
    if quem == APERTO['quem']:
        a, b = MARCOS['pata_assenta']
        if not a - .22 <= t <= b + .20: return None
        z = .0008 + .020 * (1 - _mole((t - a + .22) / .22)) - APERTO['fundo'] * _mole((t - a) / (.45 * (b - a))) + .022 * _mole((t - b) / .20); return np.array([*APERTO['onde'], z]), np.array([0., -1.])
    g = gesto(quem, t); return None if g is None else (g['ponta'], g['rumo'])


# ---------------------------------------------------------------- a trouxa
GIRA = 1.1                              # como ela pende da pinça, em volta da vertical


def _tomba(w):
    """a trouxa encostada na areia: w = 0 em pé, com a pega em cima; w = 1 deitada"""
    C, raio = trouxa.bolas(); D = trouxa.deitada(); M = trouxa.solta(trouxa.pendurada((0, 0, 0), GIRA), w, D); R = M[:3, :3]; pe = D[:3, :3] @ C.mean(0) + D[:3, 3]
    q = C @ R.T; pega = D[:3, 3] - pe; pega = pega[:2] / (np.linalg.norm(pega[:2]) + 1e-9); q = q - q.mean(0) + [*(pe[:2] - pega * .0085 * (1 - _mole(w))), 0]                # em pé, ela se apoia do lado para onde a pega não cai
    z = float(np.max(chao.altura(q[:, 0], q[:, 1], 0., parada=True) - q[:, 2] + raio)) - .0006 - .0016 * _mole(w); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = q.mean(0) + [0, 0, z] - R @ C.mean(0); return M


def provisao(t):
    enc, (c0, c1), (s0, s1) = MARCOS['trouxa_encosta'], MARCOS['trouxa_cede_sob_a_pinca'], MARCOS['trouxa_se_acomoda_sozinha']
    if t < s0:                              # desce devagar e, ao encostar, encurta um pouco sob a pinça
        M = _tomba(0.); M[2, 3] += .030 * (1 - _mole((t - enc + .45) / .45)) ** 1.2 + (1. if t < enc - 1.2 else 0.); cede = .07 * _mole((t - c0) / (c1 - c0 - .08)); M[:3, 1] *= 1 - cede; M[2, 3] -= cede * .025; return M
    u = (t - s0) / (.62 * (s1 - s0)); v = np.clip((t - s0 - .62 * (s1 - s0)) / (.38 * (s1 - s0)), 0, 1)          # tomba acelerando, bate, volta um nada e para
    M = _tomba(.05 * u + .95 * u ** 2.8 if u < 1 else 1 - .045 * np.sin(np.pi * v) * (1 - v)); cede = .07 * (1 - _mole(u / .5)); M[:3, 1] *= 1 - cede; M[2, 3] -= cede * .025; return M


# ---------------------------------------------------------------- formas que empurram a areia na simulação
PATAS = ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4'); N_PA = 4; N = 2 * N_PA + len(PATAS); N_CEDE = len(CEDE); BOLAS = len(trouxa.bolas()[1])
_andar = None


def usa_andar(npz):
    """as oito patas saem do arquivo do andar (`ponta`, `qps`, `mundo`, `pecas`)"""
    global _andar
    nomes = [str(p) for p in npz['pecas']]; _andar = dict(qps=float(npz['qps']), ponta=np.asarray(npz['ponta'], float), junta=np.stack([np.asarray(npz['mundo'][:, nomes.index(f'pata_{p}_dactilo'), :3, 3], float) for p in PATAS], 1))


def _quadro(M, t): f = np.clip(t * _andar['qps'], 0, len(M) - 1.001); i = int(f); return M[i] + (M[i + 1] - M[i]) * (f - i)


def pa(g):
    """a pinça fechada e deitada de lado, em quatro camadas: dedo fino na ponta, mais grossa na palma, que fica do lado do bicho (+Y)"""
    p, d, m = g['ponta'], np.array([*g['rumo'], 0.]), MEIA[g['modo']]; l = np.array([-d[1], d[0], 0]); l = l if l[1] > 0 else -l; i = np.radians(g['inclina']); sobe = np.array([0, 0, np.cos(i)]) - d * np.sin(i); K = []
    for h, r0, r1 in ((0., .0014, .0030), (.0050, .0021, .0042), (.0100, .0027, .0050), (.0155, .0031, .0056)): K.append([*(p - l * m + sobe * (h + r0)), *(p + l * m + sobe * (h + r1) + [0, 0, .0010]), r0, r1])
    return np.array(K)


def capsulas(t):
    """(N + bolas da trouxa + toques, 8): duas pinças em 4 camadas, oito patas, a trouxa e os toques de `CEDE`: ponta a, ponta b, raio a, raio b. Raio 0 = fora de cena"""
    K = np.zeros((N + BOLAS + N_CEDE, 8))
    for k, quem in ((0, 'pinca_D'), (N_PA, 'pinca_E')):
        g = gesto(quem, t)
        if g: K[k:k + N_PA] = pa(g)
    for i, pata in enumerate(PATAS):
        k = 2 * N_PA + i; r = ponta(pata, t) if pata == APERTO['quem'] else None
        if r is not None: p = r[0]; K[k] = [p[0], p[1], p[2] + .0011, p[0] - .006, p[1] + .004, p[2] + .030, .0011, .0026]
        elif _andar: p, j = _quadro(_andar['ponta'][:, i], t), _quadro(_andar['junta'][:, i], t); e = (j - p) / np.linalg.norm(j - p); K[k] = [*(p + e * .0010), *j, .0010, .0024]
    if t >= MARCOS['trouxa_encosta'] - .5: C, raio = trouxa.bolas(); M = provisao(t); w = C @ M[:3, :3].T + M[:3, 3]; K[N:N + BOLAS] = np.concatenate([w, w, raio[:, None], raio[:, None]], 1)
    for k, (h, x, y, entra) in enumerate(CEDE):        # desce encostando por trás da crista e some
        if h <= t <= h + .16: u = (t - h) / .16; a = np.hypot(x, y); q = np.array([x, y]) * (1 - entra * np.sin(np.pi * u) / a); z = .0060 - .0040 * np.sin(np.pi * u); K[N + BOLAS + k] = [q[0], q[1], z, q[0], q[1], z + .010, .0016, .0016]
    return K
