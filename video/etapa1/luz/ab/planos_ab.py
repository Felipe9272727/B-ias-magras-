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


# ---- vida de quem está parado (bloco ANDAR): nada de estátua. O casco nunca para de todo; a pata só se ajeita depois que o peso saiu dela; olho e antena cada um na sua hora
OLHO_ERGUIDO = -3.                                                    # o mais erguido que o olho do rosto chega (encaixa.MIRA: -3 a 22 graus); pedir mais não muda nada na tela
def casco_vivo(g, ate, arfa=0., patas=('E2', 'E3', 'E4', 'D2', 'D3', 'D4'), cada=(2.0, 4.6), k=1., de=-.35, base=(0., 0., 0.)):
    """balanço lento do casco de `de` até `ate`, em volta de base, e, de vez em quando, uma pata que muda de lugar: o casco tomba para o outro lado, a pata sai, pousa e recebe o peso. patas=() = só o balanço"""
    G, t, prox, fora = [dict(o='corpo', t=-.35, dur=.3, para=(0., 0., 0., float(g.normal(0, 1.)), arfa, float(g.normal(0, 1.5))))] if de < 0 else [], max(de, 0.) + .3 * g.random(), max(de, 0.) + .5 + 2.6 * g.random(), {}
    def vai(t, dur, x, z, rola, **q): G.append(dict(o='corpo', t=float(t), dur=float(dur), para=(float(base[0] + x), float(base[1] + g.normal(0, .0005) * k), float(base[2] + z), float(rola), float(arfa + g.normal(0, .7) * k), float(g.normal(0, 1.5) * k))))
    while t < ate:
        if len(patas) and t >= prox:
            p = str(g.choice(patas)); s = 1. if p[0] == 'E' else -1.; vai(t, .32, -s * .0022, -.0010, s * 1.7)
            def muda(p, t):
                if p in fora: d = -fora.pop(p)
                else: a = g.uniform(0, 2 * math.pi); d = g.uniform(.006, .012) * np.array((math.cos(a), math.sin(a))); fora[p] = d
                G.append(dict(o='pata', t=float(t), pata=p, para=tuple(map(float, d)), dur=float(g.uniform(.19, .26))))
            muda(p, t + .22)
            outra = [q for q in patas if q[0] != p[0] and q[1] != p[1]]
            if outra and g.random() < .35: muda(str(g.choice(outra)), t + .56)
            vai(t + .62, .50, s * .0010, -.0003, -s * .7); t += 1.15; prox = t + g.uniform(*cada)
        else: d = g.uniform(.6, 1.15); vai(t, d, g.normal(0, .0011) * k, g.uniform(-.0012, .0003) * k, g.normal(0, .8) * k); t += d * .92
    return G
def olhos_vivos(g, ate, base, vai=(4., 9.), cada=(1.6, 4.2)):
    """os dois ficam em base; de vez em quando um baixa um pouco, o outro vem logo atrás, e voltam"""
    G = [dict(o='mira', t=-.35, olho=o, para=(float(base + (g.uniform(0, 1.5))), 0.), dur=.2) for o in 'ED']; t = .5 + 2.5 * g.random()
    while t < ate:
        a, fica = base + g.uniform(*vai), g.uniform(.45, 1.2); q = 'ED' if g.random() < .5 else 'DE'
        for n, o in enumerate(q):
            h = t + n * g.uniform(.05, .11); G += [dict(o='mira', t=float(h), olho=o, para=(float(a + g.uniform(-1.5, 1.5)), 0.), dur=.13), dict(o='mira', t=float(h + fica), olho=o, para=(float(base + g.uniform(0, 1.5)), 0.), dur=.22)]
        t += fica + g.uniform(*cada)
    return G
