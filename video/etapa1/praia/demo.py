"""Cena dos planos da praia na demo, para o renderizador do bloco LUZ (luz/render.py). Quem chama e o demo.sh.
op: onde=agua (planos a e b) | toca (prova da emenda, com a areia do bloco CHAO em volta do buraco)    corpo=corpo_krav_v1.blend (insumo do bloco CORPO) | cinza | 0    detalhe=1"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path += [p for p in (AQUI, B + '/luz', B + '/chao', B + '/andar', B + '/corpo') if p not in sys.path]
import costa as C, onda as O, roteiro as R
T = {}; CORPO = 'corpo_krav_v1.blend'


def monta(cena, op):
    if op.get('onde', 'agua') == 'agua': os.environ['CHAO_SEM_REACAO'] = '1'             # a areia simulada e do buraco; aqui nao ha buraco
    C.usa(op.get('onde', 'agua')); R.ondas(); import praia, cena_a; T['op'] = op
    if op.get('corpo', CORPO) != '0' and C.ONDE == 'agua': obj = cena_a.corpo_cinza(cena) if op.get('corpo', CORPO) == 'cinza' else cena_a.corpo_pronto(op.get('corpo', CORPO)); print('CORPO', op.get('corpo', CORPO), len(obj), 'pecas', flush=True)
    T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1)), R.livre); return dict(nevoa=[])
def chao_do_buraco(cena, quadros, detalhe):
    """a areia do bloco CHAO em volta do buraco, na forma da praia. Ela mergulha embaixo da minha a uns 6 m; ali o relevo proprio dela ja sumiu"""
    import chao, areia; chao.usa('A'); chao.usa_dobra(lambda x, y: C.dobra(x, y) - chao.CHAOS['A'](x, y) * C.sobe(4.4, 5.6, np.hypot(x, y))); T['chao'] = areia.monta(cena, detalhe, 0., quadros=quadros, coisas=T['op'].get('coisas', '1') == '1', provisao=False)
def cartao(cena, x, y, m=.025):
    """prova de exposicao: cartao cinza de 18% deitado ao sol, de 2m de lado, 3 cm acima da areia"""
    import bpy; z = float(C.altura(np.array(x), np.array(y))) + .03; me = bpy.data.meshes.new('cartao'); me.from_pydata([(x + a, y + b, z) for a, b in ((-m, -m), (m, -m), (m, m), (-m, m))], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new('cartao'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.18, .18, .18, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m); cena.collection.objects.link(bpy.data.objects.new('cartao', me))
def tira(qual):
    """so para achar por que a areia pintada clareia de longe: desliga uma parte do material por vez"""
    import bpy
    for m in bpy.data.materials:
        if not m.use_nodes or not (m.name.startswith('areia') or m.name == 'praia_areia'): continue
        for n in list(m.node_tree.nodes):
            if n.type == 'BSDF_DIFFUSE' and qual == 'relevo': [m.node_tree.links.remove(k) for k in list(n.inputs['Normal'].links)]
            if n.type == 'BSDF_DIFFUSE' and qual == 'rugoso': n.inputs['Roughness'].default_value = 0.
            if n.type == 'BSDF_DIFFUSE' and qual == 'cor': [m.node_tree.links.remove(k) for k in list(n.inputs['Color'].links)]; n.inputs['Color'].default_value = (.14, .127, .124, 1)
            if n.type == 'BSDF_GLOSSY' and qual == 'faisca': [m.node_tree.links.remove(k) for k in list(n.inputs['Color'].links)]; n.inputs['Color'].default_value = (0, 0, 0, 1)
        print('TIRA', qual, m.name, flush=True)
def mancha(lado, x0=-.5, y0=3.6):
    """quadrado de graos de verdade do bloco CHAO no meio da malha pintada dele: diz se a malha tem a cor certa nesta camera e neste sol"""
    import bpy, areia, graos; me = bpy.data.objects['chao'].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m = (abs(v[:, 0] - x0) < lado / 2) & (abs(v[:, 1] - y0) < lado / 2)
    a = me.attributes['perto'].data; p = np.empty(len(a), np.float32); a.foreach_get('value', p); p[m] = 1; a.foreach_set('value', p); me.update(); h = .05; n = round(lado / h)
    g = graos.junta([graos.sorteia(c, (x0 - lado / 2 + i * h, x0 - lado / 2 + (i + 1) * h, y0 - lado / 2 + j * h, y0 - lado / 2 + (j + 1) * h), None, 0.) for c in ('grosso', 'fino', 'graudo') for i in range(n) for j in range(n)]); areia.planta('mancha', g, areia.arvore_instancias(areia.colecao_graos(1, 2))); print('MANCHA', len(g['tom']), 'graos,', int(m.sum()), 'pontos da malha', flush=True)
def plano(cena, nome, quadros, percurso):
    cena.view_settings.look = R.VISUAL
    if T['op'].get('cartao') == '1' and 'cartao' not in T: T['cartao'] = cartao(cena, *((.17, .47) if C.ONDE == 'agua' else (.9, 7.2, .30)))
    if T['op'].get('linear') == '1': cena.view_settings.look = 'None'; cena.view_settings.view_transform = 'Standard'             # so para medir cor contra o cartao
    k = dict(R.FOCO[nome])
    if T['op'].get('umida'): R.UMIDA = float(T['op']['umida'])
    if k.pop('pisadas', 0): T['praia'].andar = dict(np.load(T['op']['_mov'], allow_pickle=False)); k['marcas'] = R.marcas(T['praia'].andar); print('MARCAS', [tuple(round(float(v), 3) for v in m) for m in k['marcas']], flush=True)
    T['praia'].foca(quadros, **k)
    if C.ONDE == 'toca': chao_do_buraco(cena, quadros, 'aberta')
    if T['op'].get('tira'): tira(T['op']['tira'])
    if T['op'].get('mancha'): mancha(float(T['op']['mancha']))
def atualiza(cena, t): T['praia'].atualiza(t); import resource; print('PREPARA t=%.3f %.1f s, memoria no pico %.1f GB, %d bolhas' % (t, T['praia'].seg, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20, getattr(T['praia'], 'n_bolhas', 0)), flush=True)
