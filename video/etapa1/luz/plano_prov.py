"""Movimento PROVISÓRIO da cena A no relógio novo (cena_a/tempo.json), com o motor do ANDAR, só para enquadrar e iluminar enquanto o ANDAR não
publica o dele. Sai de cena sozinho quando o planos.py do ANDAR ler o tempo.json (a palavra final sobre o movimento é do bloco ANDAR)."""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))


def relogio():
    return json.load(open(os.path.join(AQUI, '..', 'cena_a', 'tempo.json')))


def aplica(planos, chao):
    T = relogio(); m = T['marcos']; para = tuple(getattr(chao, 'PARADA', (.015, .060)))
    onde = {'pinca_D': [(-.074, .010), (-.067, -.030)], 'pinca_E': [(.062, -.008), (.056, .022)]}; ate = {'pinca_D': [(-.014, .003), (-.010, -.008)], 'pinca_E': [(.017, -.002), (.012, .007)]}; n = {'pinca_D': 0, 'pinca_E': 0}; tab = []
    for quem, a, b in m['puxadas']:                                         # 30% por cima, 55% arrastando, 15% soltando
        i = n[quem]; n[quem] += 1; tab.append((quem, a + .30 * (b - a), a + .85 * (b - a), onde[quem][i % 2], ate[quem][i % 2], .005))
    for quem, a, b in m['alisa']: tab.append((quem, a + .25 * (b - a), a + .9 * (b - a), (.050, .012) if quem == 'pinca_E' else (-.050, .020), (-.004, -.002) if quem == 'pinca_E' else (.006, .003), .001))
    d0, d1 = m['pinca_desce']; u = 1.3
    planos.PLANOS['cenaA'] = dict(chao='A', dur=T['duracao'], qps=30, semente=2, carga=dict(pinca='E'),
        andar=[dict(de=(.50, .0815), ate=para, vel=.072, chega=m['parado'], ar=.85)],
        gestos=[dict(o='olha', t=m['prepara'][0], vira=3., arfa=-4.5, rola=1.2, sobe=.002, dur=.35),
                dict(o='deposita', t=d0, dur=u, pausa=(d1 - d0 - .88 * u, m['dedo_abre'][0] - d1 - .06, m['pinca_sai'][0] - m['dedo_abre'][0] - .22 * u)),
                dict(o='pata', t=m['muda_de_postura'][0] + .25, pata='D1', para=(-.012, .013)),
                dict(o='puxa_pinca', t=tab[0][1], tabela=tuple(tab)), dict(o='assenta', t=m['pata_assenta'][0], onde=(-.006, -.004), pata='D1', nivel=.0005)], camera=planos.PARA)
