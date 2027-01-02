# eventos.py: tudo o que se ouve na previa, no tempo do filme (segundos). Mudou um corte? Mexa aqui e empurre; a trilha sai de novo.
# pts = (segundo, LUFS do fundo antes de abaixar debaixo da fala); -80 = desligado. Voz em -16 LUFS.
import json
SEMENTE = 11; ABAIXA_FUNDO, ABAIXA_MUSICA, ABAIXA_BICHOS = 3., 8., 3.; FIM_ESCURO = 1.7
SILENCIO = [(43.72, 45.64)]; PARA = 1.2                                                   # a frase nova se fecha e o vento para: some em 1,2 s, primeiro o agudo e depois o corpo, como vento que cessa, e nada ate a voz voltar
PINCA = 123.7                                                                 # comeco da pinca de perto; o dedo abre .85 s depois e para de fechar 4,0 s depois (medido no clipe de 177 quadros; a LUZ vai regravar)
GRAVE = 48.12                                                                 # a nota grave so, depois de "ChatGPT"
CONCHA = 7.66                                                                 # a concha encosta na pedra (k3_pedra_larga, 0,9 s depois do corte): trocar quando o clipe chegar
ANDAR_PRAIA, ANDAR_CENA = 'andar_praia_v5.npz', 'andar_cenaA.npz'
off = -80.

def entre(a, b, v, ent=.5, sai=.5): return [(a - ent / 2, v - 45), (a - ent / 4, v - 9), (a, v - 3), (a + ent / 4, v - .7), (a + ent / 2, v), (b - sai / 2, v), (b - sai / 4, v - .7), (b, v - 3), (b + sai / 4, v - 9), (b + sai / 2, v - 45)]      # as duas pontas se cruzam em cima do corte
def curva(*p):
    "varios trechos numa linha so: (ini, fim, LUFS[, entrada, saida])"
    L = []; [L.extend([(entre(*q)[0][0] - .001, off)] + entre(*q) + [(entre(*q)[-1][0] + .001, off)]) for q in p]; return sorted(L)

