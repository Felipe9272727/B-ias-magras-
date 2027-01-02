# taru.py: o bicho inteiro (corpo + pele + rosto) num arquivo só. Vestir leva uns 13 min de processador, então ele é feito uma vez no GitHub e a cena só abre o pronto.
#   blender -b --python-exit-code 7 -P luz/taru.py -- <saida.blend>        veste e salva (quem chama é o taru.sh)
# na cena: corpo=taru_*.blend abre o pronto; corpo=monta veste na hora (só para conferir que o arquivo dá a mesma imagem)
import json, os, sys, time
import bpy
import numpy as np
PH = os.environ.get('PH', '.'); VERSAO = os.environ.get('TARU', 'v1'); T = f'{PH}/taru_{VERSAO}/video/etapa1'; ROSTO = os.environ.get('ROSTO', 'v1'); CORPO = os.environ.get('TCORPO', 'v8'); PELE = os.environ.get('PELE', 'pele_krav_v9.blend'); NIVEL = os.environ.get('NIVEL', 'perto')          # NIVEL=foto: patas e pinças leem a foto assada; casco e rosto seguem no cálculo
PECA = dict(molhado=.3, areia=.2, espiral=1.)           # semente 0 e espiral 1 = o Taru, como nas provas do bloco ROSTO


def caminhos():
    """carrega os módulos dos três blocos e tira as pastas do caminho, para nenhum nome deles esconder módulo da cena"""
    if 'encaixa' in sys.modules: return
    P = [f'{T}/{b}' for b in ('rosto', 'pele', 'corpo')]; sys.modules.pop('krav', None); sys.path[:0] = P
    import recorte, krav, encaixa, vida, pele, bruto; assert recorte.__file__.startswith(P[0]), recorte.__file__         # o CORPO também tem um recorte.py; vale o do ROSTO
    sys.path[:] = [q for q in sys.path if os.path.abspath(q) not in [os.path.abspath(x) for x in P]]
def arquivos(): return f'{PH}/corpo_krav_{CORPO}.blend', f'{PH}/corpo_esqueleto_{CORPO}.json', f'{PH}/rosto_{ROSTO}.blend', f'{PH}/rosto_esqueleto_{ROSTO}.json'


def veste():
    """a receita do bloco ROSTO, na ordem dele: nada de pele.prepara depois do recorte, nada de krav_casca direto"""
    caminhos(); import encaixa; t = time.time(); obj, _ = encaixa.bicho(*arquivos(), peso='perto', veste=True, pronta=f'{PH}/{PELE}'); print('TARU preparado em', round(time.time() - t), 's', flush=True)
    fora = encaixa.veste(obj, 0, nivel=NIVEL, **PECA); print('TARU vestido em', round(time.time() - t), 's;', len(obj), 'peças e', len(fora), 'avulsos (cerda, grão, craca); faces', sum(len(o.data.polygons) for o in [*obj.values(), *fora]), flush=True)
    for n, o in obj.items(): o['peca'] = n
    soltos = [o.name for o in fora if o.parent is None]; assert not soltos, f'avulso sem peça não acompanharia o bicho: {soltos[:5]}'
    return obj


def abre(arq):
    with bpy.data.libraries.load(arq, link=False) as (de, pa): pa.objects = list(de.objects)
    for o in pa.objects: bpy.context.scene.collection.objects.link(o)
    r = {o['peca']: o for o in pa.objects if 'peca' in o}; errado = [n for n, o in r.items() if o.name != n]; assert r and not errado, f'nome trocado ao abrir: {errado[:5]}'
    print('TARU aberto pronto:', len(r), 'peças,', len(pa.objects) - len(r), 'avulsos', flush=True)
    doura(); return r


