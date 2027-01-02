"""Quem aparece em cada plano da abertura, onde fica e o que faz. Tudo no eixo do lugar (lugar.py): a = direita, b = frente."""
import math
import numpy as np
import lugar as L
QUADROS = dict(k3_pedra_chegam=95, k3_toca_doente=108, k3_pedra_larga=68, k3_pedra_costas=103, k3_pedra_toca=178, k3_pedra_toca_b=183, k3_pedra_de_dentro=133, k3_ensina_cima=212, k3_ensina_baixo=241, k3_concha_perto=216, k0_olho=33, k0_de_cima=218, k0_de_cima_b=83, k0_do_chao=132)
CONCHA_NA_PEDRA = ('k3_pedra_toca', 'k3_pedra_toca_b', 'k3_pedra_de_dentro', 'k3_concha_perto', 'k3_pedra_costas')          # planos em que ela já está lá
RECOLHIDA = dict(E=dict(pos=(.006, -.066, .004), rumo=(-.72, -.60, -.34)), D=dict(pos=(.008, -.064, .002), rumo=(-.74, -.58, -.34)))


def concha_na_pedra(L):
    x, y = L.mundo(*L.CONCHA); g = math.radians(28.); M = np.eye(4); M[:3, :3] = [[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]]; M[:3, 3] = x, y, L.nivel_pedra() - .0006; return M


def concha_no_chao(L, em):
    import costa as C; x, y = L.mundo(*em); M = concha_na_pedra(L); M[:3, 3] = x, y, float(C.altura(np.array(x), np.array(y))) - .0030; return M


def gira(a, b, g=40.):
    """o plano do olho inteiro virado para o lado do sol (ele vem de a negativo): de frente para a lente, a cara ficava toda na sombra"""
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return a * c + b * s, b * c - a * s
def doente():
    """deitado na boca da toca: barriga no chão, patas recolhidas, pinças juntas; só respira e, uma vez, mexe uma pata"""
    a, b = L.TOCA - L.M * .020; return dict(quem='doente', chao=L.piso, plano=dict(inicio=L.mundo(a, b), rumo=L.giro(*L.M) + 7., alto=.0262, abre=(.70, .74), assimetria=.5, semente=5, pinca=RECOLHIDA, gestos=[dict(o='corpo', t=.9, dur=.7, para=(0, 0, -.0012, 1.5, -2., 0)), dict(o='corpo', t=2.3, dur=.9, para=(0, 0, 0, 0, 0, 0)), dict(o='recolhe_olho', t=1.7, olho='D', dur=.3)]))


ANDANDO = dict(alto=.0385, longe=.975, recua2=.004, ordem=.007, dobra_no_ar=.16, vao=.0080, teto=dict(D=.058, E=.062), casco_pesa=dict(cede=(.95, .75, 15.), rola=(.75, .75, 340.), sobe=(4.6, .5, .0068), tranco=(.9, .8, 3.)))          # o jeito de andar da v23/v24 da cena A
LEVA = dict(pos=(.012, -.090, .0250), rumo=(-.30, -.94, -.12), topo=(0., -.12, .99), abre=7.)      # a pinça E segura a concha pela beira, na frente do corpo
MAO_D = dict(pos=(.016, -.074, .0225), rumo=(-.74, -.66, -.06))
def arrancadas(v, de, ate, k):
    """velocidade em arrancadas, como nos vídeos: sobe depressa, cai depressa, nunca zera. v = média em m/s"""
    g = np.random.default_rng(k); t, L_ = de, []
    while t < ate: L_ += [(t, v * .55), (t + .20, v * (1.45 + .35 * g.random())), (t + .42, v * .62)]; t += .62 + .25 * g.random()
    return [q for q in L_ if q[0] < ate] + [(ate + .01, v * .6)]
def anda_de(a, b, v, de, ate, k): d = np.array(b, float) - a; d = d / np.hypot(*d); return [dict(perfil=arrancadas(v, de, ate, k), rumo=tuple(d[0] * L.U + d[1] * L.F), ate=L.mundo(*b), varia=.12, passo=.85)]


GENTE_K0 = ((-.02, .03, 20.), (-.245, .120, 75.), (-.215, -.150, 140.), (.190, -.140, 200.), (.255, .110, 300.), (.045, .245, 350.), (-.430, -.040, 100.), (.420, -.085, 250.), (-.030, -.245, 165.), (-.420, .225, 50.))          # a, b, para onde olha
def vira(g): return L.giro(math.sin(math.radians(g)), -math.cos(math.radians(g)))          # 0 = de cara para a câmera, 90 = para a direita
def olha_lente(quem, k):
    """os dois olhos se inclinam para trás: é a lente, lá em cima, que ele olha; não solta mais"""
    g = np.random.default_rng(700 + k); f = .6 if quem == 'doente' else 1.; return [dict(o='mira', t=-.35 + .1 * g.random(), olho=o, para=(float(-15. * f + g.normal(0, 1.5)), float(g.normal(0, 2.))), dur=.2) for o in 'ED']