FUNDOS = [
    # 00: vento seco, com rajada. Dentro da toca e o mesmo vento, mais fechado, sem corte
    dict(f='vento_seco', grave=210, cai=43.75, nota='vento da praia seca', pts=[(0, -60), (.6, -45), (1.8, -36), (4.2, -38), (6.8, -36), (9.2, -40), (11.6, -37), (13.4, -32), (15.0, -38), (16.6, -32), (18.0, -37), (18.9, -45), (22.3, -45), (23.3, -38), (26.0, -35), (28.4, -40), (31.6, -35), (33.2, -40), (35.2, -35), (37.3, -40), (39.2, -35), (41.0, -39), (43.0, -33), (43.7, -32), (45.0, -34), (45.05, off)]),
    dict(f='vento_uivo', cai=43.75, nota='o mesmo vento assobiando fino na pedra', pts=[(0, off), (1.0, -50), (2.4, -40), (4.5, -44), (8.8, -44), (11.4, -41), (13.2, -34), (15.2, -37), (16.9, -33), (18.2, -38), (18.6, -52), (22.6, -52), (23.4, -44), (26, -40), (29.6, -44), (31.9, -39), (34.3, -37), (36.5, -45), (38.2, -40), (41, -43), (43.7, -35), (45.0, -37), (45.05, off)]),
    dict(f='junco', grave=900, nota='alga seca do alto da praia mexendo na rajada', pts=[(0, off), (1.0, -58), (1.9, -46), (4.2, -56), (11.6, -54), (13.4, -41), (15.0, -52), (16.6, -42), (18.1, -54), (18.8, off), (22.9, off), (24, -58), (26, -46), (28.4, -57), (31.6, -46), (33.2, -56), (35.2, -45), (37.3, -54), (39.2, -44), (41, -53), (43, -42), (43.7, -41), (45.0, -43), (45.05, off)]),
    dict(f='cama_vento', nota='areia fina correndo rente ao chao', grave=900, pts=curva((.9, 3.16, -43, .9), (6.78, 18.38, -41, .6, .6), (29.8, 37.7, -39, .3, .3), (37.75, 45.0, -41, .3, .05))),
    dict(f='vento_seco', nota='o vento la fora, ouvido de dentro da toca', grave=160, agudo=1500, pts=curva((18.42, 22.83, -33, .6, .6))),
    dict(f='mar_longe', grave=70, nota='o mar, bem longe', pts=[(0, off), (.1, -60), (2.5, -42), (18.2, -43), (18.6, -50), (22.6, -50), (23.2, -43), (45.0, -43), (45.05, off)]),
    dict(f='vento_alto', agudo=3000, sempre=True, abaixa=0, nota='o vento parou: so o ar do lugar, quase nada, para nao virar buraco', pts=[(43.0, off), (43.1, -66), (43.9, -56), (45.7, -54), (46.3, -66), (46.4, off)]),
    dict(f='vento_alto', nota='ar quase parado debaixo de "Essa deusa e o ChatGPT"', abaixa=0, pts=[(45.6, off), (45.64, -66), (46.1, -45), (50.2, -42), (51.6, -46), (53.0, -60), (53.1, off)]),
    # 01: altura, costa, lugares vazios
    dict(f='vento_alto', nota='vento de altura sobre o mundo vazio', pts=[(48.9, off), (49.0, -66), (50.4, -47), (51.2, -40), (52.4, -35), (54.0, -33), (57.84, -34), (57.9, off), (61.2, off), (61.26, -36), (66.0, -37), (67.0, -40), (73.0, -41), (73.5, -43), (74.3, -60), (74.4, off), (112.2, off), (112.3, -55), (113.2, -38), (117.2, -38), (118.6, -44), (119.6, -62), (119.7, off)]),
    dict(f='cama_mar_pedrinha', grave=110, nota='mar perto, olho do caranguejo', pts=curva((57.9, 59.0, -31, .06, .06))),
    dict(f='vento_neve', nota='vento frio, olho do pinguim', pts=curva((59.0, 59.933, -31, .06, .06))),
    dict(f='agua_fundo', calma=.6, nota='dentro da agua, olho do polvo', pts=curva((59.933, 61.233, -32, .06, .4))),
    dict(f='cama_mar_perto', grave=110, nota='costa vista em voo baixo', pts=curva((61.233, 66.8, -34, .4, 1.6))),
    dict(f='cama_mar', grave=110, nota='visto do alto: o mar longe', pts=curva((73.5, 78.75, -37, 1.0, .5), (93.87, 96.34, -36, .05, .05))),
    dict(f='cama_mar_perto', grave=110, calma=.6, nota='o olho fechou: o mundo mais perto e mais nitido', pts=curva((78.72, 80.733, -32, .5), (96.50, 101.033, -32, .5, 1.0))),
    dict(f='junco', nota='campo de junco vazio', agudo=7000, pts=curva((80.733, 85.933, -33))),
    dict(f='floresta', grave=120, agudo=5500, nota='mata vazia, ar umido', pts=curva((85.933, 93.867, -38))),
    dict(f='floresta_vento', grave=120, nota='vento que sobe e desce nas copas', pts=curva((85.933, 93.867, -33))),
    dict(f='mar_longe', grave=70, nota='o mar la embaixo da mata', pts=curva((85.933, 93.867, -38))),
    dict(f='cama_mar_perto', grave=110, calma=.6, nota='sol nascendo na praia vazia', pts=curva((101.033, 107.133, -32, 1.0, .6))),
    dict(f='agua_grave', nota='o peso da agua em volta', pts=curva((59.933, 61.233, -34, .06, .4), (107.133, 113.0, -38, .5, .8))),
    dict(f='agua_fundo', calma=.75, nota='recife raso, dentro da agua', pts=curva((107.133, 112.0, -35, .5, .6))),
    # 02 e 03: a praia do Taru, um lugar so: o fundo nunca some, so respira nas passagens por preto
    dict(f='cama_mar', grave=110, nota='mar aberto', pts=[(115.9, off), (116.0, -60), (117.3, -42), (118.6, -35), (129.2, -36), (129.9, -38), (130.6, -38), (150, -37), (156.3, -33)]),
    dict(f='cama_mar_perto', grave=110, nota='ondas pequenas', pts=[(115.9, off), (116.0, -60), (117.3, -41), (118.8, -33), (120.7, -34), (121.1, -33), (123.6, -33), (124.1, -36), (129.3, -36), (129.9, -38), (130.8, -37), (149.5, -36), (152, -40), (154, -50), (156.3, -50)]),
    dict(f='cama_vento', nota='vento fraco na areia', pts=[(116.4, off), (116.5, -60), (118.6, -41), (129.3, -41), (129.9, -43), (130.8, -38), (149, -38), (152, -44), (156.3, -50)]),
    dict(f='mar_longe', grave=70, nota='a camera sobe: a praia inteira', pts=[(149.8, off), (150.4, -48), (153.6, -36), (156.2, -34)]),
    dict(f='vento_alto', nota='a camera sobe: o ar do alto', pts=[(150.6, off), (151.2, -50), (154.4, -41), (156.2, -39)]),
]

