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
def espia(f):
    """so para achar defeito: se a montagem cai, mostra de que nos sao feitos os materiais de alga"""
    import bpy
    try: return f()
    except StopIteration:
        for o in bpy.data.objects:
            if o.name.startswith('kelp'): print('ALGA', o.name, [(m.name, m.library_weak_reference and m.library_weak_reference.filepath, sorted({n.type for n in m.node_tree.nodes})) for m in o.data.materials], flush=True)
        raise
def chao_do_buraco(cena, quadros, detalhe):
    """a areia do bloco CHAO em volta do buraco, na forma da praia. Ela mergulha embaixo da minha a uns 6 m; ali o relevo proprio dela ja sumiu"""
    import chao, areia; chao.usa('A'); chao.usa_dobra(lambda x, y: C.dobra(x, y) - chao.CHAOS['A'](x, y) * C.sobe(4.4, 5.6, np.hypot(x, y))); [m.__setitem__('chao', 1) for m in __import__('bpy').data.materials]; T['chao'] = areia.monta(cena, detalhe, 0., quadros=quadros, coisas=T['op'].get('coisas', '1') == '1', provisao=False) if T['op'].get('espia') != '1' else espia(lambda: areia.monta(cena, detalhe, 0., quadros=quadros, provisao=False))
def cartao(cena, x, y):
    """prova de exposicao: cartao cinza de 18% deitado ao sol, 5 cm de lado, 3 cm acima da areia"""
    import bpy; z = float(C.altura(np.array(x), np.array(y))) + .03; me = bpy.data.meshes.new('cartao'); me.from_pydata([(x + a, y + b, z) for a, b in ((-.025, -.025), (.025, -.025), (.025, .025), (-.025, .025))], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new('cartao'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.18, .18, .18, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m); cena.collection.objects.link(bpy.data.objects.new('cartao', me))
def plano(cena, nome, quadros, percurso):
    cena.view_settings.look = R.VISUAL
    if T['op'].get('cartao') == '1' and 'cartao' not in T: T['cartao'] = cartao(cena, .17, .47)
    k = dict(R.FOCO[nome])
    if T['op'].get('umida'): R.UMIDA = float(T['op']['umida'])
    if k.pop('pisadas', 0): k['marcas'] = R.marcas(np.load(T['op']['_mov'], allow_pickle=False)); print('MARCAS', [tuple(round(float(v), 3) for v in m) for m in k['marcas']], flush=True)
    T['praia'].foca(quadros, **k)
    if C.ONDE == 'toca': chao_do_buraco(cena, quadros, 'aberta')
def atualiza(cena, t): T['praia'].atualiza(t); print('PREPARA t=%.3f %.1f s' % (t, T['praia'].seg), flush=True)