def de_pe(quem, a, b, rumo, k, lente=False, qual='k3'):
    """parado e vivo: respira, troca o peso, ajeita uma pata de vez em quando; cada um na sua hora"""
    g = np.random.default_rng(800 + k); G = olha_lente(quem, k) if lente else []; t = .6 + 2.5 * g.random(); G.append(dict(o='corpo', t=-.35, dur=.3, para=(0, 0, 0, float(g.normal(0, 1.)), 9. if lente else 0., 0)))
    while t < 15.:
        q = g.random()
        if q < .40: G.append(dict(o='pata', t=t, pata=str(g.choice(['E2', 'E3', 'E4', 'D2', 'D3', 'D4'])), para=(float(g.normal(0, .005)), float(g.normal(0, .004)))))
        elif q < .75: G.append(dict(o='corpo', t=t, dur=.5, para=(float(g.normal(0, .0012)), 0., float(g.normal(-.0005, .0008)), float(g.normal(0, 1.4)), 9. if lente else 0., float(g.normal(0, 1.5)))))
        else: G.append(dict(o='cesto', t=t, abre=.006))
        t += 1.6 + 3.2 * g.random()
    def mao(baixa):                                                     # cada bicho com as pinças do seu jeito: mais abertas, mais à frente, uma erguida
        p, r = np.array(MAO_D['pos']) + (g.uniform(-.005, .010), g.uniform(-.010, .006), 0. if baixa else g.uniform(.002, .016)), np.array(MAO_D['rumo']) + (g.uniform(-.10, .30), g.uniform(-.25, .10), g.uniform(-.14, .10)); return dict(pos=tuple(map(float, p)), rumo=tuple(map(float, r)), abre=float(g.choice([2., 5., 9., 15.])))
    q = g.random(); mE, mD = mao(q < .6), mao(q > .4); u = 1. + 5. * g.random(); d = 'E' if g.random() < .5 else 'D'; m = dict(E=mE, D=mD)[d]; G += [dict(o='pose', t=u, pinca=d, dur=.55, pos=(m['pos'][0] - .004, m['pos'][1] - .004, m['pos'][2] + .007), abre=12.), dict(o='pose', t=u + .9 + g.random(), pinca=d, dur=.8, pos=m['pos'], abre=m['abre'])]; c = g.uniform(.84, .98)
    return dict(quem=quem, chao=None, plano=dict(alto=float(.0330 + .006 * g.random()), inicio=L.mundo(a, b, qual), rumo=rumo, semente=k, abre=(float(c), float(c + .04)), assimetria=float(.3 * g.random()), pinca=dict(E=mE, D=mD), gestos=sorted(G, key=lambda x: x['t'])))
def vive(a, b, rumo, k):
    """cuidando da vida: uns comem da areia, dois andam uns passos, os outros se ajeitam; ninguém olha para a lente"""
    i = k - 60; p = de_pe('castanho', a, b, rumo, k, False, 'k0')
    if i in (0, 4, 7): p['plano']['gestos'] = [dict(o='mira', t=-.35, olho=o, para=(13., 0.), dur=.3) for o in 'ED'] + [dict(o='come', t=-.35 + .3 * i / 7, pinca='D' if i else 'E', vezes=5)]
    elif i in (1, 9): x = math.radians(rumo); d = np.array((math.cos(x), math.sin(x))); s = 1. if i == 1 else -1.; o = np.array(L.mundo(a, b, 'k0')); p['plano'].pop('inicio'); p['plano'].pop('abre'); p['plano'].update(ANDANDO, gestos=[], andar=[dict(perfil=[(.4, 0.), (.7, .10), (1.1, .05), (1.5, .11), (2.0, 0.)], rumo=tuple(s * d), ate=tuple(o + s * d * .11), varia=.1, passo=.85)])
    return p