RECEITAS = {
    'passo':        [('pata_areia', -1, 0, (-1, 3)), ('pedrinha', -14, 0, (-2, 3))],
    'passo_perto':  [('pata_areia', 0, 0, (-4, 0)), ('pata_pedra', -13, 0, (-4, 0)), ('pata_peso', -12, 0, (-2, 1))],
    'concha_pousa': [('pedrinha', 7, 0, (-5, -3)), ('concha_pedra', 4, .004, (-5, -4)), ('pedrinha', -3, .09, (-3, -1)), ('pata_pedra', -2, .002, (-4, -2)), ('casca_raspa', -14, .03, (-5, -3))],
    'pinca_solta':  [('casca_raspa', -8, 0, (-2, 0)), ('casca_estalo', -9, .07, (-1, 1))],
    'alga_rola':    [('alga_estala', -6, 0, (-1, 2)), ('alga_seca', -12, .03, (0, 2))],
    'fiapo':        [('alga_estala', -6, 0, (0, 3))],
    'come':         [('casca_estalo', -8, 0, (1, 4)), ('casca_raspa', -12, .05, (1, 4))],
    'corpo_mexe':   [('casca_raspa', -9, 0, (-4, -2)), ('areia_cai', -12, .06, (0, 1))],
    'palpebra_fecha': [('palpebra_fecha', -5, 0, (-4, -3))],
    'palpebra_abre':  [('palpebra_abre', -6, 0, (-3, -2))],
    'nota_grave':   [('baixo', -5, 0, (0, 0)), ('baixo_fundo', -6, 0, (0, 0)), ('tambor', -16, .06, (0, 0))],
    'batida':       [('tambor', -5, 0, (0, 0))],
    'onda_fundo':   [('onda_areia', 0, 0, (-1, 0))],
}
FORA = {'547897', '506687'}                                                    # patas de barata e garra de bicho desconhecido: nenhum bicho fora dos tres povos, nem por baixo
# patas com movimento gravado: areia molhada perto da agua, areia seca depois
RECEITAS_PATA = {'toque': [('pata_areia', -3, 0, (-2, 2)), ('pata_pedra', -16, 0, (-4, 0)), ('pata_peso', -20, 0, (-1, 3))], 'toque_molhado': [('pata_areia', -3, 0, (-3, -1)), ('pata_molhada', -11, 0, (-3, 0)), ('pata_pedra', -14, 0, (-3, 0)), ('pata_peso', -17, 0, (-1, 2))]}
# Cena A: areia umida da cova, tomadas que se alternam, e parte dos movimentos sem som nenhum
RECEITAS_CENA = {
    'toque':        [('pata_areia', -4, 0, (-3, 1)), ('pata_molhada', -9, 0, (-3, 0)), ('pata_peso', -19, 0, (-1, 2))],
    'solta':        [('pata_raspa', -12, 0, (-3, 0))],
    'puxa_entra':   [('areia_entra', -8, 0, (-3, 0))],
    'puxa_arrasta': [('areia_umida_puxa', -3, 0, (-2, 1)), ('areia_entra', -12, .3, (-4, -1)), ('areia_cai', -17, .12, (-2, 0))],
    'puxa_solta':   [('areia_umida_solta', -8, 0, (-2, 1)), ('areia_cai', -9, .06, (-2, 0))],
    'alisa':        [('areia_umida_alisa', -9, 0, (-1, 2))],
}
PULA_PRAIA = dict(solta=.45, toque=.12); PULA_CENA = dict(toque=.30, solta=.65, auto=.6, gestos=dict(puxa_entra={1}, puxa_solta={2}, alisa={1}, areia_escorre={0, 2}))

