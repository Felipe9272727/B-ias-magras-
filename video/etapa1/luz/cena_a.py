# cena_a.py: a Cena A montada com as peças de verdade dos outros blocos (versões travadas em blocos.txt; quem busca é o traz.sh).
# O que um bloco ainda não publicou entra com peça provisória e aviso no registro. Opções (op):
#   corpo=cinza | nenhum (praia sem bicho) | <arquivo ou insumo .blend do bloco CORPO>    alivia=1 | 0 (junta os grãos parados: mesma imagem, menos tempo)    concha=0 (tamanho da concha clara)    chao=blocos | simples    coisas=1 | 0 (planta, pedra, concha, alga)    fundo=praia (a costa de verdade, do bloco PRAIA) | 1 (provisório) | 0
#   detalhe=P1:aberta,P2:media,...   quanto detalhe de areia cada plano pede ao bloco CHÃO (aberta, media, macro)
import glob, json, os, sys, time, re
import bpy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); PH = os.environ.get('PH', '.'); B = f'{PH}/blocos/video/etapa1'; sys.path += [AQUI] + [f'{B}/{b}' for b in ('chao', 'andar', 'corpo', 'praia')]
import cena_prova
TEM = {}; DETALHE = dict(P1='aberta', P2='media', P3='media', P4='media', R='macro', D1='media', D2='aberta'); FIM = 20.       # depois do fim da cena a areia fica como acabou


def corpo_cinza(cena):
    """as formas de argila da prova do ANDAR, feitas do esqueleto: proporção certa, sem pele"""
    import passos
    fonte = open(f'{B}/andar/cinza.py').read(); formas = fonte[fonte.index('def malha('):fonte.index('\nobj = {}')]; tinta = fonte[fonte.index('def argila('):fonte.index('\n\n', fonte.index('TOM = dict('))]; e = passos.Esqueleto(f'{PH}/krav_esqueleto.json')
    n = dict(bpy=bpy, np=np, passos=passos, c=cena, esq=e); exec(tinta, n); exec(formas, n); obj = {}
    for p in e.nomes:
        r = n['peca'](p); (V, F), tom = r[0], r[1]; k = len(F)
        if len(r) > 2: V, F = n['junta_malhas']((V, F), r[2])
        o = n['malha'](p, V, F, n['TOM'][tom], e.p[p]['pivo']); o.data.name = p
        if len(r) > 2: o.data.materials.append(n['TOM']['olho']); o.data.polygons.foreach_set('material_index', [0] * k + [1] * (len(o.data.polygons) - k))
        obj[p] = o
    return obj


def traz_insumo(arq):
    if os.path.exists(arq): return arq
    import subprocess; nome = os.path.basename(arq); arq = f'{PH}/{nome}'
    x = f'{arq}.{os.getpid()}'
    if not os.path.exists(arq): subprocess.run(['curl', '-fsSL', '--retry', '4', '-o', x, f'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/{nome}'], check=True); os.replace(x, arq)
    return arq


def corpo_pronto(arq): import krav; return krav.carrega(traz_insumo(arq), 'perto')


def corpo_taru(arq):
    """o bicho com pele e rosto: aberto pronto, ou vestido na hora (corpo=monta)"""
    import taru
    return taru.veste() if arq == 'monta' else taru.abre(traz_insumo(arq))


def trouxa_do_chao(mov):
    """depois que a trouxa para no fundo, quem manda nela é o bloco CHÃO (puxa.provisao): a areia nova a assenta alguns milímetros, e a peça do ANDAR a deixaria por cima. Até lá vale a do ANDAR, que casa com os dedos"""
    if 'provisao' not in mov['pecas']: return mov
    try: import chao, puxa
    except ImportError: return mov
    antes, chao._qual = chao._qual, 'A'          # a conta da trouxa é sobre o chão da cova, mesmo nos planos em que a praia já trocou o chão (P1)
    try: return _trouxa(mov, puxa)
    finally: chao._qual = antes
