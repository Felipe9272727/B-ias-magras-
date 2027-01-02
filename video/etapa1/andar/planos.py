"""O que o bicho faz em cada prova e na cena A. Metros, segundos, graus. Chega pela direita da imagem (+X) e anda para -X, de cara para -Y.

'andar': lista de trechos {de, ate, vel (m/s), chega ou t}; 'gestos': lista {o, t, ...} (nomes em passos.GESTOS); 'camera': enquadramento
de cada vista: lado (x, z, largura, y do alvo), cima (x, y, largura), frente (y, z, largura); 'trilho' = a câmera acompanha em linha reta."""
import numpy as np
try:                                                                            # os lugares da cena A são do bloco CHÃO
    from chao import PARADA, PUXADAS
except ImportError:
    PARADA, PUXADAS = (.015, .060), ()

L = .08
MEDIO = 1.2 * L            # andar médio dos vídeos: 9,6 cm por segundo


def reto(de, ate, y, vel, t=-1.2, **k):
    return [dict(de=(de, y), ate=(ate, y), vel=vel, t=t, **k)]


ANDA = dict(lado=(0., .030, .335, 0.), cima=(0., .010, .335), frente=(.005, .030, .27))      # em trilho: conta a partir do corpo
PARA = dict(lado=(.018, .029, .345, .04), cima=(.018, .030, .36), frente=(.036, .029, .30))     # parada, com o bicho na frente do buraco
PLANOS = {
    # três ciclos em cada chão, já andando quando a imagem começa e ainda andando quando acaba
    'plano': dict(chao='plano', dur=2.4, trilho=True, andar=reto(.26, -.30, 0., MEDIO), camera=ANDA),
    'ladeira': dict(chao='ladeira', dur=2.4, semente=3, trilho=True, andar=reto(.30, -.26, 0., MEDIO), camera=ANDA),
    'obstaculo': dict(chao='obstaculo', dur=2.6, semente=4, trilho=True, andar=reto(.24, -.32, .030, MEDIO), camera=dict(ANDA, lado=(0, .030, .335, .03), cima=(0, .04, .335), frente=(.035, .030, .27))),
    'buraco': dict(chao='buraco', dur=2.6, semente=5, trilho=True, andar=reto(.24, -.32, .070, MEDIO), camera=dict(ANDA, lado=(0, .028, .335, .06), cima=(0, .06, .335), frente=(.06, .028, .27))),
    'corre': dict(chao='plano', dur=1.6, semente=6, andar=[dict(de=(.30, 0), ate=(-.12, 0), vel=6. * L, t=.35, arranca=.16, freia=.035)],
                  camera=dict(lado=(.05, .032, .52, 0.), cima=(.05, 0, .52), frente=(0, .030, .30))),
    # a sequência de 5 s sem corte: entra com a trouxa, para de verdade, decide, deposita
    'seq5': dict(chao='A', dur=5., semente=2, carga=dict(pinca='E'),
                 andar=[dict(de=(.33, .0755), ate=PARADA, vel=.98 * L, chega=1.95, ar=.85)],
                 gestos=[dict(o='olha', t=2.50, vira=3.5, arfa=-5.5, rola=2., sobe=.0026, dur=.27), dict(o='deposita', t=3.02, dur=.85, pausa=(.07, .09, .07))], camera=PARA),
    # o catálogo de gestos, um por vez, com pausa parada de verdade entre eles
    'gestos': dict(chao='plano', dur=21., semente=8, gestos=[
        dict(o='cesto', t=.6), dict(o='pose', t=1.5, pinca='E', dur=.35, pos=(.012, -.068, .0045)), dict(o='pose', t=1.5, pinca='D', dur=.35, pos=(.012, -.068, .0045)),
        dict(o='pata', t=2.2, pata='D3', para=(-.010, .004)), dict(o='recolhe_olho', t=2.9, olho='E'), dict(o='come', t=4.4, pinca='D', vezes=3),
        dict(o='exibe', t=8.6, pinca='D', dur=1.2), dict(o='susto', t=11.4, dur=1.1), dict(o='cava', t=14.6, patas=('E1', 'E2'), vezes=3), dict(o='pata', t=18.4, pata='E4', para=(.006, -.007))],
        camera=dict(lado=(0, .034, .31, 0.), cima=(0, .005, .32), frente=(0, .034, .27))),
    # as pinças devolvem a areia ao buraco (tabela do CHÃO) e a D1 assenta por cima
    'cobre': dict(chao='A', dur=5.6, semente=9, inicio=PARADA, gestos=[dict(o='pata', t=.35, pata='D1', para=(-.012, .013)), dict(o='puxa_pinca', t=1.15, tabela=PUXADAS),
                  dict(o='assenta', t=3.72, onde=(-.006, -.004), pata='D1', nivel=.0005)], camera=PARA),
}
# a cena A inteira: 20 s, quatro partes, sem corte
PLANOS['cenaA'] = dict(chao='A', dur=20., qps=30, semente=2, carga=dict(pinca='E'),
    andar=[dict(de=(.43, .0815), ate=(.135, .0665), vel=.078, chega=4.15, ar=.85), dict(ate=PARADA, vel=.060, t=5.05, ar=.9)],
    gestos=[dict(o='olha', t=4.62, vira=-1.5, arfa=-1.5, rola=1.), dict(o='olha', t=8.45, vira=3., arfa=-4.5, rola=1.2, sobe=.002, dur=.27),
            dict(o='deposita', t=9.95, dur=1.3, pausa=(.42, .30, .35)), dict(o='pata', t=14.25, pata='D1', para=(-.012, .013)), dict(o='puxa_pinca', t=15.20, tabela=PUXADAS),
            dict(o='assenta', t=17.72, onde=(-.006, -.004), pata='D1', nivel=.0005)], camera=PARA)


def trilho(p, corpo, t, t0, t1):
    """câmera em trilho reto: lugar (x, z) em linha reta no tempo, a que melhor acompanha o corpo entre t0 e t1. Parada se o plano não pede trilho"""
    if not p.get('trilho'):
        return np.zeros((len(t), 2))
    m = (t >= t0) & (t <= t1)
    A = np.c_[np.ones(len(t)), t]
    c = np.linalg.lstsq(A[m], corpo[m][:, [0, 2]] - [0, .034], rcond=None)[0]
    if p['chao'] != 'ladeira':
        c[:, 1] = 0.
    return A @ c


def plano(nome, **k):
    p = dict(PLANOS[nome], nome=nome, **k)
    return p