# a cor da espiral, em luz (não em tela). beira: pigmento ralo, mel; meio: pigmento cheio, ouro-velho; cobre: quanto ele tapa a casca, em manchas de 1 a 4 mm; casca: quanto a mancha da casca passa por cima; risco: quanto os arranhões arrancam; mica: o brilho, só de raspão
OURO = dict(beira=(.64, .385, .055), meio=(.415, .222, .026), cobre=(.60, .93), casca=.42, risco=.75, mica=.34, liso=.84)
def doura():
    """a espiral do Taru precisa ser lida como dourada (o narrador diz "essa espiral dourada"). A pele pinta a marca multiplicando a casca por um ocre escuro, e sai marrom: aqui o mesmo desenho vira pigmento ouro-velho, mais escuro no meio do traço, falhado na beira e arranhado, com a mancha da casca por baixo e por cima. A sujeira e os grãos da pele continuam vindo depois dele"""
    perto = lambda v, c: len(v) >= 3 and np.allclose(v[:3], c, atol=.002); feitos = 0; vet = lambda e: hasattr(e, 'default_value') and hasattr(e.default_value, '__len__')
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        T = m.node_tree; cor = [n for n in T.nodes if any(vet(e) and perto(e.default_value, (.43, .255, .030)) for e in n.inputs)]
        if not cor: continue
        if len(cor) != 1: print('AVISO DOURA: não achei a cor da marca em', m.name, len(cor), flush=True); continue
        for e in cor[0].inputs:
            if vet(e) and perto(e.default_value, (.43, .255, .030)): e.default_value = (*OURO['beira'], *list(e.default_value)[3:])
            elif vet(e) and perto(e.default_value, (.215, .122, .012)): e.default_value = (*OURO['meio'], *list(e.default_value)[3:])
        sai = lambda n: [k for o in n.outputs for k in o.links]; fat = lambda n: next(e for e in n.inputs if e.enabled and e.name in ('Fac', 'Factor') and e.type == 'VALUE'); lig = T.links.new
        def conta(op, a, b=None, c=None, prende=False):
            n = T.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = prende
            for e, v in zip(n.inputs, (a, b, c)):
                if v is not None: lig(v, e) if isinstance(v, bpy.types.NodeSocket) else setattr(e, 'default_value', v)
            return n.outputs[0]
        def ruido(escala, det, rug, estica=(1., 1., 1.)):
            x = T.nodes.new('ShaderNodeTexCoord'); k = T.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = estica; k.inputs['Rotation'].default_value = (.4, .7, .3); lig(x.outputs['Object'], k.inputs['Vector']); n = T.nodes.new('ShaderNodeTexNoise'); lig(k.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rug; return n.outputs[0]
        faixa = lambda v, a, b, c=0., d=1.: conta('MULTIPLY_ADD', conta('DIVIDE', conta('SUBTRACT', v, a), b - a, prende=True), d - c, c)
        vezes = sai(cor[0])[0].to_node; fora = sai(vezes)[0].to_node; pg = fat(fora).links[0].from_socket; casca = next(e for e in vezes.inputs if e.enabled and e.type == 'RGBA' and e.links and e.links[0].from_node != cor[0]).links[0].from_socket          # pg: quanto pigmento a pele põe em cada ponto
        mancha = ruido(420., 5., .68); risco = faixa(ruido(260., 3., .55, (9., 1., 1.)), .64, .72)
        novo = conta('DIVIDE', conta('SUBTRACT', conta('MULTIPLY_ADD', conta('SUBTRACT', mancha, .5), 1.5, pg), .30), .45, prende=True); novo = conta('MULTIPLY', novo, conta('SUBTRACT', 1., conta('MULTIPLY', risco, OURO['risco'])))                     # falha na beira e nos riscos
        lig(conta('MULTIPLY', conta('GREATER_THAN', pg, .02), novo), fat(fora)); vezes.blend_type = 'MIX'; lig(faixa(mancha, .36, .62, *OURO['cobre']), fat(vezes))
        k = T.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; lig(casca, k.inputs[0]); k.inputs['Scale'].default_value = 1.75; x = T.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = OURO['casca']; lig(sai(cor[0])[0].from_socket, x.inputs[6]); lig(k.outputs[0], x.inputs[7]); alvo = next(k_ for k_ in sai(cor[0]) if k_.to_node == vezes).to_socket; lig(x.outputs[2], alvo)
        w = T.nodes.new('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value = .38; raspao = conta('MULTIPLY', conta('MULTIPLY', w.outputs['Facing'], novo), OURO['mica'])
        for b in [n for n in T.nodes if n.type == 'BSDF_PRINCIPLED']:
            if not b.inputs['Metallic'].links: lig(conta('MULTIPLY', raspao, conta('GREATER_THAN', pg, .02)), b.inputs['Metallic'])
            e = b.inputs['Roughness']; velho = e.links[0].from_socket if e.links else e.default_value; lig(conta('MULTIPLY', conta('MULTIPLY_ADD', pg, OURO['liso'] - 1, 1.), velho), e)
        feitos += 1
    print('ESPIRAL dourada em', feitos, 'material(is)' if feitos else 'AVISO: nenhum material; a marca sai marrom', flush=True)


def mexe(mov):
    """o movimento do ANDAR é do corpo: aqui entram as peças do rosto, presas ao corpo e com os gestos do bloco ROSTO (sem evento: parado, só a antênula dá um toque). Saem os olhos do escaneamento"""
    caminhos(); import krav, encaixa, vida
    a = arquivos(); esq = krav.le_esqueleto(encaixa.junta_esqueletos(a[1], a[3])); p = esq['poses']['olho_recolhe']; dele = lambda n: n.startswith(('olho_', 'dobra_olho_')); fica = [i for i, n in enumerate(mov['pecas']) if not dele(n)]; novas = [n for n in krav.le_esqueleto(a[3])['ordem']]
    W = np.asarray(mov['mundo'], float); c = mov['pecas'].index('corpo'); desc = esq['poses']['descanso']; E = np.empty((len(W), len(novas), 4, 4))
    rec = mov.get('recolhe'); olhos = vida.olhos_do_andar(mov, a[3], **({} if rec is None else dict(rec=dict(E=np.asarray(rec)[:, 0], D=np.asarray(rec)[:, 1]))))       # o ANDAR manda o giro do olho, o ROSTO traduz para a junta dele (copiar a matriz atravessa a casca)
    gestos = [tuple(x) for x in json.loads(str(mov['rosto_eventos']))] if 'rosto_eventos' in mov else []; semente = int(mov['rosto_semente']) if 'rosto_semente' in mov else 0; antena = np.asarray(mov['antena'], float) if 'antena' in mov else None       # cada bicho com a boca e as antênulas na sua hora (abertura)
    for q in range(len(W)):
        ang = vida.rosto(q / mov['qps'], gestos, semente, recolhe=(p['olho_E'][0], p['olho_D'][0]))
        for n, v in olhos.items(): ang[n] = [x + y for x, y in zip(ang[n], v[q])]
        if antena is not None:
            for k, n in enumerate(('antena_E', 'antena_D')): ang[n] = [x + y for x, y in zip(ang[n], antena[q, k])] + list(ang[n][len(antena[q, k]):])
        M = krav.mundo(esq, {**desc, **ang}, W[q, c])
        for k, n in enumerate(novas): E[q, k] = krav.do_objeto(esq, M, n)
    confere_olhar(mov, esq, E, novas, c)
    return dict(mov, pecas=[mov['pecas'][i] for i in fica] + novas, mundo=np.concatenate([W[:, fica], E], 1))


def confere_olhar(mov, esq, E, novas, c):
    """a série do olhar do ANDAR chegou ao olho do rosto? Diz, em alguns instantes, quanto a córnea foi para a frente e para baixo em relação ao começo do plano, vista do corpo"""
    if mov.get('mira') is None: print('AVISO OLHAR: o movimento veio sem a série mira; os olhos não baixam', flush=True); return
    W = np.asarray(mov['mundo'], float); mi = np.asarray(mov['mira'], float); q0 = min(int(6 * mov['qps']), len(W) - 1); pior = 0.
    def lugar(l, q):
        return np.linalg.inv(W[q, c]) @ E[q, novas.index('olho_' + l)]
    for t in (6., 7.3, 9.2, 12., 13.5, 16.5):
        q = min(int(round(t * mov['qps'])), len(W) - 1); L = []
        for i, l in enumerate('ED'):
            a, b = lugar(l, q0), lugar(l, q); R = b[:3, :3] @ a[:3, :3].T; gira = float(np.degrees(np.arctan2(R[2, 1], R[2, 2]))); L.append('%s pediu %.0f, tombou %.1f graus' % (l, mi[q, i, 0], gira)); pior = max(pior, abs(abs(gira) - abs(mi[q, i, 0] - mi[q0, i, 0])))
        print('OLHAR %.1f s:' % t, '; '.join(L), flush=True)
    print('OLHAR maior diferença entre o pedido e o olho: %.1f graus' % pior, flush=True)


def lente(cena):
    """quanto vale um ponto de tela, para o material escolher o detalhe (a mesma conta de pele.lente)"""
    c = cena.camera.data; cena['kr_pix'] = float(c.sensor_width / c.lens / (cena.render.resolution_x * cena.render.resolution_percentage / 100))


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); veste(); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); s = sys.argv[sys.argv.index('--') + 1]
    bpy.ops.wm.save_as_mainfile(filepath=s, compress=True); print('SALVO', s, os.path.getsize(s) // 2 ** 20, 'MB', flush=True)