def _trouxa(mov, puxa):
    para = puxa.MARCOS.get('trouxa_se_acomoda_sozinha', (0, 99.))[1]; T = np.arange(len(mov['mundo'])) / mov['qps']; q = np.flatnonzero(T >= para); i = mov['pecas'].index('provisao')
    if not len(q): return mov
    N = np.stack([np.asarray(puxa.provisao(float(t)), float) for t in T[q]]); W = np.array(mov['mundo']); pulo = 1000 * float(np.linalg.norm(N[0][:3, 3] - W[q[0], i, :3, 3])); desce = 1000 * float(N[0][2, 3] - N[-1][2, 3])
    if pulo > 1.: print('AVISO TROUXA: a areia deste commit é de outro relógio (%.1f mm de diferença aos %.2f s); fica a do ANDAR' % (pulo, para), flush=True); return mov
    W[q, i] = N.astype(W.dtype); print('TROUXA: dos %.2f s em diante vem do bloco CHÃO (emenda de %.2f mm; assenta %.1f mm até o fim)' % (para, pulo, desce), flush=True); return dict(mov, mundo=W)


def cova_travada(chao):
    """a areia simulada em uso (v2) é anterior ao mapa de altura que o CHÃO novo guarda no mesmo arquivo: sem mapa, a malha por baixo segue os próprios grãos (Reacao.piso)"""
    if not hasattr(chao, 'usa_mapa') or getattr(chao, 'mapa_inteiro', None): return
    chao.mapa_inteiro = chao.usa_mapa
    def usa_mapa(d):
        if 'mapa_cel' in getattr(d, 'files', d): return chao.mapa_inteiro(d)
        c = np.array(d['caixa'], float); cel = .002; chao._mapa = dict(marca=str(d['marca']), caixa=c, t0=float(d['t0']), cel=cel, qps=15., patas=False, muda=np.zeros((2, int(round((c[4] - c[1]) / cel)), int(round((c[3] - c[0]) / cel)))))
    chao.usa_mapa = usa_mapa


def monta(cena, op):
    arq = op.get('corpo', 'cinza'); TEM.clear(); TEM.update(op=op, chao=None, novos=[], taru=arq == 'monta' or os.path.basename(arq).startswith('taru_')); v = re.match(r'taru_pronto_(v\d+)', os.path.basename(arq)); v and os.environ.update(TARU=v[1]); obj = {} if arq == 'nenhum' else corpo_cinza(cena) if arq == 'cinza' else corpo_taru(arq) if TEM['taru'] else corpo_pronto(arq); TEM['bicho'] = set(obj.values()) if isinstance(obj, dict) else set(); print('CORPO', arq, len(obj), 'peças', flush=True)
    import chao; chao.usa('A'); cova_travada(chao); d = np.load(op['_mov'], allow_pickle=False) if op.get('_mov', '').endswith('.npz') else {}
    if 'pisadas' in d and hasattr(chao, 'pisadas_do_andar'): chao.pisadas(chao.pisadas_do_andar(d)); print('PISADAS', len(d['pisadas']), flush=True)
    if 'provisao' in op['_pecas'] and arq != 'nenhum':
        try: import coisas; coisas.provisao()
        except Exception as e: print('AVISO trouxa do bloco CHÃO falhou, vai a provisória:', repr(e)[:200], flush=True); cena_prova.faz_boneco(['provisao'])
    if op.get('cartoes') == '1': cartoes(cena)
    cor_do_bicho('antes do areal'); memoria('bicho'); fundo = op.get('fundo', 'praia')
    if fundo == 'praia' and op.get('_planos') and set(op['_planos']) <= set(op.get('_sem_costa', ())): fundo = '0'; print('PRAIA fora: estes planos não enxergam além de 1 m', op['_planos'], flush=True)
    TEM['praia'] = monta_praia(cena, op) if fundo == 'praia' else None; fundo = fundo == '1'
    if fundo: cena_prova.longe_e_mar(anel=True)
    r = dict(nevoa=['serra', 'mar', 'praia_longe'] if fundo else [])
    def mexe(mov):
        if TEM['taru']: import taru; mov = taru.mexe(mov)
        return trouxa_do_chao(mov)
    r['mexe'] = mexe
    return r


