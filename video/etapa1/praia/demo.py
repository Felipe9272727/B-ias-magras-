"""Cena dos planos da praia na demo, para o renderizador do bloco LUZ (luz/render.py). Quem chama e o demo.sh.
op: onde=agua (planos a e b) | toca (plano c e prova da emenda, com a areia do bloco CHAO em volta do buraco)    corpo=cinza | <arquivo .blend do bloco CORPO> | 0    detalhe=1"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path += [p for p in (AQUI, B + '/luz', B + '/chao', B + '/andar', B + '/corpo') if p not in sys.path]
import costa as C, onda as O, roteiro as R
T = {}


def monta(cena, op):
    C.usa(op.get('onde', 'agua')); R.ondas(); import praia, cena_a; T['op'] = op
    if op.get('corpo', 'cinza') != '0' and C.ONDE == 'agua': obj = cena_a.corpo_cinza(cena) if op.get('corpo', 'cinza') == 'cinza' else cena_a.corpo_pronto(op['corpo']); print('CORPO', op.get('corpo', 'cinza'), len(obj), 'pecas', flush=True)
    T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1)), R.livre); return dict(nevoa=[])
def chao_do_buraco(cena, t, quadros, detalhe):
    """a areia do bloco CHAO em volta do buraco, dobrada na forma da praia: ela mergulha embaixo da minha a uns 6 m"""
    import bpy, chao, areia; chao.usa('A'); T['chao'] = areia.monta(cena, detalhe, t, quadros=quadros, coisas=T['op'].get('coisas', '1') == '1', provisao=False); 
    for nome in ('chao', 'graos_parados', 'graos_em_cima', 'graos_vivos'):
        o = bpy.data.objects.get(nome)
        if not o: continue
        me = o.data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); x, y = c[:, 0].astype(float), c[:, 1].astype(float); z0 = chao.altura(x, y, 0.); c[:, 2] += (C.dobra(x, y) - z0 * C.sobe(4.8, 6.2, np.hypot(x, y))).astype(np.float32); me.vertices.foreach_set('co', c.ravel()); me.update()
def plano(cena, nome, quadros, percurso):
    k = dict(R.FOCO[nome])
    if k.pop('pisadas', 0): k['marcas'] = R.marcas(np.load(T['op']['_mov'], allow_pickle=False)); print('MARCAS', [tuple(round(float(v), 3) for v in m) for m in k['marcas']], flush=True)
    T['praia'].foca(quadros, **k)
    if C.ONDE == 'toca': chao_do_buraco(cena, 0., quadros, 'aberta')
def atualiza(cena, t): T['praia'].atualiza(t); print('PREPARA t=%.3f %.1f s' % (t, T['praia'].seg), flush=True)
