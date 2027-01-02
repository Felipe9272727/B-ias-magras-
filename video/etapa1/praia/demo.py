"""Cena dos planos da praia na demo, para o renderizador do bloco LUZ (luz/render.py). Quem chama e o demo.sh.
op: onde=agua (planos a e b) | toca (plano c)    corpo=cinza | <arquivo .blend do bloco CORPO> | 0    detalhe=1"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path += [p for p in (AQUI, B + '/luz', B + '/chao', B + '/andar', B + '/corpo') if p not in sys.path]
import costa as C, onda as O, roteiro as R
T = {}


def monta(cena, op):
    C.usa(op.get('onde', 'agua')); R.ondas(); import praia, cena_a
    if op.get('corpo', 'cinza') != '0' and C.ONDE == 'agua': obj = cena_a.corpo_cinza(cena) if op.get('corpo', 'cinza') == 'cinza' else cena_a.corpo_pronto(op['corpo']); print('CORPO', op.get('corpo', 'cinza'), len(obj), 'pecas', flush=True)
    T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1)), R.livre); return dict(nevoa=[])
def plano(cena, nome, quadros, percurso): T['praia'].foca(quadros, **R.FOCO[nome])
def atualiza(cena, t): T['praia'].atualiza(t); print('PREPARA t=%.3f %.1f s' % (t, T['praia'].seg), flush=True)
