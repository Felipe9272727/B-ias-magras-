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
PARA = dict(lado=(.018, .029, .345, .04), cima=(.018, .046, .45), frente=(.036, .029, .30))     # parada, com o bicho na frente do buraco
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


# O MOVIMENTO FILMADO ENTRA AQUI, e só aqui: trocar de versão = trocar o arquivo e estes números (segundos contados do começo do trecho).
FATOR = 1.                                                                      # um só para a cena inteira
# a freada do vídeo: o segundo u cai na hora t da cena. casco = pedaço do desenho de velocidade; patas = pedaço de cada uma com confiança alta na tabela
FILME = dict(trecho='freada1', u=139.28, t=6.37, casco=(138.28, 139.24), manso=.72,
             patas=dict(E1=(138.24, 139.24), E2=(138.10, 139.24), E3=(138.28, 139.24), E4=(138.00, 139.30), D1=(137.96, 139.50)),      # a D1 crava em 5,77, segura o casco 0,6 s e só se ajeita depois que ele parou (6,37 a 6,53): tempos do vídeo
             adiante={('D1', 138.68): .006})      # quanto esse apoio alcança além de uma passada comum: escolha nossa
ONDA = .88                                                                      # escala das arrancadas do andar
AJEITA_E2 = ('freada1', 'E2', 138.52)                                          # depois de parado: a duração é a deste voo do vídeo
# o peso do casco, mirado na linha dos olhos de lado1 e freada1: a rolagem muda 0,5 grau em 0,1 s (máximo 1,8 e 3,4) numa faixa de 6 a 8; a altura, 1,2 a 1,8% do casco
PASSA = (6.02, 6.31, 6.70, .0030)                                               # o casco passa uns 3 mm do ponto e volta uma vez. No vídeo a volta é de 1% do casco (0,8 mm): o resto é escolha nossa
PESA = dict(cede=(.95, .75, 15.), rola=(.75, .75, 340.), sobe=(4.6, .5, .0068), tranco=(.9, .8, 3.))
ALTO_ANDA = .0385                                                               # 6 mm acima da v22 (36 mm de média medida): 17% mais alto, no limite do alcance das patas
MAOS = dict(E=dict(pos=(.015, -.081, .0270), rumo=(-.72, -.64, -.24)), D=dict(pos=(.016, -.074, .0225), rumo=(-.74, -.66, -.06)))      # andando, as duas mãos recolhidas e fora do chão
FREADA = None                                                                   # bicho inteiro filmado (casco também): dict(capt=..., de=.3, ate=1.5, t=5.2, vem=.07)


def cena_a():
    """a cena A inteira, no relógio de cena_a/tempo.json. O bicho vem em arrancadas, nunca em velocidade de esteira.
    Medido em vídeo: a freada (E1 a E4 e D1), o desenho das ondas, 1 e 3 do mesmo lado quase juntas e a 2 depois. Escolha nossa, sem medida: a pata 4 sair com a 2,
    e a saída do parado em 7,1 s, no meio passo de chegada (ninguém filmou arrancada a partir de parado)"""
    import captura
    import cena
    m = cena.relogio()
    pa = m['parado']
    # ondas do lado1 filmado: sobe em 0,2 s, desce em 0,2 s, um trecho devagar, picos desiguais, nunca para. Em L/s; a média é a do relógio (o do filme vai de 0,9 a 4,9)
    ondas = [(-1.3, .8), (-.10, .78), (.12, 1.75), (.33, .88), (.78, .70), (1.03, 2.6), (1.29, .98), (1.62, .74), (1.83, 1.5), (2.05, .82), (2.58, .68), (2.83, 2.25), (3.08, .92),
             (3.50, .72), (3.71, 1.65), (3.94, .86), (4.32, .70), (4.56, 2.35), (4.82, .95), (5.20, .60)]
    perfil = [(t, ONDA * v * .08) for t, v in ondas] + captura.freada(FILME, FATOR) + [(pa - .02, 0.)]                    # dali em diante ele freia aos trancos, como no vídeo
    anda = [dict(ate=PARADA, rumo=(-1., -.046), perfil=perfil, varia=0., pulso=.5, passa=PASSA, filme=FILME['t'] - (FILME['u'] - FILME['casco'][0]) * FATOR)]
    if FREADA:
        vem = float(FREADA.get('vem', .07))                                     # velocidade do trecho quando ele entra, m/s
        antes = [q for q in perfil if q[0] < FREADA['t'] - .3] + [(FREADA['t'], vem)]
        anda = [dict(anda[0], ate=None, perfil=antes), dict(FREADA, lugar=PARADA, rumo=(-1., -.046), solta=1.6)]
    return dict(chao='A', dur=19., alto=ALTO_ANDA, longe=.975, recua2=.004, primeira={'D1': (-.012, 0.)}, dobra_no_ar=.16, vao=.0080, vao_muda=[(m['parado'] + .1, .5, .0020)], pinca=MAOS, qps=30, fator=FATOR, pes=[FILME], ajeita_E2=captura.passo_filmado(*AJEITA_E2) * FATOR, semente=2, carga='E', teto=dict(D=.058, E=.050), teto_solto=[('E', m['pinca_desce'][0] + .2, m['muda_de_postura'][0], .078)], casco_pesa=PESA, andar=anda, camera=PARA, trilho='segue',
                gestos=[dict(o=o, t=t) for o, t in (('prepara', m['prepara'][0]), ('poe', m['pinca_desce'][0]), ('postura', m['muda_de_postura'][0]), ('cobre', m['puxadas'][0][1]), ('fim', m['pata_assenta'][0]))])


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