def bichos(nome):
    if nome in ('k3_pedra_toca', 'k3_pedra_toca_b', 'k3_toca_doente'): return [doente()]
    if nome == 'k3_pedra_de_dentro':                                    # a silhueta dele na frente, de costas para nós, olhando a concha lá fora
        d = doente(); d['plano'].update(inicio=L.mundo(*(L.TOCA - L.M * .010 + L.W * .046)), alto=.0300); return [d]
    if nome == 'k3_pedra_chegam':                                       # vêm de longe pela esquerda, um atrás do outro, de lado
        a = dict(quem='leva a comida', concha=dict(nivel=True), plano=dict(ANDANDO, semente=11, rumo=L.giro(-.44, -.90), pinca=dict(E=LEVA, D=MAO_D), andar=anda_de((-.90, .99), (-.30, .60), .140, -.6, 3.7, 3)))
        b = dict(quem='vem junto', plano=dict(ANDANDO, semente=18, rumo=L.giro(-.42, -.91), pinca=dict(E=MAO_D, D=MAO_D), andar=anda_de((-1.32, 1.37), (-.72, .98), .138, -.6, 3.7, 8))); return [a, b]
    if nome == 'k3_pedra_larga':                                        # o primeiro já está atrás da pedra: estica a pinça, pousa, solta e recolhe; o outro espera
        x, y = -.206, .170; a = dict(quem='pousa', concha=dict(solta=1.12), plano=dict(alto=.0360, inicio=L.mundo(x, y), rumo=L.giro(.0, -1.), semente=7, vao=.0030, teto=dict(E=.085, D=.058), pinca=dict(E=dict(LEVA, pos=(.004, -.098, .0690)), D=MAO_D), gestos=[dict(o='corpo', t=.10, dur=.75, para=(0, -.008, -.002, 0, 3., 0)), dict(o='pose', t=.10, pinca='E', dur=.92, pos=(-.002, -.110, .0545)), dict(o='mira', t=.1, olho='E', para=(14., 0.), dur=.3), dict(o='mira', t=.16, olho='D', para=(14., 0.), dur=.3), dict(o='pose', t=1.14, pinca='E', dur=.22, abre=24.), dict(o='pose', t=1.42, pinca='E', dur=.62, pos=(.012, -.086, .0640), rumo=(-.50, -.84, -.14)), dict(o='corpo', t=1.45, dur=.6, para=(0, .006, 0, 0, 0, 2.)), dict(o='pose', t=2.02, pinca='E', dur=.5, abre=4., pos=(.016, -.072, .0420))]))
        b = dict(quem='espera atrás', plano=dict(alto=.0370, inicio=L.mundo(-.11, .60), rumo=L.giro(-.12, -.99), semente=9, pinca=dict(E=MAO_D, D=MAO_D), gestos=[dict(o='pata', t=.5, pata='D2', para=(.006, -.004)), dict(o='corpo', t=.9, dur=.5, para=(.002, 0, -.001, 1.2, 0, 3.))])); return [a, b]
    if nome == 'k3_pedra_costas':                                       # de costas, indo embora pela esquerda, para o lado do mar
        a = dict(quem='vai na frente', plano=dict(ANDANDO, semente=13, rumo=L.giro(.50, .86), pinca=dict(E=MAO_D, D=MAO_D), andar=anda_de((-.45, 1.00), (-1.02, 1.42), .150, -.6, 4.0, 5)))
        b = dict(quem='vai atrás', plano=dict(ANDANDO, semente=16, rumo=L.giro(.42, .90), pinca=dict(E=MAO_D, D=MAO_D), andar=anda_de((-.14, .74), (-.66, 1.10), .150, -.6, 4.0, 6))); return [a, b]
    if nome in ('k3_ensina_cima', 'k3_ensina_baixo'):                                        # a comunidade parada, olhos erguidos para a lente; o doente no meio, com a concha dele ao lado e outro junto
        roda = ((-.235, .085, 60.), (-.205, -.165, 120.), (.035, .225, -20.), (.215, -.185, 215.), (.345, .035, 275.), (-.425, -.060, 95.), (-.375, .215, 45.), (.005, -.235, 170.), (.235, .200, 320.), (.435, -.205, 235.), (-.470, -.235, 130.)); cx, cy = L.CIMA
        if nome == 'k3_ensina_baixo': roda = tuple({(.005, -.235): (-.115, .330, 10.), (.215, -.185): (.150, .365, -15.)}.get(q[:2], q) for q in roda)          # rente ao chão: os dois que tapariam o doente passam para trás
        d = doente(); d['chao'] = None; d['concha'] = dict(fixa=(cx - .020, cy - .118)); d['plano'].update(inicio=L.mundo(cx, cy), rumo=L.giro(.15, -1.)); d['plano']['gestos'] += olha_lente('doente', 3)
        junto = de_pe('junto dele', cx + .158, cy + .040, L.giro(-.93, -.36), 21, True); return [d, junto] + [de_pe('comunidade', cx + a, cy + b, vira(g), 30 + i, True) for i, (a, b, g) in enumerate(roda)]
    if nome in ('k0_de_cima', 'k0_de_cima_b'): return [de_pe('castanho', a, b, vira(g), 60 + i, True, 'k0') for i, (a, b, g) in enumerate(GENTE_K0)]
    if nome == 'k0_do_chao': return [vive(a, b, vira(g), 60 + i) for i, (a, b, g) in enumerate(GENTE_K0)]
    if nome == 'k0_olho': return [dict(quem='o olho', chao=None, plano=dict(alto=.0350, inicio=L.mundo(0., 0., 'k0'), rumo=L.giro(*gira(.16, -1.)), semente=40, pinca=dict(E=MAO_D, D=MAO_D), gestos=[dict(o='recolhe_olho', t=-.35, olho='E', dur=.45), dict(o='recolhe_olho', t=-.35, olho='D', dur=.56), dict(o='corpo', t=.05, dur=.7, para=(0, -.001, .0022, 0, 3., 0))]))]
    return []
