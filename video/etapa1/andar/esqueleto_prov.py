"""esqueleto PROVISORIO do andar, no formato do contrato (secao 3). Medidas tiradas das nove vistas do convexus por triangulacao.
Serve so ate sair o krav_esqueleto.json do bloco CORPO. python puro: python3 esqueleto_prov.py <saida.json>
Angulo zero aqui = bicho em pe, patas abertas em planos verticais (no do CORPO e a pose do escaneamento; o passos.py aceita os dois)."""
import json, math, sys

def v(*a): return list(a)
def mais(a, b, k=1.): return [x + k * y for x, y in zip(a, b)]
def menos(a, b): return [x - y for x, y in zip(a, b)]
def vet(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def uni(a): l = math.sqrt(sum(x * x for x in a)); return [x / l for x in a]

# mm, lado D (x negativo). coxa, junta coxa-mero, comprimentos mero, carpo, propodo, dactilo, azimute (graus para a frente do lado)
PATA = {1: ((-30., 8.8, -13.), (-36., 7.2, -14.), (40.8, 20.1, 22.2, 20.9), 38.),
        2: ((-30.8, 16., -9.), (-37.4, 16.6, -9.6), (44.3, 21.0, 25.5, 24.3), 8.),
        3: ((-29., 22., -5.), (-35., 25.2, -5.), (39.1, 18.0, 25.3, 22.8), -24.),
        4: ((-24., 26., -2.), (-27.6, 30., -1.5), (29.9, 14.1, 17.7, 17.9), -55.)}
SOBE = (38., -38., -62., -74.)            # inclinacao de cada peca na pose zero
RAIO = dict(coxa=5.2, mero=5.2, carpo=4.6, propodo=4.2, dactilo=2.0)

def monta():
    P = {'corpo': dict(pai=None, pivo=v(0, 0, 0), eixos=[], limites=[], raio=20., fim=v(0, 0, 0))}
    def poe(nome, pai, pivo, eixos, lim, fim, raio, ponta=None):
        d = dict(pai=pai, pivo=pivo, eixos=[uni(e) for e in eixos], limites=lim, fim=fim, raio=raio)
        if ponta: d['ponta'] = ponta
        P[nome] = d
    poe('abdome', 'corpo', v(0, 24, -14), [(1, 0, 0)], [[-5, 25]], v(0, -4, -20), 8.)
    for lado, s in (('D', 1.), ('E', -1.)):
        m = lambda p: v(s * p[0], p[1], p[2])
        for i, (c, j, L, az) in PATA.items():
            a = math.radians(az); h = (-math.cos(a), -math.sin(a), 0.); pts = [list(c), list(j)]
            for l, e in zip(L, SOBE): e = math.radians(e); pts.append(mais(pts[-1], (h[0] * math.cos(e), h[1] * math.cos(e), math.sin(e)), l))
            pts = [m(p) for p in pts]; h = m(h); ab = vet(h, (0, 0, 1)); n = f'pata_{lado}{i}_'      # giro positivo levanta
            prop = uni(menos(pts[4], pts[3])); cp = vet(ab, prop)
            poe(n + 'coxa', 'corpo', pts[0], [(0, 0, 1)], [[-42, 42]], pts[1], RAIO['coxa'])
            poe(n + 'mero', n + 'coxa', pts[1], [ab, uni(menos(pts[2], pts[1]))], [[-75, 48], [-18, 18]], pts[2], RAIO['mero'])
            poe(n + 'carpo', n + 'mero', pts[2], [ab], [[-75, 72]], pts[3], RAIO['carpo'])
            poe(n + 'propodo', n + 'carpo', pts[3], [cp], [[-16, 16]], pts[4], RAIO['propodo'])
            poe(n + 'dactilo', n + 'propodo', pts[4], [ab], [[-55, 40]], pts[5], RAIO['dactilo'], ponta=pts[5])
        b, me, ca, pa = (-19., -6., -17.), (-37., -10., -15.), (-50., -20., 9.), (-51., -38., 6.)
        u = uni((23., -48., -42.)); dentro = uni(vet(vet(u, (1., 0., .35)), u)); g = mais(mais(pa, u, 34.), dentro, 8.); tf = mais(mais(pa, u, 68.), dentro, 1.5); td = mais(mais(pa, u, 69.), dentro, 3.5); ab = vet(u, dentro)
        b, me, ca, pa, g, tf, td = [m(p) for p in (b, me, ca, pa, g, tf, td)]; ab = v(ab[0], -s * ab[1] * -1 if s < 0 else ab[1], ab[2]) if s > 0 else v(ab[0], -ab[1], -ab[2])
        n = f'pinca_{lado}_'; mer = uni(menos(ca, me)); dirc = uni(menos(pa, ca)); pal = uni(menos(tf, pa))
        poe(n + 'base', 'corpo', b, [(0, 0, 1), (0, 1, 0)], [[-40, 40], [-30, 30]], me, 6.)
        poe(n + 'mero', n + 'base', me, [uni(vet((0, 0, 1), mer)), mer], [[-60, 60], [-50, 50]], ca, 7.5)
        poe(n + 'carpo', n + 'mero', ca, [(0, 0, 1), (1, 0, 0)], [[-70, 70], [-60, 60]], pa, 8.5)
        poe(n + 'palma', n + 'carpo', pa, [(1, 0, 0), uni(vet(pal, (1, 0, 0)))], [[-60, 60], [-45, 45]], tf, 11.)
        poe(n + 'dedo', n + 'palma', g, [ab], [[-6, 42]], td, 4.5, ponta=td)
        o, t = m((-16.6, -27.3, 9.)), m((-21., -33., 19.))
        poe(f'olho_{lado}', 'corpo', o, [(1, 0, 0), (0, 1, 0)], [[-80, 25], [-80, 80]], t, 3.)
        poe(f'boca_{lado}', 'corpo', m((-5., -29., -3.)), [(0, 0, 1), (1, 0, 0)], [[-35, 35], [-20, 20]], m((-4.5, -32., -14.)), 4.)
        poe(f'antena_{lado}', 'corpo', m((-9., -31., 5.)), [(1, 0, 0), (0, 1, 0)], [[-40, 40], [-40, 40]], m((-12., -40., 10.)), .6)
        poe(f'antenula_{lado}', 'corpo', m((-4., -32., 4.)), [(1, 0, 0), (0, 1, 0)], [[-50, 50], [-50, 50]], m((-5., -37., 8.)), .7)
    for p in P.values():                  # mm -> m
        for k in ('pivo', 'fim', 'ponta'):
            if k in p: p[k] = [round(x / 1000., 6) for x in p[k]]
        p['raio'] = p['raio'] / 1000.; p['eixos'] = [[round(x, 6) for x in e] for e in p['eixos']]
    return dict(unidade='m', largura_carapaca=.08, provisorio=True, pecas=P, poses=dict(descanso={}))

if __name__ == '__main__': json.dump(monta(), open(sys.argv[1], 'w'), indent=0); print(len(monta()['pecas']), 'pecas')