def rosto_de(b, i, n, qps=30.):
    """para o npz do bicho i, com n quadros: o que o bloco ROSTO mexe. rosto_semente (a hora do toque da antênula, outra para cada bicho), rosto_eventos (boca: lista de vida.py) e antena (quadros x [E, D] x 2 graus, a somar)"""
    import json; g, t, A = np.random.default_rng(1300 + 7 * i + int(b['plano'].get('semente', 0))), np.arange(n) / qps, np.zeros((n, 2, 2)); u = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1)); k = .5 if b.get('quem') == 'doente' else 1.
    for l in range(2):
        h = -1. + 2.4 * g.random()
        while h < t[-1]:
            a, d, f = k * np.array((g.choice((-1, 1)) * g.uniform(9., 20.), g.uniform(-13., 13.))), g.uniform(.10, .20), g.uniform(.05, .5); A[:, l] += (u((t - h) / d) * (1 - u((t - h - d - f) / .45)))[:, None] * a; h += d + f + .45 + g.uniform(.5, 2.8)
    return dict(rosto_semente=np.array(11 * i + int(b['plano'].get('semente', 0))), rosto_eventos=np.array(json.dumps(b.get('boca', []))), antena=np.clip(A, -24, 24).astype(np.float32))


MOLE = dict(E=dict(pos=(.022, -.072, .002), rumo=(-.60, -.76, -.12), abre=12.), D=dict(pos=(.036, -.092, -.001), rumo=(.04, -.99, -.06), abre=18.))          # as pinças largadas na areia, uma esticada e meio aberta
def do_corpo(rumo, x, y): r = math.radians(rumo); return float(x * math.cos(r) - y * math.sin(r)), float(x * math.sin(r) + y * math.cos(r))          # x = para o lado E dele, y = para trás; devolve no eixo do mundo
def doente(ate=15.5, pernas=None, roda=False, rumo=None):
    """deitado: barriga no chão, casco caído para um lado e de cara baixa, um olho meio descido, pinças largadas na areia. Respira devagar e pesado e, de vez em quando, mexe uma perna. roda = no meio da comunidade, pernas encolhidas dos dois lados; senão, na boca da toca, uma perna um pouco mais solta"""
    a, b = L.TOCA - L.M * .020; rumo = L.giro(*L.M) + 7. if rumo is None else rumo; g, t = np.random.default_rng(55), -.35; G = [dict(o='recolhe_olho', t=-.35, olho='D', dur=.2, quanto=.52), dict(o='recolhe_olho', t=-.35, olho='E', dur=.2, quanto=.20)]
    while t < ate: sobe, desce = g.uniform(.75, .95), g.uniform(1.0, 1.3); G += [dict(o='corpo', t=float(t), dur=float(sobe), para=(float(g.normal(0, .0003)), 0., .0012, float(g.normal(10., .5)), -8.6, float(g.normal(0, .6)))), dict(o='corpo', t=float(t + sobe), dur=float(desce), para=(0., 0., -.0012, float(g.normal(11.6, .4)), -12., 0.))]; t += sobe + desce + g.uniform(.05, .35)
    if not roda:                                                             # na toca o chão é em calha: o casco cai para o outro lado, menos, e as pinças ficam um pouco mais altas, senão pata e mão entram na parede
        for x in G:
            if x['o'] == 'corpo': v = x['para']; x['para'] = (*v[:3], v[3] * -.7, v[4] * .7, v[5])
    for h, p, x, y in pernas or [(float(h), 'E2', .007 * (-1) ** (n // 2), .003) for n, h in enumerate(np.arange(1.6, ate, 2.9)) if n % 2 == 0]: G += [dict(o='pata', t=h, pata=p, para=do_corpo(rumo, x, y), dur=.42)]
    for h in np.arange(2.3, ate, 4.6): G += [dict(o='recolhe_olho', t=float(h), olho='D', dur=.55, quanto=.16), dict(o='recolhe_olho', t=float(h + 1.2), olho='D', dur=.9, quanto=.52), dict(o='recolhe_olho', t=float(h + 1.9), olho='E', dur=.7, quanto=.34), dict(o='recolhe_olho', t=float(h + 3.2), olho='E', dur=.7, quanto=.20)]
    return dict(quem='doente', chao=L.piso, plano=dict(inicio=L.mundo(a, b), rumo=rumo, alto=.0225 if roda else .0265, abre=(.84, .80) if roda else (.90, .86), assimetria=.9, semente=5, ordem=.010, recua2=.006, primeira={p: do_corpo(rumo, *d) for p, d in (dict(D1=(-.017, -.002), E1=(.013, -.003), D4=(-.002, .017)) if roda else dict(D1=(-.016, -.002), E1=(.016, -.002), E3=(.010, .006), D4=(-.002, .014))).items()}, pinca=MOLE if roda else {l: dict(p, pos=(p['pos'][0], p['pos'][1], p['pos'][2] + (.0064 if l == 'D' else .004))) for l, p in MOLE.items()}, gestos=sorted(G, key=lambda x: x['t'])))

ANDANDO = dict(alto=.0385, longe=.975, recua2=.004, ordem=.007, dobra_no_ar=.16, vao=.0080, teto=dict(D=.058, E=.062), casco_pesa=dict(cede=(.95, .75, 15.), rola=(.75, .75, 340.), sobe=(4.6, .5, .0068), tranco=(.9, .8, 3.)))          # o jeito de andar da v23/v24 da cena A
LEVA = dict(pos=(.012, -.090, .0250), rumo=(-.30, -.94, -.12), topo=(0., -.12, .99), abre=7.)      # a pinça E segura a concha pela beira, na frente do corpo
MAO_D = dict(pos=(.016, -.074, .0225), rumo=(-.74, -.66, -.06))
def arrancadas(v, de, ate, k):
    """velocidade em arrancadas, como nos vídeos: sobe depressa, cai depressa, nunca zera. v = média em m/s"""
    g = np.random.default_rng(k); t, L_ = de, []
    while t < ate: L_ += [(t, v * .55), (t + .20, v * (1.45 + .35 * g.random())), (t + .42, v * .62)]; t += .62 + .25 * g.random()
    return [q for q in L_ if q[0] < ate] + [(ate + .01, v * .6)]
def anda_de(a, b, v, de, ate, k): d = np.array(b, float) - a; d = d / np.hypot(*d); return [dict(perfil=arrancadas(v, de, ate, k), rumo=tuple(d[0] * L.U + d[1] * L.F), ate=L.mundo(*b), varia=.12, passo=.85)]


def passeia(de, ritmo, fim, rumo, braco=None, qual='k3'):
    """quem anda usa um trecho do andar já aprovado (andar_praia_v5.npz), levado para este lugar: andar/passeio_ab.py. de = segundo dele; ritmo 4 = como foi feito, 5 = 1,25 vez; fim = onde o casco está no último quadro"""
    return dict(semente=int(de * 10), rumo=rumo, passeio=dict(de=de, ritmo=ritmo, fim=L.mundo(*fim, qual), braco=braco))
GENTE_K0 = ((-.02, .03, 20.), (-.245, .120, 75.), (-.215, -.150, 140.), (.190, -.140, 200.), (.255, .110, 300.), (.045, .245, 350.), (-.430, -.040, 100.), (.420, -.085, 250.), (-.030, -.245, 165.), (-.420, .225, 50.))          # a, b, para onde olha
def vira(g): return L.giro(math.sin(math.radians(g)), -math.cos(math.radians(g)))          # 0 = de cara para a câmera, 90 = para a direita
def de_pe(quem, a, b, rumo, k, lente=False, qual='k3', ate=15.5):
    """parado e vivo: o casco balança, uma pata se ajeita de vez em quando, olho e antena na hora de cada um"""
    g = np.random.default_rng(800 + k); G = casco_vivo(np.random.default_rng(1800 + k), ate, 9. if lente else 0.) + olhos_vivos(np.random.default_rng(2800 + k), ate, OLHO_ERGUIDO if lente else 5.)
    def mao(baixa):                                                     # cada bicho com as pinças do seu jeito: mais abertas, mais à frente, uma erguida
        p, r = np.array(MAO_D['pos']) + (0., 0., .002) + (g.uniform(-.005, .010), g.uniform(-.010, .006), 0. if baixa else g.uniform(.002, .016)), np.array(MAO_D['rumo']) + (g.uniform(-.10, .30), g.uniform(-.25, .10), g.uniform(-.14, .10)); return dict(pos=tuple(map(float, p)), rumo=tuple(map(float, r)), abre=float(g.choice([2., 5., 9., 15.])))
    q = g.random(); mE, mD = mao(q < .6), mao(q > .4); u = 1. + 5. * g.random(); d = 'E' if g.random() < .5 else 'D'; m = dict(E=mE, D=mD)[d]; G += [dict(o='pose', t=u, pinca=d, dur=.55, pos=(m['pos'][0] - .004, m['pos'][1] - .004, m['pos'][2] + .007), abre=12.), dict(o='pose', t=u + .9 + g.random(), pinca=d, dur=.8, pos=m['pos'], abre=m['abre'])]; c = g.uniform(.84, .98)
    o = dict(E='D', D='E')[d]; m = dict(E=mE, D=mD)[o]; u += g.uniform(3.5, 6.5)
    while u < ate - 1.: G += [dict(o='pose', t=float(u), pinca=o, dur=.45, pos=(m['pos'][0] + .003, m['pos'][1] - .003, m['pos'][2] + .004), abre=float(m['abre'] + 8.)), dict(o='pose', t=float(u + .6 + .8 * g.random()), pinca=o, dur=.7, pos=m['pos'], abre=m['abre'])]; u += g.uniform(5., 9.)
    return dict(quem=quem, chao=None, plano=dict(alto=float(.0330 + .006 * g.random()), inicio=L.mundo(a, b, qual), rumo=rumo, semente=k, abre=(float(c), float(c + .04)), assimetria=float(.3 * g.random()), pinca=dict(E=mE, D=mD), gestos=sorted(G, key=lambda x: x['t'])))
def companheiro(a, b, rumo, ate):
    """o gesto do k3_ensina_baixo. Começa como os outros, de olhos no céu. Quando o narrador diz "não pra largar o doente" (2,1 s), um olho baixa para ele, o outro vem atrás; o casco desce e se inclina para o lado dele, duas patas pisam um pouco mais perto, e ali ele fica, olhando"""
    p = de_pe('junto dele', a, b, rumo, 21, True, ate=ate); g = np.random.default_rng(63); passo = lambda t, q, m: dict(o='pata', t=t, pata=q, para=do_corpo(rumo, 0., -m), dur=.28); desce = lambda t, d, y, z, r, f: dict(o='corpo', t=t, dur=d, para=(0., y, z, r, f, 0.))
    p['plano'].update(alto=.0365, pinca=dict(E=dict(pos=(.020, -.066, .0215), rumo=(-.70, -.66, -.10), abre=5.), D=dict(pos=(.016, -.070, .0265), rumo=(-.74, -.62, -.04), abre=9.)))
    p['plano']['gestos'] = sorted(casco_vivo(g, 1.3, 9., ()) + [dict(o='mira', t=-.35, olho=o, para=(OLHO_ERGUIDO, 0.), dur=.2) for o in 'ED'] + [dict(o='mira', t=2.05, olho='E', para=(22., 0.), dur=.20), dict(o='mira', t=2.24, olho='D', para=(21., 0.), dur=.22),
        desce(2.30, .75, -.0050, -.0030, 1.2, -4.), passo(2.95, 'D2', .012), desce(3.20, .50, -.0085, -.0048, -.8, -7.), passo(3.58, 'E3', .012), desce(3.82, .60, -.0105, -.0042, .3, -8.), dict(o='pose', t=2.55, pinca='D', dur=.9, pos=(.020, -.070, .0205), abre=5.)]
        + casco_vivo(g, ate, -8., ('E4', 'D4', 'D3'), (2.4, 3.6), .7, 4.5, (0., -.0105, -.0040)) + [dict(o='mira', t=t, olho=o, para=(v, 0.), dur=.15) for t, o, v in ((4.7, 'E', 17.), (5.2, 'E', 22.), (6.15, 'D', 17.), (6.25, 'E', 20.), (6.9, 'D', 22.))], key=lambda q: q['t']); return p
def vive(a, b, rumo, k):
    """cuidando da vida: uns comem da areia, dois andam uns passos, os outros se ajeitam; ninguém olha para a lente"""
    i = k - 60; p = de_pe('castanho', a, b, rumo, k, False, 'k0', 5.2); g = np.random.default_rng(3800 + k)
    if i in (0, 4, 7): t0, l = -.35 + .3 * i / 7, 'D' if i else 'E'; p['plano']['gestos'] = casco_vivo(g, 5.2, 0., ()) + olhos_vivos(g, 5.2, 11., (3., 8.)) + [dict(o='come', t=t0, pinca=l, vezes=5)]; p['boca'] = [(t0 + 1.02 * q + .50, 'mastiga', l) for q in range(5)]
    elif i == 8: p['plano'] = passeia(3.0, 5, (-.155, -.345), vira(174.), qual='k0')          # o que passa perto da câmera, de lado, da direita para a esquerda
    elif i in (1, 9): p['plano'] = passeia(0. if i == 1 else .9, 4, ((-.209, .255) if i == 1 else (-.33, .36)), rumo, qual='k0')          # dá uns passos, para, olha e segue
    return p


def bichos(nome):
    if nome in ('k3_pedra_toca', 'k3_pedra_toca_b', 'k3_toca_doente'): return [doente(QUADROS[nome] / 30 + .6)]
    if nome == 'k3_pedra_de_dentro':                                    # a silhueta dele na frente, de costas para nós, olhando a concha lá fora
        d = doente(QUADROS[nome] / 30 + .6); d['plano'].update(inicio=L.mundo(*(L.TOCA - L.M * .010 + L.W * .046)), alto=.0300); return [d]
    if nome == 'k3_pedra_chegam':                                       # vêm de longe pela esquerda, um atrás do outro, de lado
        a = dict(quem='leva a comida', concha=dict(nivel=True), plano=passeia(3.0, 5, (-.52, .70), L.giro(-.44, -.90), dict(E=dict(LEVA, pos=(.012, -.090, .0320)))))
        b = dict(quem='vem junto', plano=passeia(5.4, 4, (-.84, .94), L.giro(-.42, -.91))); return [a, b]
    if nome == 'k3_pedra_larga':                                        # o primeiro já está atrás da pedra: estica a pinça, pousa, solta e recolhe; o outro espera
        x, y = -.206, .170; a = dict(quem='pousa', concha=dict(solta=1.12), plano=dict(alto=.0360, inicio=L.mundo(x, y), rumo=L.giro(.0, -1.), semente=7, vao=.0030, teto=dict(E=.085, D=.058), pinca=dict(E=dict(LEVA, pos=(.004, -.098, .0690)), D=MAO_D), gestos=[dict(o='corpo', t=.10, dur=.75, para=(0, -.008, -.002, 0, 3., 0)), dict(o='pose', t=.10, pinca='E', dur=.92, pos=(-.002, -.110, .0545)), dict(o='mira', t=.1, olho='E', para=(14., 0.), dur=.3), dict(o='mira', t=.16, olho='D', para=(14., 0.), dur=.3), dict(o='pose', t=1.14, pinca='E', dur=.22, abre=24.), dict(o='pose', t=1.42, pinca='E', dur=.62, pos=(.012, -.086, .0640), rumo=(-.50, -.84, -.14)), dict(o='corpo', t=1.45, dur=.6, para=(0, .006, 0, 0, 0, 2.)), dict(o='pose', t=2.02, pinca='E', dur=.5, abre=4., pos=(.016, -.072, .0420))]))
        b = dict(quem='espera atrás', plano=dict(alto=.0370, inicio=L.mundo(-.11, .60), rumo=L.giro(-.12, -.99), semente=9, pinca=dict(E=MAO_D, D=MAO_D), gestos=[dict(o='pata', t=.5, pata='D2', para=(.006, -.004))] + casco_vivo(np.random.default_rng(91), 2.8, 0., ()) + olhos_vivos(np.random.default_rng(92), 2.8, 5.))); return [a, b, doente(QUADROS[nome] / 30 + .6)]          # o doente ao fundo, na boca da toca: é para ele que a comida vem
    if nome == 'k3_pedra_costas':                                       # de costas, indo embora pela esquerda, para o lado do mar
        a = dict(quem='vai na frente', plano=passeia(5.2, 5, (-.88, 1.317), L.giro(.50, .86)))
        b = dict(quem='vai atrás', plano=passeia(3.0, 5, (-.548, 1.022), L.giro(.42, .90))); return [a, b]
    ate = QUADROS[nome] / 30 + .6
    if nome in ('k3_ensina_cima', 'k3_ensina_baixo'):                                        # a comunidade parada, olhos erguidos para a lente; o doente no meio, com a concha dele ao lado e outro junto
        roda = ((-.261, -.243, 133.), (.209, -.276, -147.), (.397, -.181, -129.), (.505, .034, -95.), (.408, .211, -50.), (.245, .282, -41.), (.025, .289, -3.), (-.197, .294, 20.), (-.375, .214, 52.), (-.478, .039, 70.), (-.435, -.130, 108.), (-.032, -.307, 168.)); cx, cy = L.CIMA
        if nome == 'k3_ensina_baixo': roda = tuple((.335, .450, -28.) if q[:2] == (.025, .289) else q for q in roda if q[:2] != (.209, -.276))          # rente ao chão, vista do lado direito: sai quem taparia o doente, e o que ficava atrás do companheiro vai para o lado, para os olhos dele se recortarem no céu
        baixo = nome == 'k3_ensina_baixo'; d = doente(ate, [(1.0, 'E2', .006, .003), (4.0, 'D2', .009, .003), (5.1, 'D2', -.008, -.001), (6.9, 'D3', .008, 0.)] if baixo else None, True, L.giro(.15, -1.)); d['chao'] = None; d['concha'] = dict(fixa=(cx + .015, cy - .114)); d['plano'].update(inicio=L.mundo(cx, cy))
        o_de_junto = (cx + .148, cy + .039, L.giro(-.96, -.25)); junto = companheiro(*o_de_junto, ate) if baixo else de_pe('junto dele', *o_de_junto, 21, True, ate=ate); return [d, junto] + [de_pe('comunidade', cx + a, cy + b, vira(g), 30 + i, True, ate=ate) for i, (a, b, g) in enumerate(roda)]
    if nome in ('k0_de_cima', 'k0_de_cima_b'): return [de_pe('castanho', a, b, vira(g), 60 + i, True, 'k0', ate) for i, (a, b, g) in enumerate(GENTE_K0)]
    if nome == 'k0_do_chao': return [vive(a, b, vira(g), 60 + i) for i, (a, b, g) in enumerate(GENTE_K0)]
    if nome == 'k0_olho': return [dict(quem='o olho', chao=None, plano=dict(alto=.0350, inicio=L.mundo(0., 0., 'k0'), rumo=L.giro(*gira(.16, -1.)), semente=40, pinca=dict(E=MAO_D, D=MAO_D), gestos=[dict(o='recolhe_olho', t=-.35, olho='E', dur=.45), dict(o='recolhe_olho', t=-.35, olho='D', dur=.56), dict(o='corpo', t=.05, dur=.7, para=(0, -.001, .0022, 0, 3., 0))]))]
    return []
