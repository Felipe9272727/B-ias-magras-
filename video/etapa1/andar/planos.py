"""O que o bicho faz em cada prova e na cena A. Metros, segundos, graus. Chega pela direita da imagem (+X) e anda para -X, de cara para -Y.

'andar': lista de trechos {de, ate, vel (m/s), chega ou t}; 'gestos': lista {o, t, ...} (nomes em passos.GESTOS); 'camera': enquadramento
de cada vista: lado (x, z, largura, y do alvo), cima (x, y, largura), frente (y, z, largura); 'trilho' = a câmera acompanha em linha reta."""
import numpy as np
try:                                                                            # os lugares da cena A são do bloco CHÃO
    from chao import PARADA
except ImportError:
    PARADA = (.015, .060)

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
    # o catálogo de gestos, um por vez, com pausa parada de verdade entre eles
    'gestos': dict(chao='plano', dur=21., semente=8, gestos=[
        dict(o='cesto', t=.6), dict(o='pose', t=1.5, pinca='E', dur=.35, pos=(.014, -.071, .007)), dict(o='pose', t=1.5, pinca='D', dur=.35, pos=(.014, -.071, .007)),
        dict(o='pata', t=2.2, pata='D3', para=(-.010, .004)), dict(o='recolhe_olho', t=2.9, olho='E'), dict(o='come', t=4.4, pinca='D', vezes=3),
        dict(o='exibe', t=8.6, pinca='D', dur=1.2), dict(o='susto', t=11.4, dur=1.1), dict(o='cava', t=14.6, patas=('E1', 'E2'), vezes=3), dict(o='pata', t=18.4, pata='E4', para=(.006, -.007))],
        camera=dict(lado=(0, .034, .31, 0.), cima=(0, .005, .32), frente=(0, .034, .27))),
}


def cena_a():
    """a cena A inteira, no relógio de cena_a/tempo.json. O bicho vem em arrancadas, nunca em velocidade de esteira"""
    import cena
    m = cena.relogio()
    fr, pa = m['comeca_a_frear'], m['parado']
    perfil = [(-1.3, .080), (0., .078), (.8, .094), (1.55, .064), (2.3, .096), (3.2, .070), (4.0, .092), (fr - .15, .076), (fr + .45, .046), (pa - .22, .036), (pa - .08, 0.)]
    return dict(chao='A', dur=20., qps=30, semente=2, carga='E', teto=dict(D=.046), andar=[dict(ate=PARADA, rumo=(-1., -.046), perfil=perfil, ar=.95)], camera=PARA, trilho='segue',
                gestos=[dict(o=o, t=t) for o, t in (('prepara', m['prepara'][0]), ('poe', m['pinca_desce'][0]), ('postura', m['muda_de_postura'][0]), ('cobre', m['puxadas'][0][1]), ('assenta', m['pata_assenta'][0]))])


def trilho(p, corpo, t, t0, t1):
    """câmera em trilho reto: lugar (x, z) em linha reta no tempo, a que melhor acompanha o corpo entre t0 e t1. Parada se o plano não pede trilho"""
    if not p.get('trilho'):
        return np.zeros((len(t), 2))
    if p['trilho'] == 'segue':                                                  # acompanha de leve, sem copiar os arrancos, e para quando ele para
        r = int(round(2. / (t[1] - t[0])))
        g = np.exp(-.5 * (np.arange(-r, r + 1) * (t[1] - t[0]) / .55) ** 2)
        x = corpo[:, 0] - PARADA[0]
        x = np.pad(np.where(t > 6.4, 0, x), r, 'reflect', reflect_type='odd')
        return np.c_[np.convolve(x, g / g.sum(), 'valid'), np.zeros(len(t))]
    m = (t >= t0) & (t <= t1)
    A = np.c_[np.ones(len(t)), t]
    c = np.linalg.lstsq(A[m], corpo[m][:, [0, 2]] - [0, .034], rcond=None)[0]
    if p['chao'] != 'ladeira':
        c[:, 1] = 0.
    return A @ c


def plano(nome, **k):
    p = dict(cena_a() if nome == 'cenaA' else PLANOS[nome], nome=nome, **k)
    return p
