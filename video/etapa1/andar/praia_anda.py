"""python3 praia_anda.py <pasta praia> <pasta do chao.py> <esqueleto.json> <saida.npz> [dt grosso]: o andar dos planos (a) e (b) da demo, no caminho e no relógio do roteiro.py da PRAIA.
Água e areia molhada: arrancadas curtas; para um instante quando a onda passa por ele; no seco, arrancadas mais longas. O peso do casco (rolagem e altura) é o da cena A, mirado na captura."""
import sys
import numpy as np
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import passos, planos
# (hora, m/s). Os vales e picos ficam na faixa da captura (0,5 a 2,5 larguras de casco por segundo); a parada de 2,05 a 2,70 s é a onda 14 passando por ele
AGUA = [(-.60, 0), (-.15, .105), (.25, .060), (.62, .125), (1.02, .052), (1.45, .118), (2.05, 0)]
SECO = [(2.70, 0), (3.00, .125), (3.38, .060), (3.76, .140), (4.16, .060), (4.60, .150), (5.05, .060), (5.52, .160), (6.15, .050), (6.80, .140), (7.55, .038), (8.02, .120), (8.62, .030), (9.25, .140), (9.95, .050), (10.5, .11), (10.9, .0)]


def plano(roteiro):
    (x0, y0), (x1, y1) = roteiro.CAMINHO
    u = np.array([x1 - x0, y1 - y0]); u = u / np.hypot(*u)
    base = np.array([x0, y0])
    def corre(no):
        x = np.arange(no[0][0], no[-1][0] + passos.DT, passos.DT); v = np.zeros_like(x)
        for (a, va), (b, vb) in zip(no, no[1:]):
            m = (x >= a) & (x <= b); v[m] = va + (vb - va) * passos.suave((x[m] - a) / (b - a))
        return x, np.cumsum(v) * passos.DT
    # tudo vezes um fator só, para passar pelos lugares do roteiro: x(0) = -0,195, x(6) = 0,187, x(10) = 0,455
    (ta, sa), (tb, sb) = corre(AGUA), corre(SECO)
    s = lambda t: float(np.interp(t, ta, sa) + np.interp(t, tb, sb))
    f = (.455 + .195) / (u[0] * (s(10.) - s(0.)))
    p0 = base + u * ((-.195 - x0) / u[0] - f * s(0.))
    m = base + u * ((-.195 - x0) / u[0] + f * (s(2.3) - s(0.)))
    fim = base + u * ((-.195 - x0) / u[0] + f * (s(11.) - s(0.)))
    print('fator %.3f; x em 0, 2,3, 6 e 10 s:' % f, [round(float((p0 + u * f * s(t))[0]), 3) for t in (0, 2.3, 6, 10)])
    no = lambda L: [(t, v * f) for t, v in L]
    a = roteiro.andar()
    a.update(andar=[dict(perfil=no(AGUA), rumo=u, ate=m, varia=.12, passo=.85), dict(perfil=no(SECO), rumo=u, ate=fim, varia=.12, passo=.85)], casco_pesa=planos.PESA,
             alto=planos.ALTO_ANDA, longe=.975, recua2=.004, ordem=.007, dobra_no_ar=.16, vao=.0080, teto=dict(D=.058), pinca=dict(E=dict(planos.MAOS['D'], pos=(.018, -.074, .0190)), D=planos.MAOS['D']))      # tudo o que a v23 da cena A aprendeu; aqui não há trouxa
    a['semente'] = 27                                                        # o melhor de 48 sorteios de passada (semente.py): nenhum pé fora do alcance e nenhuma pata na outra
    a['rumo'] = 20.                                                          # com os 27 graus do roteiro o passo saía muito de viés e as patas vizinhas se cruzavam
    a.pop('arfa', None)                                                      # o casco inclina para trás o mesmo que na cena A: com os 29 graus de antes as patas não chegavam
    return a


def arma(praia_modulos=None):
    import chao, costa, roteiro
    costa.usa('agua'); roteiro.ondas()
    return plano(roteiro), costa, roteiro


if __name__ == '__main__':
    p, costa, roteiro = arma()
    m = passos.anda(p, passos.Esqueleto(sys.argv[3]), costa.altura, roteiro.AFUNDA)
    passos.grava(sys.argv[4], m)
    print('ANDAR', m['mundo'].shape, 'qps', m['qps'], 'pisadas', len(m['pisadas']))
