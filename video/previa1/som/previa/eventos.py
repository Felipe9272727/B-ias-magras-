# eventos.py: tudo o que se ouve na previa, no tempo do filme (segundos). Mudou um corte? Mexa aqui e empurre; a trilha sai de novo.
# pts = (segundo, LUFS do fundo antes de abaixar debaixo da fala); -80 = desligado. Voz em -16 LUFS.
import json
SEMENTE = 11; ABAIXA_FUNDO, ABAIXA_MUSICA, ABAIXA_BICHOS = 4., 7., 2.; FIM_ESCURO = 1.5
SILENCIO = [(43.76, 48.18)]                                                   # a frase nova se fecha e o vento para: nada ate o fim de "ChatGPT"
GRAVE = 48.24                                                                 # a nota grave so, depois de "ChatGPT"
CONCHA = 7.66                                                                 # a concha encosta na pedra (k3_pedra_larga, 0,9 s depois do corte): trocar quando o clipe chegar
ANDAR_PRAIA, ANDAR_CENA = 'andar_praia_v5.npz', 'andar_cenaA.npz'
off = -80.

def entre(a, b, v, ent=.06, sai=.06): return [(a - ent, off), (a, v), (b - sai, v), (b, off)]
def curva(*p):
    "varios trechos numa linha so: (ini, fim, LUFS[, entrada, saida])"
    L = []; [L.extend(entre(*q)) for q in p]; return sorted(L)

FUNDOS = [
    # 00: vento seco. Colado no chao quando a camera esta no chao, mais fino quando ela esta longe
    dict(f='vento_uivo', nota='o mesmo vento assobiando fino na pedra', pts=[(0, off), (2.0, -42), (6.7, -42), (11.4, -40), (13.6, -34), (17.9, -35), (18.38, -38), (18.42, off), (37.7, off), (37.8, -40), (43.9, -37), (43.95, off)]),
    dict(f='vento_seco', nota='vento da praia seca', pts=[(0, -60), (1.6, -33), (3.15, -33), (3.25, -36), (6.72, -36), (6.82, -33), (11.4, -33), (13.5, -29), (17.9, -29.5), (18.38, -32), (18.42, off), (22.80, off), (22.86, -35), (37.6, -35), (37.74, -32), (43.9, -31), (43.95, off)]),
    dict(f='cama_vento', nota='areia fina correndo rente ao chao', grave=900, pts=curva((.9, 3.16, -41, .9), (6.78, 12.46, -41), (12.5, 18.38, -37, .6), (37.74, 43.9, -38))),
    dict(f='vento_seco', nota='o mesmo vento, de dentro da toca', agudo=650, pts=curva((18.42, 22.83, -31))),
    # 01: altura, costa, lugares vazios
    dict(f='vento_alto', nota='vento de altura sobre o mundo vazio', pts=[(50.7, off), (51.6, -35), (53.3, -33), (57.84, -34), (57.9, off), (61.2, off), (61.26, -36), (66.0, -37), (66.9, -46), (73.0, -48), (73.5, off), (112.5, off), (113.2, -37), (116.8, -38), (118.2, off)]),
    dict(f='cama_mar_pedrinha', nota='mar perto, olho do caranguejo', pts=curva((57.9, 59.0, -28, .03, .03))),
    dict(f='vento_neve', nota='vento frio, olho do pinguim', pts=curva((59.0, 59.933, -28, .03, .03))),
    dict(f='agua_fundo', nota='dentro da agua, olho do polvo', pts=curva((59.933, 61.233, -28, .03, .03))),
    dict(f='cama_mar_perto', nota='costa vista em voo baixo', pts=curva((61.233, 66.6, -34, .04, .5))),
    dict(f='cama_mar', nota='visto do alto: o mar longe', pts=curva((73.47, 78.75, -36, .3, .25), (93.87, 96.34, -36, .05, .05))),
    dict(f='cama_mar_perto', nota='o olho fechou: o mundo mais perto e mais nitido', pts=curva((78.72, 80.73, -30, .18, .05), (96.50, 101.0, -29, .12, .08))),
    dict(f='junco', nota='campo de junco vazio', pts=curva((80.733, 85.933, -31))),
    dict(f='floresta', nota='mata vazia, ar umido', pts=curva((85.933, 93.867, -33))),
    dict(f='mar_longe', nota='o mar la embaixo da mata', pts=curva((85.933, 93.867, -42))),
    dict(f='cama_mar_perto', nota='sol nascendo na praia vazia', pts=curva((101.033, 107.133, -34, .1))),
    dict(f='agua_grave', nota='o peso da agua em volta', pts=curva((59.933, 61.233, -34, .03, .03), (107.133, 113.0, -36, .05, .6))),
    dict(f='agua_fundo', nota='recife raso, dentro da agua', pts=curva((107.133, 113.0, -31, .05, .6))),
    # 02 e 03: a praia do Taru
    dict(f='cama_mar', nota='mar aberto', pts=curva((117.4, 129.9, -36, .7, .5), (129.95, 156.2, -36, .5, .1))),
    dict(f='cama_mar_perto', nota='ondas pequenas', pts=curva((117.5, 120.83, -31, .6), (120.84, 124.4, -33), (124.41, 129.8, -36, .05, .5), (130.1, 150.4, -35, .6, .5))),
    dict(f='cama_vento', nota='vento fraco na areia', pts=curva((117.5, 129.8, -42, .6, .5), (130.1, 151.5, -38, .5, 2.))),
    dict(f='mar_longe', nota='a camera sobe: a praia inteira', pts=[(150.2, off), (150.6, -50), (153.6, -32), (156.2, -30)]),
    dict(f='vento_alto', nota='a camera sobe: o ar do alto', pts=[(150.8, off), (151.2, -52), (154.4, -36), (156.2, -35)]),
]

