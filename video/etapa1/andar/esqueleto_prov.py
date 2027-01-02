"""Esqueleto PROVISÓRIO do andar, no formato do contrato (seção 3). Serve até sair o krav_esqueleto.json do bloco CORPO.
python puro: python3 esqueleto_prov.py <perfis.json> <juntas_medidas.json juntadas> <juntas da pinça em mm> <saida.json>
Pose zero = a do escaneamento. As juntas das oito patas são as que o CORPO achou no sulco da malha (juntas_medidas.json); a grossura de cada
peça sai da linha do meio medida por ele (perfis.json). Cada lado é o dele mesmo, sem espelho.
Chaves a mais, só para a prova em cinza: 'perfil' (linha do meio e raios de cada peça), 'plano', 'raio' e 'fim'."""
import json, math, sys

LADO = {'D': 1., 'E': -1.}                                     # só para a pinça e o rosto, medidos no lado D (x negativo)
CIMA = (0., -math.sin(math.radians(22)), math.cos(math.radians(22)))   # para cima do mundo, visto do corpo com a frente 22 graus mais alta


def mais(a, b, k=1.): return [x + k * y for x, y in zip(a, b)]
def menos(a, b): return [x - y for x, y in zip(a, b)]
def pe(a, b): return sum(x * y for x, y in zip(a, b))
def vet(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def uni(a): l = math.sqrt(pe(a, a)); return [x / l for x in a]
def dobra(a, b, n): return math.degrees(math.atan2(pe(vet(a, b), n), pe(a, b)))


def monta(perfis, medidas, juntas):
    P = {'corpo': dict(pai=None, pivo=[0, 0, 0], eixos=[], limites=[], raio=20., fim=[0, 0, 0])}

    def poe(nome, pai, pivo, eixos, lim, fim, raio, **mais_):
        P[nome] = dict(pai=pai, pivo=pivo, eixos=[uni(e) for e in eixos], limites=[sorted(l) for l in lim], fim=fim, raio=raio, **mais_)
    poe('abdome', 'corpo', [0, 26, -16], [(1, 0, 0)], [[-25, 5]], [0, -2, -24], 8.)
    for lado, s in LADO.items():
        m = lambda p: [s * p[0], p[1], p[2]]
        for i in range(1, 5):
            f, j = perfis[f'pata_{lado}{i}'], medidas[f'pata_{lado}{i}']
            C = [[1000 * v for v in c] for c in f['C']]
            R = [[1000 * v for v in r] for r in f['R']]
            S = [1000 * v for v in f['s']]
            pts = [j[q]['centro'] for q in ('coxa', 'mero', 'carpo', 'propodo', 'dactilo')] + [C[0]]
            perto = lambda p: S[min(range(len(C)), key=lambda k: math.dist(C[k], p))]
            corte = [perto(p) for p in pts[:0:-1]][1:] + [0]          # lugar de cada junta na linha do meio, da ponta para a raiz
            corte = sorted(corte[:-1])
            uso = [c for c, q in zip(C, S) if q < corte[3]]
            cen = [sum(c[k] for c in uso) / len(uso) for k in range(3)]
            n = [0, 0, 0]
            for a, b in zip(uso, uso[1:]):
                n = mais(n, vet(menos(a, cen), menos(b, cen)))
            n = uni(n)
            d = [uni(menos(b, a)) for a, b in zip(pts, pts[1:])]
            if pe(vet(n, d[1]), CIMA) < 0:                        # giro positivo no mero levanta o joelho
                n = [-x for x in n]
            # a dobradiça do joelho fica na quina de fora, não no meio da peça
            fora = uni(menos(d[1], d[2]))
            pts[2] = mais(pts[2], fora, .45 * j['carpo']['meia_largura'][0])
            d = [uni(menos(b, a)) for a, b in zip(pts, pts[1:])]
            fc, fd = dobra(d[1], d[2], n), dobra(d[3], d[4], n)    # quanto a pata já está dobrada no escaneamento
            nome = f'pata_{lado}{i}_'
            per = []
            for a, b in [(0., corte[0]), (corte[0], corte[1]), (corte[1], corte[2]), (corte[2], corte[3])]:
                per.append([[round(v / 1000, 5) for v in C[k]] + [round(max(.15, R[k][0]) / 1000, 5), round(max(.12, R[k][1]) / 1000, 5)] for k in range(len(C)) if a - .1 <= S[k] <= b + .1][::4])
            poe(nome + 'coxa', 'corpo', pts[0], [CIMA], [[-65, 65]], pts[1], 4.5)
            poe(nome + 'mero', nome + 'coxa', pts[1], [n, d[1]], [[-60, 130], [-95, 95]], pts[2], 4.4, perfil=per[3], plano=n)
            poe(nome + 'carpo', nome + 'mero', pts[2], [n], [[-fc + math.copysign(4, fc), math.copysign(45, fc)]], pts[3], 3.9, perfil=per[2], plano=n)
            poe(nome + 'propodo', nome + 'carpo', pts[3], [vet(n, d[3])], [[-18, 18]], pts[4], 3.5, perfil=per[1], plano=n)
            poe(nome + 'dactilo', nome + 'propodo', pts[4], [n], [[-fd - math.copysign(18, fd), math.copysign(38, fd)]], pts[5], 1.4, perfil=per[0], plano=n, ponta=pts[5])
        b, me, ca, pa = m((-19.1, 2.1, -20.5)), m((-40.6, 6.2, -16.8)), m((-51., .4, 12.6)), m((-65., -5., 3.))
        g, tf, td = m((-49.5, -14.5, -33.5)), m((-43., 13.7, -59.2)), m((-38.4, 7.5, -63.3))
        braco, pulso, palma = uni(menos(ca, me)), uni(menos(pa, ca)), uni(menos(tf, pa))
        n = uni(vet(braco, palma))
        abre = uni(vet(menos(tf, td), menos(td, g)))               # giro positivo afasta o dedo da ponta fixa
        fecha = -math.degrees(math.dist(tf, td) / math.dist(td, g)) + 3
        nome = f'pinca_{lado}_'
        poe(nome + 'base', 'corpo', b, [CIMA, (0, 1, 0)], [[-45, 45], [-35, 35]], me, 5.)
        poe(nome + 'mero', nome + 'base', me, [n, braco], [[-80, 80], [-70, 70]], ca, 6.)
        poe(nome + 'carpo', nome + 'mero', ca, [n, vet(n, pulso)], [[-80, 80], [-70, 70]], pa, 8.)
        poe(nome + 'palma', nome + 'carpo', pa, [n, vet(n, palma)], [[-70, 70], [-60, 60]], tf, 10., pega=[(x + y) / 2 for x, y in zip(tf, td)], dedo_base=g, abre=abre)
        poe(nome + 'dedo', nome + 'palma', g, [abre], [[fecha, 28]], td, 3.6, ponta=td)
        o, t = m((-17.5, -26.9, 4.1)), m((-24., -33.4, 12.1))
        poe(f'olho_{lado}', 'corpo', o, [(1, 0, 0), (0, 1, 0)], [[-80, 40], [-60, 60]], t, 2.0, ponta=t)
        poe(f'boca_{lado}', 'corpo', m((-6., -27., -6.)), [CIMA, (1, 0, 0)], [[-35, 35], [-20, 20]], m((-4.5, -29., -19.)), 4.)
        poe(f'antena_{lado}', 'corpo', m((-9., -31., 1.)), [(1, 0, 0), (0, 1, 0)], [[-40, 40], [-40, 40]], m((-12., -41., 4.)), .5)
        poe(f'antenula_{lado}', 'corpo', m((-4., -32., 0.)), [(1, 0, 0), (0, 1, 0)], [[-50, 50], [-50, 50]], m((-5., -38., 3.)), .5)
    for p in P.values():                                          # mm para metro
        for k in ('pivo', 'fim', 'ponta', 'pega', 'dedo_base'):
            if k in p:
                p[k] = [round(x / 1000., 6) for x in p[k]]
        p['raio'] = p['raio'] / 1000.
        p['eixos'] = [[round(x, 6) for x in e] for e in p['eixos']]
        p['limites'] = [[round(x, 1) for x in l] for l in p['limites']]
    return dict(unidade='m', largura_carapaca=.08, provisorio=True, pecas=P, poses=dict(descanso={}))


if __name__ == '__main__':
    e = monta(*[json.load(open(a)) for a in sys.argv[1:4]])
    json.dump(e, open(sys.argv[4], 'w'), separators=(',', ':'))
    print(len(e['pecas']), 'peças')
    for l in 'DE':
        for i in range(1, 5):
            q = [e['pecas'][f'pata_{l}{i}_{x}'] for x in ('coxa', 'mero', 'carpo', 'propodo', 'dactilo')]
            print(l, i, [round(1000 * math.dist(a['pivo'], a['fim']), 1) for a in q], q[0]['pivo'], [a['limites'] for a in q[2:]], [len(a.get('perfil', [])) for a in q])
