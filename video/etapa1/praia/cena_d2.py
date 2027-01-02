"""A subida do fim da demo (camera D2 do bloco LUZ) com a praia desta pasta, para eu conferir a minha areia no quadro que vai para o filme. Quem chama e o d2.sh.
A cena e a do bloco LUZ sem mudar nada; aqui so entram provas: cartao=1 (cinza de 18%), linear=1 (cor sem curva), tira=relevo|cor|..., mancha=.8 (quadrado de graos de verdade no meio da malha)"""
import os, sys
B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path[:0] = [B + '/luz', B + '/chao', B + '/andar', B + '/corpo']
import cena_a, demo


def monta(cena, op): demo.T['op'] = op; return cena_a.monta(cena, op)
def plano(cena, nome, quadros, percurso):
    cena_a.plano(cena, nome, quadros, percurso); op = demo.T['op']; x, y = -.9, 3.
    if op.get('tira'): demo.tira(op['tira'])
    if op.get('mancha'): demo.mancha(float(op['mancha']), x, y)
    if op.get('cartao') == '1': demo.cartao(cena, x + 1., y, .25)
    if op.get('linear') == '1': cena.view_settings.look = 'None'; cena.view_settings.view_transform = 'Standard'
atualiza = cena_a.atualiza
