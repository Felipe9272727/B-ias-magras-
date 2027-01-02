"""m_costa: a praia aprovada inteira (areia, agua, pedra, planta, Teide), com a malha igual ao longo do voo."""
import costa as C, onda as O
T = {}
ONDAS = ((-12.4, 3.9, 31), (-6.2, 4.2, 32), (.2, 3.95, 33), (5.4, 4.3, 34), (11.6, 4.0, 35), (17.5, 4.1, 36))


def monta(cena, op, plano): C.usa('agua'); O.usa(list(ONDAS)); import praia; T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1)))
def plano(cena, nome, quadros): T['praia'].foca(quadros, s=5., l=0., com_graos=None, voo=(-8., 38., -.6, 11., .02), atras=3.)
def atualiza(cena, t): T['praia'].atualiza(t); print('PREPARA t=%.2f %.1f s' % (t, T['praia'].seg), flush=True)