T = lambda ev, t, **k: dict(ev=ev, T=t, **k)
TOQUES = [
    T('concha_pousa', CONCHA, pan=.05, db=-5, longe=.12, nota='a concha encosta na pedra'), T('pinca_solta', CONCHA + .42, pan=.15, db=-5, nota='a pinca larga a concha'), T('passo_perto', CONCHA + .75, pan=.25, db=-3), T('passo_perto', CONCHA + .93, pan=.3, db=-4), T('passo_perto', CONCHA + 1.06, pan=.35, db=-5),
    *[T('alga_rola', x, pan=p, longe=.25, db=d, nota='alga seca rolando no vento') for x, p, d in ((13.35, -.7, -3), (13.62, -.6, -5), (14.5, -.35, -2), (14.68, -.3, -6), (15.9, .05, -4), (16.15, .12, -3), (16.3, .16, -7), (17.4, .5, -6))],
    T('corpo_mexe', 20.7, pan=.3, db=-3, nota='o doente se mexe na toca'),
    *[T('come', x, pan=p, longe=.3, db=1, nota='bichos parados, casca encostando') for x, p in ((23.6, .3), (24.6, -.5), (25.7, .1), (27.2, .4), (28.3, -.6))],
    *[T(ev, x, pan=p, longe=.05, db=d, nota='rente ao chao, junto do doente') for ev, x, p, d in (('corpo_mexe', 30.1, -.2, -1), ('come', 31.2, .3, -1), ('passo_perto', 32.25, .35, -4), ('passo_perto', 32.41, .3, -5), ('come', 33.75, -.15, -2), ('corpo_mexe', 34.35, -.2, -3), ('passo_perto', 35.6, .4, -6), ('come', 36.2, .25, -2))],
    T('palpebra_fecha', 36.92, pista='fixos', nota='o olho da deusa fecha'),
    *[T('fiapo', x, pan=p, db=d, nota='fiapo de alga na concha') for x, p, d in ((38.35, .1, -2), (38.95, .05, -5), (39.9, .1, -3), (41.3, .0, -4), (42.35, .1, -3), (43.2, .05, -2))],
    T('nota_grave', GRAVE, pista='fixos', nota='uma nota grave so, depois de ChatGPT'),
    T('palpebra_abre', 51.0, pista='fixos', db=-2, nota='o olho abre sobre o mundo'),
    T('batida', 57.9, pista='fixos', nota='batida do ChatGPT'), T('batida', 59.0, pista='fixos', nota='batida do Gemini'), T('batida', 59.933, pista='fixos', nota='batida do Claude'),
    T('come', 58.25, db=2, nota='a boca do caranguejo'),
    T('onda', 63.9, db=-3, nota='onda da costa, no alto'),
    T('palpebra_abre', 76.78, pista='fixos', nota='o olho abre'), T('palpebra_fecha', 78.69, pista='fixos', nota='o olho fecha'),
    *[T('come', x, pan=p, db=-1, nota='agora da para ouvir') for x, p in ((79.0, -.3), (79.65, .35), (80.2, 0.))],
    T('palpebra_abre', 93.95, pista='fixos', nota='o olho abre'), T('palpebra_fecha', 96.34, pista='fixos', nota='o olho fecha'),
    *[T('come', x, pan=p, db=d, nota='comem, sem olhar para a lente') for x, p, d in ((96.9, -.5, 0), (97.3, .3, -2), (98.1, -.45, 0), (98.9, -.5, 1), (99.35, .4, -1), (99.9, -.5, 0), (100.45, .35, -2))],
    T('onda', 102.85, db=-4, nota='onda do sol nascendo'), T('espuma', 104.6, db=-4, dur=2.4),
    T('onda', 118.97, db=-9, nota='onda que sobe ate o Taru e volta'), T('espuma', 120.9, db=-5, dur=2.), T('onda', 123.12, db=-9, pan=-.2, nota='a onda chega na marca da pata'), T('espuma', 124.2, db=-11, dur=2.),
    T('pinca_abre', PINCA + .85, db=1, pan=.05, nota='a pinca abre'), T('pinca_mexe', PINCA + 1.75, db=-1, pan=.05), T('pinca_mexe', PINCA + 2.9, db=0, pan=.05), T('pinca_fecha', PINCA + 4.0, db=-2, pan=.05, nota='a pinca fecha'), T('pinca_mexe', PINCA + 4.75, db=-3, pan=.05),
    T('onda_fundo', 143.0, db=-12, longe=.3, pan=-.5, nota='onda longe'), T('onda_fundo', 149.6, db=-10, longe=.25, pan=-.4, nota='onda longe'), T('onda', 154.3, db=-8, pan=-.2, nota='a praia inteira respira'),
]
PASSOS = [
    dict(de=.5, ate=3.16, db=(-6, -1, -4), pan=(.5, .25), longe=(.6, .45), nota='primeiro caranguejo chegando'), dict(de=.5, ate=3.16, db=(-8, -4), pan=(.75, .45), longe=(.7, .55), nota='segundo caranguejo chegando'),
    dict(de=6.8, ate=7.3, db=(-3, -6), pan=(.3, .15), longe=(.1, .05), nota='chega junto da pedra'),
    dict(de=9.05, ate=14.6, db=(-1, -10), pan=(.2, .5), longe=(.25, 1.), nota='vao embora'), dict(de=9.05, ate=14.0, db=(-4, -12), pan=(.4, .65), longe=(.35, 1.), nota='vao embora'),
    dict(de=78.85, ate=80.7, db=(-7, -6), pan=(-.6, -.2), longe=(.2, .15), nota='o olho fechou: as patas aparecem'),
    dict(de=96.63, ate=98.3, db=(-8, -10), pan=(.6, .8), longe=(.35, .5), nota='um anda ao fundo'),
    dict(de=98.2, ate=101.0, ev='passo_perto', db=(-12, -7, -7, -12), pan=(-.9, -.2, .3, .95), longe=(.4, .03, .03, .4), nota='um passa perto da lente'),
]
RECORTE_PRAIA = [(1.367, 4.667, 117.533), (6.367, 9.234, 120.833)]; GANHO_PRAIA = (-4., 0.); GANHO_CENA = (-5.5, -1.5); AR = .42   # parte do som dos bichos que volta do lugar (chao e pedra em volta), para nao soar colado
def planos_praia(W):
    import math
    def p(x, y, h, gira, desce, mm): g, q = math.radians(gira), math.radians(desce); return [x, y, h], [x + math.sin(g) * math.cos(q), y + math.cos(g) * math.cos(q), h - math.sin(q)], 2 * math.degrees(math.atan(24.89 / 2 / mm))
    (a0, v0, c), (a1, v1, _) = p(-.05, .13, .155, -2.2, 11.6, 21), p(.02, .175, .15, -.2, 11.4, 21); L = [dict(ini=0, fim=6.0, pos=a0, alvo=v0, pos_fim=a1, alvo_fim=v1, campo=c)]
    def b(k): x, y = .222 + .06 * k, .6; d, e, g = .262 - .028 * k, math.radians(24 + 16 * k), math.radians(10 + 3 * k); return [x - d * math.cos(e) * math.sin(g), y - d * math.cos(e) * math.cos(g), d * math.sin(e) - .005], [x, y, -.005]
    (p0, q0), (p1, q1) = b(0), b(1); L.append(dict(ini=6.0, fim=99., pos=p0, alvo=q0, pos_fim=p1, alvo_fim=q1, campo=2 * math.degrees(math.atan(24.89 / 2 / 30)))); L[1]['fim'] = 9.95; json.dump(L, open(W + '/planos_praia.json', 'w')); return W + '/planos_praia.json'
MUSICA = json.load(open(__file__.rsplit('/', 1)[0] + '/musica.json'))
TOQUES += [T('areia_funda', 109.0, db=-8, pan=.2, nota='areia mexida pela agua no recife')]; RECEITAS['areia_funda'] = [('areia_funda', 0, 0, (-1, 0))]