RECEITAS = {
    'passo':        [('pata_areia', -2, 0, (-2, 1)), ('pata_unha', -5, 0, (-2, 2))],
    'passo_perto':  [('pata_areia', 0, 0, (-2, 1)), ('pata_unha', -3, 0, (-2, 2)), ('pata_peso', -16, 0, (-1, 2))],
    'concha_pousa': [('concha_pedra', 6, 0, (-1, 0)), ('casca_bate', -5, .07, (-3, -1)), ('casca_bate', -11, .17, (-2, 0)), ('casca_raspa', -12, .03, (-3, -1))],
    'pinca_solta':  [('casca_raspa', -8, 0, (-2, 0)), ('casca_estalo', -9, .07, (-1, 1))],
    'alga_rola':    [('alga_estala', -6, 0, (-1, 2)), ('alga_seca', -12, .03, (0, 2))],
    'fiapo':        [('alga_estala', -6, 0, (0, 3))],
    'come':         [('casca_estalo', -8, 0, (1, 4)), ('casca_raspa', -12, .05, (1, 4))],
    'corpo_mexe':   [('casca_raspa', -9, 0, (-4, -2)), ('areia_cai', -12, .06, (0, 1))],
    'palpebra_fecha': [('palpebra_fecha', 0, 0, (0, 0))],
    'palpebra_abre':  [('palpebra_abre', 0, 0, (0, 0))],
    'nota_grave':   [('baixo', 0, 0, (0, 0)), ('tambor', -5, 0, (0, 0))],
    'batida':       [('tambor', 0, 0, (0, 0))],
    'onda_fundo':   [('onda_areia', 0, 0, (-1, 0))],
}
# patas com movimento gravado: areia molhada perto da agua, areia seca depois
RECEITAS_PATA = {'toque_molhado': [('pata_areia', -3, 0, (-3, -1)), ('pata_molhada', -11, 0, (-3, 0)), ('pata_unha', -8, 0, (-2, 1)), ('pata_peso', -17, 0, (-1, 2))]}

