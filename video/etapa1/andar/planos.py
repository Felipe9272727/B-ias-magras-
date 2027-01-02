"""O que o bicho faz em cada prova e na cena A. Metros, segundos, graus. Chega pela direita da imagem (+X) e anda para -X, de cara para -Y.

'andar': lista de trechos {de, ate, vel (m/s), chega ou t}; 'gestos': lista {o, t, ...} (nomes em passos.GESTOS); 'camera': enquadramento
parado de cada vista: lado (x, z, largura), cima (x, y, largura), frente (y, z, largura)."""
L = .08
MEDIO = 1.2 * L            # andar médio dos vídeos: 9,6 cm por segundo


def reto(de, ate, y, vel, t=-1.2, **k):
    return [dict(de=(de, y), ate=(ate, y), vel=vel, t=t, **k)]


PLANOS = {
    # três ciclos em cada chão, já andando quando a imagem começa e ainda andando quando acaba
    'plano': dict(chao='plano', dur=2.4, andar=reto(.26, -.30, 0., MEDIO), camera=dict(lado=(.02, .035, .46), cima=(.02, 0, .46), frente=(0, .035, .30))),
    'ladeira': dict(chao='ladeira', dur=2.4, semente=3, andar=reto(.30, -.26, 0., MEDIO), camera=dict(lado=(.06, .045, .46), cima=(.06, 0, .46), frente=(0, .045, .30))),
    'obstaculo': dict(chao='obstaculo', dur=2.6, semente=4, andar=reto(.24, -.32, .030, MEDIO), camera=dict(lado=(-.01, .035, .46), cima=(-.01, .03, .46), frente=(.03, .035, .30))),
    'buraco': dict(chao='buraco', dur=2.6, semente=5, andar=reto(.24, -.32, .070, MEDIO), camera=dict(lado=(-.01, .03, .46), cima=(-.01, .05, .46), frente=(.05, .03, .30))),
    'corre': dict(chao='plano', dur=1.6, semente=6, andar=[dict(de=(.30, 0), ate=(-.12, 0), vel=6. * L, t=.35, arranca=.16, freia=.035)],
                  camera=dict(lado=(.06, .035, .66), cima=(.06, 0, .66), frente=(0, .035, .30))),
    # a sequência de 5 s sem corte: entra com a trouxa, para de verdade, decide, deposita
    'seq5': dict(chao='A', dur=5., semente=2, carga=dict(pinca='E', raio=.0125, pend=.0085),
                 andar=[dict(de=(.33, .082), ate=(-.012, .082), vel=MEDIO * 1.02, chega=1.95)],
                 gestos=[dict(o='olha', t=2.52, vira=2.5, arfa=-4.5, rola=-1.2), dict(o='deposita', t=3.02, onde=(.001, .002), dur=1.75)],
                 camera=dict(lado=(.035, .035, .44), cima=(.03, .05, .44), frente=(.05, .035, .32))),
    # o catálogo de gestos, um por vez, com pausa parada de verdade entre eles
    'gestos': dict(chao='plano', dur=21., semente=8, gestos=[
        dict(o='cesto', t=.6), dict(o='pose', t=1.5, pinca='E', dur=.35, pos=(.012, -.068, .0045)), dict(o='pose', t=1.5, pinca='D', dur=.35, pos=(.012, -.068, .0045)),
        dict(o='pata', t=2.2, pata='D3', para=(-.010, .004)), dict(o='recolhe_olho', t=2.9, olho='E'), dict(o='come', t=4.4, pinca='D', vezes=3),
        dict(o='exibe', t=8.6, pinca='D', dur=1.2), dict(o='susto', t=11.4, dur=1.1), dict(o='cava', t=14.6, patas=('E1', 'E2'), vezes=3), dict(o='pata', t=18.4, pata='E4', para=(.006, -.007))],
        camera=dict(lado=(0, .04, .34), cima=(0, -.01, .34), frente=(-.01, .04, .30))),
    'cobre': dict(chao='A', dur=6., semente=9, inicio=(-.012, .082), gestos=[dict(o='puxa_areia', t=.5, onde=(0, 0), vezes=6), dict(o='assenta', t=4.3, onde=(-.006, .004), pata='D1')],
                  camera=dict(lado=(0, .035, .36), cima=(0, .04, .36), frente=(.04, .035, .32))),
}
# a cena A inteira: 20 s, quatro partes, sem corte
PLANOS['cenaA'] = dict(chao='A', dur=20., qps=30, semente=2, carga=dict(pinca='E', raio=.0125, pend=.0085),
    andar=[dict(de=(.42, .084), ate=(.135, .083), vel=.080, chega=4.15), dict(ate=(-.012, .082), vel=.062, t=5.05)],
    gestos=[dict(o='olha', t=4.62, vira=-1.5, arfa=-1.5, rola=1.), dict(o='olha', t=8.35, vira=2.5, arfa=-4.5, rola=-1.2), dict(o='deposita', t=9.5, onde=(.001, .002), dur=4.2),
            dict(o='puxa_areia', t=14.6, onde=(0, 0), vezes=5, ritmo=.5), dict(o='assenta', t=17.3, onde=(-.006, .004), pata='D1', vezes=1)],
    camera=dict(lado=(.035, .035, .44), cima=(.03, .05, .44), frente=(.05, .035, .32)))


def plano(nome, **k):
    p = dict(PLANOS[nome], nome=nome, **k)
    return p