def memoria(onde): print('MEMORIA %s: %.1f GB' % (onde, int(open('/proc/self/statm').read().split()[1]) * 4096 / 2 ** 30), flush=True)
def cartoes(cena):
    """cartoes=1: cinza de 18% e branco de 90%, deitados ao sol ao lado do bicho (só para prova de exposição)"""
    for x, y, v in ((-.108, .000, .18), (-.132, .015, .90)):
        me = bpy.data.meshes.new('cartao'); a = .0105; me.from_pydata([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('cartao', me); o.location = (x, y, .010); cena.collection.objects.link(o)
        m = bpy.data.materials.new('cartao'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (v, v, v, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m)


def cor_do_bicho(quando):
    """o espaço de cor das fotos do corpo e quem entra na cor do material: nada na cena pode mudar isso"""
    for i in bpy.data.images:
        if i.name.startswith('krav'): print('COR', quando, i.name, i.colorspace_settings.name, flush=True)
    for m in bpy.data.materials:
        if m.name.startswith('krav') and m.use_nodes: b = m.node_tree.nodes.get('Principled BSDF'); print('COR', quando, m.name, 'cor vem de', [l.from_node.type for l in b.inputs['Base Color'].links], 'brilho %.2f' % b.inputs['Specular IOR Level'].default_value, flush=True)


def monta_praia(cena, op):
    """a costa do bloco PRAIA com a origem no nosso buraco. As ondas são as mesmas da demo (a força de cada uma é contada com a origem na água) e seguem até o fim do plano vazio"""
    import costa as C, onda, roteiro as R
    R.ONDAS = tuple(w for w in R.ONDAS if w[0] < 24) + ((24.7, .12, 19), (30.9, .24, 20)); C.usa('agua'); ondas = R.ondas(); C.usa('toca'); onda.usa(ondas); import praia
    havia = set(bpy.data.objects); fotos = set(bpy.data.images); p = praia.Praia(cena, float(op.get('detalhe_praia', 1)))
    lado = int(op.get('foto_da_praia', 1024)); novas = [i for i in bpy.data.images if i not in fotos and i.size[0]]; peso = lambda: sum(i.size[0] * i.size[1] * (16 if i.is_float else 4) for i in novas) / 2 ** 30; antes = peso()
    for i in novas:                                                                                  # daqui a costa só aparece de longe: foto menor, mesma imagem, menos memória
        if not i.is_float and max(i.size) > lado: k = lado / max(i.size); i.scale(max(int(i.size[0] * k), 1), max(int(i.size[1] * k), 1))
    malhas = sorted(((len(m.polygons), m.users, m.name) for m in bpy.data.meshes), reverse=True)[:8]; print('PRAIA %d fotos, %.2f GB -> %.2f GB; malhas maiores (faces, usos, nome): %s' % (len(novas), antes, peso(), malhas), flush=True)
    bpy.context.view_layer.update(); tira = [o for o in cena.objects if o not in havia and o.type == 'MESH' and 0 < max(o.dimensions) < 1.2 and o.matrix_world.translation.length > 1e-4 and o.name.split('.')[0] not in ('areia_praia', 'lamina', 'mar') and no_caminho(*o.matrix_world.translation[:2])]
    for o in tira: o.hide_render = True
    print('PRAIA tirou do caminho', [(o.name, [round(v, 2) for v in o.matrix_world.translation[:2]]) for o in tira][:12], flush=True)
    p.nomes_proprios = any(o.name.startswith('praia_') for o in p.peca.values())                  # versão nova da PRAIA: já cuida dos nomes dela
    for o in () if p.nomes_proprios else p.peca.values(): o.name = 'praia_' + o.name                                            # os dois blocos têm uma 'craca': cada um procura a sua pelo nome
    return p


def no_caminho(x, y): return np.hypot(x, y) < .50 or (-.1 < x < .80 and abs(y) < .24) or (abs(x) < .60 and -1.6 < y < 0)     # a cova, o percurso do bicho e a frente das câmeras


def tinge_longe(degraus):
    """areia_longe=r,g,b,r0,r1[/r,g,b,r2,r3...]: a areia pintada (malha do CHÃO e da PRAIA) multiplicada por r,g,b de r1 metros do buraco em diante, e sem mudança até r0; o degrau seguinte assume entre r2 e r3. Os grãos soltos não mudam: a malha é que desce até o tom deles"""
    feitos = []
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.split('.')[0] not in ('areia', 'praia_areia', 'chao_areia') or 'tinge_longe' in m.node_tree.nodes: continue
        t = m.node_tree; no = t.nodes.new; d = [n for n in t.nodes if n.type == 'BSDF_DIFFUSE' and n.inputs['Color'].links]
        if len(d) != 1: print('AVISO areia_longe: material', m.name, 'com', len(d), 'difusos', flush=True); continue
        de = d[0].inputs['Color'].links[0].from_socket; g = no('ShaderNodeNewGeometry'); l = no('ShaderNodeVectorMath'); l.operation = 'LENGTH'; t.links.new(g.outputs['Position'], l.inputs[0])
        antes = None
        for *k, r0, r1 in degraus:
            f = no('ShaderNodeMapRange'); f.interpolation_type = 'SMOOTHSTEP'; f.inputs['From Min'].default_value = r0; f.inputs['From Max'].default_value = r1; t.links.new(l.outputs['Value'], f.inputs['Value'])
            x = no('ShaderNodeMix'); x.data_type = 'VECTOR'; x.name = 'tinge_longe'; e = [i for i in x.inputs if i.type == 'VECTOR' and i.enabled]; e[0].default_value = (1, 1, 1); e[1].default_value = k; t.links.new(f.outputs['Result'], next(i for i in x.inputs if i.type == 'VALUE' and i.enabled))
            if antes: t.links.new(antes, e[0])
            antes = next(o for o in x.outputs if o.type == 'VECTOR' and o.enabled)
        v = no('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; t.links.new(de, v.inputs[0]); t.links.new(antes, v.inputs[1]); t.links.new(v.outputs[0], d[0].inputs['Color']); feitos.append(m.name)
    print('AREIA DE LONGE', degraus, feitos, flush=True)


def foca_praia(quadros):
    """malha da costa para esta câmera. A areia dela tem ar e molhado por cima da areia do CHÃO; as duas se chamam 'areia', então a do CHÃO sai da frente enquanto a praia procura a dela"""
    if TEM['praia'].nomes_proprios: TEM['praia'].foca(quadros, s=9.5, l=6.5, fino=.008, cresce=.011, com_graos=None); return
    daqui = [m for m in bpy.data.materials if m.name.split('.')[0] == 'areia' and m != TEM.get('areia_praia')]
    for m in daqui: m.name = 'chao_' + m.name
    if TEM.get('areia_praia'): TEM['areia_praia'].name = 'areia'
    TEM['praia'].foca(quadros, s=9.5, l=6.5, fino=.008, cresce=.011, com_graos=None); TEM['areia_praia'] = bpy.data.objects['areia_praia'].data.materials[0]; TEM['areia_praia'].name = 'praia_areia'
    for m in daqui: m.name = m.name[5:]


def relevo_da_costa(x, y):
    """quanto somar na areia do CHÃO longe do buraco"""
    if TEM.get('praia'): import costa as C; return C.dobra(x, y)
    return np.zeros(np.shape(x))


def dobra():
    """a areia do bloco CHÃO é plana até 60 m: daqui em diante (mais de 1,2 m do buraco) ela desce para o mar e encontra a praia de longe"""
    if TEM.get('praia'): me = bpy.data.objects['chao'].data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); c[:, 2] += relevo_da_costa(c[:, 0].astype(float), c[:, 1].astype(float)); me.vertices.foreach_set('co', c.ravel()); me.update(); return
    if not bpy.data.objects.get('praia_longe'): return
    me = bpy.data.objects['chao'].data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3); r = np.hypot(c[:, 0], c[:, 1]); m = r > 1.2; c[m, 2] += cena_prova.longe(c[m, 0].astype(float), c[m, 1].astype(float)); me.vertices.foreach_set('co', c.ravel()); me.update()


PEDRA_MUDA = dict(rocha_1=(-.125, .84))       # a pedra furada grande ficava colada atrás do casco em P1 e P2. Aqui ela fica sempre a 85 px ou mais do bicho, e não aparece em P3 nem P4. Muda só a pedra, nos quatro planos: o relevo da areia fica como está, senão o chão sob as patas mudaria até 1,8 mm e o movimento teria de ser refeito

ESCONDE = dict(P1=('planta_rasteira', 'ramo_0'), P2=('planta_rasteira',), P3=('planta_rasteira', 'ramo_0'))        # cortada pela borda nos dois; em P4 ela fica (e a D2 sai de P4). ramo_0 saía de trás do olho direito em P1
RAMO_MUDA = dict(ramo_0=(.55, -.10), ramo_2=(-.70, -.05))       # os brotos destes dois ramos saíam da cabeça dele como antenas em P1 e P2. Assim ficam sempre a 110 px ou mais do bicho: um à direita, outro no pé da pedra furada


LEVE = dict(P1=dict(pele_foto=.5, grao4=1.5, esconde='mar+mar_longe+lamina', recorta='areia_praia+teide+chao'))        # o que cada plano não precisa carregar; só vale em processo de um plano só. leve=0 desliga, e cada chave pode vir no pedido
def leve(nome, chave, nada):
    op = TEM['op']; return type(nada)(op.get(chave, nada if op.get('leve') == '0' or len(op['_planos']) != 1 else LEVE.get(nome, {}).get(chave, nada)))


def fotos_do_bicho():
    """as fotos usadas pelas tintas do bicho, e só por ele"""
    def de(nt, L, visto):
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE' and n.image: L.add(n.image)
            if n.type == 'GROUP' and n.node_tree and n.node_tree not in visto: visto.add(n.node_tree); de(n.node_tree, L, visto)
        return L
    dele = {o for o in bpy.data.objects if o.type == 'MESH' and (o in TEM['bicho'] or o.parent in TEM['bicho'])}; A, B = set(), set()
    for o in bpy.data.objects:
        if o.type == 'MESH': [de(m.node_tree, A if o in dele else B, set()) for m in o.data.materials if m and m.use_nodes]
    return A - B


def pele_no_tamanho(f):
    """de longe, a foto inteira da pele só ocupa memória: encolhe o lado de cada uma por f. Só em processo de um plano só, porque não volta"""
    L = sorted(fotos_do_bicho(), key=lambda i: i.name); peso = lambda: sum(i.size[0] * i.size[1] * (16 if i.is_float else 4) for i in L) / 2 ** 30; a = peso()
    print('FOTOS do bicho', [(i.name[:28], *i.size, 'flutuante' if i.is_float else i.depth) for i in L], flush=True)
    for i in L:
        if f < 1 and max(i.size) >= 1024: i.scale(max(int(i.size[0] * f), 1), max(int(i.size[1] * f), 1))
    print('PELE fotos a %.2f do lado: %.2f GB -> %.2f GB' % (f, a, peso()), flush=True)


def plano(cena, nome, quadros, percurso):
    """câmera nova: a areia é sorteada de novo para o plano INTEIRO (todos os `quadros`), nunca para o pedaço desta máquina"""
    import areia
    op = TEM['op']; det = dict(DETALHE, **dict(p.split(':') for p in op.get('detalhe', '').split(',') if p)); t0 = time.time()
    for o in TEM['novos']:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o)
    for c in [c for c in bpy.data.collections if c.users == 0 or c.name.startswith(('graos', 'pedrinhas', 'torroes'))]: [bpy.data.objects.remove(o) for o in list(c.objects)]; bpy.data.collections.remove(c)
    if TEM.get('praia'): [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if m.users == 0 and m.name.startswith(('chao', 'grao'))]                # a praia guarda peças soltas: a faxina geral as levaria
    else: bpy.ops.outliner.orphans_purge(do_recursive=True)
    antes = set(bpy.data.objects); t = min(quadros[0] / cena.render.fps, FIM)
    import chao; pronta = bool(TEM.get('praia')) and hasattr(chao, 'usa_dobra')                       # CHÃO novo: ele mesmo segue a costa; o velho eu dobro depois
    chao.usa('A')
    if pronta: import costa as C; chao.usa_dobra(lambda x, y: C.dobra(x, y) - chao.CHAOS['A'](x, y) * C.sobe(4.4, 5.6, np.hypot(x, y)))          # a mesma conta da prova de emenda da PRAIA: o relevo do CHÃO some antes de a areia dela começar
    import viva; viva.liga()
    if TEM.get('chao') and TEM['chao'].reacao is not None: TEM['chao'].reacao.__dict__.pop('graos', None)      # a areia simulada é a mesma nos quatro planos, mas quem anda é escolhido por plano: sem isto a escolha do plano anterior derruba o seguinte
    TEM['chao'] = areia.monta(cena, det.get(nome, 'media'), t, quadros=quadros, coisas=op.get('coisas', '1') == '1', provisao=False); pronta or dobra(); c = bpy.data.objects.get('concha_quebrada')
    k = float(op.get('concha', 1)); print('CONCHA em', chao.CONCHA, 'tamanho', k, flush=True)             # a concha que marca o lugar: o CHÃO a pôs fora dos quadros de P1 a P4, e ela só aparece na subida da D2
    if c: c.scale = [v * (k or 1.) for v in c.scale]; c.hide_render = k == 0                              # clara e perto da lente, ela chamava mais atenção que o bicho
    longe = lambda o: min(float(np.linalg.norm(np.array(o.matrix_world.translation) - np.array(c['pos']))) for c in percurso); bpy.context.view_layer.update()      # caco branco do tamanho de um dedo na frente da lente rouba a cena igual à concha: sai só deste plano
    meio = [(c['pos'][0] + (c['alvo'][0] - c['pos'][0]) * k, c['pos'][1] + (c['alvo'][1] - c['pos'][1]) * k) for c in percurso for k in [c['pos'][2] / max(c['pos'][2] - c['alvo'][2], 1e-3)]]; no_meio = lambda o: min(np.hypot(o.matrix_world.translation.x - x, o.matrix_world.translation.y - y) for x, y in meio) < .30      # onde o centro do quadro toca a areia
    gordos = [o for o in cena.objects if o.name.startswith(('caco', 'craca')) and not o.hide_render and (no_meio(o) or max(o.dimensions) * 1920 * percurso[0]['mm'] / 24.89 / max(longe(o), .01) > 40)]; [setattr(o, 'hide_render', True) for o in gordos]; print('CACOS escondidos perto da lente', len(gordos), flush=True)
    for n in ESCONDE.get(nome, ()):
        o = bpy.data.objects.get(n); print('ESCONDE em', nome, n, bool(o), flush=True)
        if o: o.hide_render = True
    for n, (x, y) in PEDRA_MUDA.items():
        o = bpy.data.objects.get(n)
        if o: z = chao.altura(np.array([o.location.x, x]), np.array([o.location.y, y])); o.location = (x, y, o.location.z + float(z[1] - z[0])); print('PEDRA', n, 'mudou para', (x, y), flush=True)
    for n, (dx, dy) in RAMO_MUDA.items():
        o = bpy.data.objects.get(n)
        if o: v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)[::97]; dz = np.median(chao.altura(v[:, 0] + dx, v[:, 1] + dy) - chao.altura(v[:, 0], v[:, 1])); o.location = (dx, dy, float(dz)); print('RAMO', n, 'andou', (dx, dy, round(float(dz), 4)), flush=True)
    memoria('chão do plano'); TEM.update(percurso=percurso, minimo=leve(nome, 'grao4', 0.))
    cor_do_bicho('depois do areal')
    if op.get('alivia', '1') == '1': import alivia, graos; alivia.alivia(cena, TEM['chao'], graos, t, min(quadros[-1] / cena.render.fps, FIM) + .05, percurso, None if pronta else relevo_da_costa, (0., 0., 0.) if op.get('graos', op.get('_graos', {}).get(nome)) == 'inst' else (float(op.get('grao8', 4)), 14., 30.), minimo=leve(nome, 'grao4', 0.))
    memoria('areia junta')
    if TEM.get('praia'): foca_praia(quadros)       # aqui a areia de perto é a do CHÃO: a da praia só aparece a partir de 6 m
    if TEM.get('praia') and op.get('enxuga', '1') == '1' and len(op['_planos']) == 1: import enxuga; enxuga.enxuga(cena, percurso, {v for v in vars(TEM['praia']).values() if isinstance(v, bpy.types.Mesh)} | {o.data for o in TEM['praia'].doplano}, cena.render.resolution_x, cena.render.resolution_y)
    if op.get('areia_longe', '0') != '0': tinge_longe([[float(x) for x in d.split(',')] for d in op['areia_longe'].split('/')])
    for o in [bpy.data.objects.get(n) for n in leve(nome, 'esconde', '').split('+')]:
        if o: o.hide_render = True; print('ESCONDE em', nome, o.name, flush=True)
    import enxuga; [enxuga.recorta(n, percurso, cena.render.resolution_x, cena.render.resolution_y) for n in leve(nome, 'recorta', '').split('+') if n]
    pele_no_tamanho(leve(nome, 'pele_foto', 1.))
    for o in [o for o in bpy.data.objects if op.get('some') and o.name.startswith(tuple(op['some'].split('+')))]: o.hide_render = True                                      # só para medir quanto cada coisa pesa
    memoria('costa do plano'); TEM['novos'] = [o for o in bpy.data.objects if o not in antes and not (TEM.get('praia') and o in TEM['praia'].doplano)]; print('CHAO do plano', nome, det.get(nome), round(time.time() - t0, 1), 's', flush=True)


def atualiza(cena, t):
    if TEM.get('taru'): import taru; taru.lente(cena)
    if TEM.get('praia') and TEM['praia'].me_lam: TEM['praia'].atualiza(t)
    if TEM.get('chao'): TEM['chao'].atualiza(cena, min(t, FIM))
