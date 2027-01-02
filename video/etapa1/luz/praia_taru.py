"""praia_taru.py: os planos (a) e (b) do bloco PRAIA com o bicho vestido (corpo, pele e rosto). A cena é a demo.py dela, sem mudar nada; aqui só troca quem abre o corpo e entram as peças do rosto no movimento.
Quem chama: praia/demo.sh com cena=luz/praia_taru.py corpo=taru_pronto_*.blend (ver praia.sh)"""
import os, re, sys
P = os.environ['PRAIA_DEMO']; P in sys.path or sys.path.insert(1, P)
import demo
from demo import plano


def monta(cena, op):
    import cena_a, taru
    arq = op['corpo']; v = re.match(r'taru_pronto_(v\d+)', os.path.basename(arq)); assert v, f'praia_taru.py só abre o bicho vestido, não {arq}'; taru.VERSAO = os.environ['TARU'] = v[1]; taru.T = f'{taru.PH}/taru_{v[1]}/video/etapa1'
    cena_a.corpo_pronto = cena_a.corpo_taru; r = demo.monta(cena, op); r['mexe'] = taru.mexe; return r


def atualiza(cena, t):
    import taru
    taru.lente(cena); demo.atualiza(cena, t)