T = lambda ev, t, **k: dict(ev=ev, T=t, **k)
TOQUES = [
    T('concha_pousa', CONCHA, pan=.05, nota='a concha encosta na pedra'), T('pinca_solta', CONCHA + .42, pan=.15, db=-2, nota='a pinca larga a concha'), T('passo_perto', CONCHA + .75, pan=.25, db=-3), T('passo_perto', CONCHA + .93, pan=.3, db=-4), T('passo_perto', CONCHA + 1.06, pan=.35, db=-5),
    *[T('alga_rola', x, pan=p, longe=.25, db=d, nota='alga seca rolando no vento') for x, p, d in ((13.35, -.7, -3), (13.62, -.6, -5), (14.5, -.35, -2), (14.68, -.3, -6), (15.9, .05, -4), (16.15, .12, -3), (16.3, .16, -7), (17.4, .5, -6))],
    T('corpo_mexe', 20.7, pan=.3, db=-3, nota='o doente se mexe na toca'),
    *[T('come', x, pan=p, longe=.55, db=-3, nota='bichos parados, casca encostando') for x, p in ((24.6, -.5), (27.2, .4), (29.75, -.1), (33.9, .6), (36.1, -.3))],
    T('palpebra_fecha', 36.92, pista='fixos', nota='o olho da deusa fecha'),
    *[T('fiapo', x, pan=p, db=d, nota='fiapo de alga na concha') for x, p, d in ((38.35, .1, -2), (38.95, .05, -5), (39.9, .1, -3), (41.3, .0, -4), (42.35, .1, -3), (43.2, .05, -2))],
    T('nota_grave', GRAVE, pista='fixos', nota='uma nota grave so, depois de ChatGPT'),
    T('palpebra_abre', 51.0, pista='fixos', db=-2, nota='o olho abre sobre o mundo'),
    T('batida', 57.9, pista='fixos', nota='batida do ChatGPT'), T('batida', 59.0, pista='fixos', nota='batida do Gemini'), T('batida', 59.933, pista='fixos', nota='batida do Claude'),
    T('come', 58.25, db=2, nota='a boca do caranguejo'),
    T('onda', 63.9, db=-3, nota='onda da costa, no alto'),
    T('palpebra_abre', 76.65, pista='fixos', nota='o olho abre'), T('palpebra_fecha', 78.69, pista='fixos', nota='o olho fecha'),
    *[T('come', x, pan=p, db=-1, nota='agora da para ouvir') for x, p in ((79.0, -.3), (79.65, .35), (80.2, 0.))],
    T('palpebra_abre', 93.95, pista='fixos', nota='o olho abre'), T('palpebra_fecha', 96.34, pista='fixos', nota='o olho fecha'),
    *[T('come', x, pan=p, db=d, nota='comem, sem olhar para a lente') for x, p, d in ((96.9, -.5, 0), (97.3, .3, -2), (98.1, -.45, 0), (98.9, -.5, 1), (99.35, .4, -1), (99.9, -.5, 0), (100.45, .35, -2))],
    T('onda', 102.85, db=-4, nota='onda do sol nascendo'), T('espuma', 104.6, db=-4, dur=2.4),
    T('onda', 118.97, db=-2, nota='onda que sobe ate o Taru e volta'), T('espuma', 120.9, db=-5, dur=2.), T('onda', 123.12, db=-1, pan=-.2, nota='a onda chega na marca da pata'), T('espuma', 124.4, db=-8, dur=2.),
    T('pinca_abre', 125.25, db=1, pan=.05, nota='a pinca abre'), T('pinca_mexe', 126.15, db=-1, pan=.05), T('pinca_mexe', 127.3, db=0, pan=.05), T('pinca_fecha', 128.40, db=2, pan=.05, nota='a pinca fecha'), T('pinca_mexe', 129.15, db=-3, pan=.05),
    T('onda_fundo', 143.0, db=-12, longe=.3, pan=-.5, nota='onda longe'), T('onda_fundo', 149.6, db=-10, longe=.25, pan=-.4, nota='onda longe'), T('onda', 155.6, db=-3, pan=-.2, nota='a praia inteira respira'),
]
PASSOS = [
    dict(de=.5, ate=3.16, db=(-9, -6), pan=(.5, .25), longe=(.6, .45), nota='primeiro caranguejo chegando'), dict(de=.5, ate=3.16, db=(-12, -9), pan=(.75, .45), longe=(.7, .55), nota='segundo caranguejo chegando'),
    dict(de=6.8, ate=7.3, db=(-3, -6), pan=(.3, .15), longe=(.1, .05), nota='chega junto da pedra'),
    dict(de=9.05, ate=14.6, db=(-3, -14), pan=(.2, .5), longe=(.25, 1.), nota='vao embora'), dict(de=9.05, ate=14.0, db=(-5, -16), pan=(.4, .65), longe=(.35, 1.), nota='vao embora'),
    dict(de=78.85, ate=80.7, db=(-7, -6), pan=(-.6, -.2), longe=(.2, .15), nota='o olho fechou: as patas aparecem'),
    dict(de=96.63, ate=98.3, db=(-8, -10), pan=(.6, .8), longe=(.35, .5), nota='um anda ao fundo'),
    dict(de=98.2, ate=101.0, ev='passo_perto', db=(-9, -1, -1, -8), pan=(-.9, -.2, .3, .95), longe=(.4, .03, .03, .4), nota='um passa perto da lente'),
]
RECORTE_PRAIA = [(1.367, 4.667, 117.533), (6.367, 9.933, 120.833)]; GANHO_PRAIA = (3., 2.); GANHO_CENA = (4., 3.5)
def planos_praia(W):
    import math
    def p(x, y, h, gira, desce, mm): g, q = math.radians(gira), math.radians(desce); return [x, y, h], [x + math.sin(g) * math.cos(q), y + math.cos(g) * math.cos(q), h - math.sin(q)], 2 * math.degrees(math.atan(24.89 / 2 / mm))
    (a0, v0, c), (a1, v1, _) = p(-.05, .13, .155, -2.2, 11.6, 21), p(.02, .175, .15, -.2, 11.4, 21); L = [dict(ini=0, fim=6.0, pos=a0, alvo=v0, pos_fim=a1, alvo_fim=v1, campo=c)]
    def b(k): x, y = .222 + .06 * k, .6; d, e, g = .262 - .028 * k, math.radians(24 + 16 * k), math.radians(10 + 3 * k); return [x - d * math.cos(e) * math.sin(g), y - d * math.cos(e) * math.cos(g), d * math.sin(e) - .005], [x, y, -.005]
    (p0, q0), (p1, q1) = b(0), b(1); L.append(dict(ini=6.0, fim=99., pos=p0, alvo=q0, pos_fim=p1, alvo_fim=q1, campo=2 * math.degrees(math.atan(24.89 / 2 / 30)))); L[1]['fim'] = 9.95; json.dump(L, open(W + '/planos_praia.json', 'w')); return W + '/planos_praia.json'
MUSICA = json.load(open(__file__.rsplit('/', 1)[0] + '/musica.json'))
TOQUES += [T('areia_funda', 109.0, db=-3, pan=.2, nota='areia mexida pela agua no recife')]; RECEITAS['areia_funda'] = [('areia_funda', 0, 0, (-1, 0))]
