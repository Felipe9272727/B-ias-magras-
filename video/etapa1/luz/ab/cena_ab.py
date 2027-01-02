"""Cena dos planos da abertura com caranguejo, para o render.py: a praia da PRAIA, com a pedra, a concha e a toca de lugar.py, e quantos bichos o plano pedir. Os claros (K3) e os castanho-violeta (K0) são o mesmo bicho do filme, com a mesma pele: só muda a cor, e a espiral sai"""
import math, os, re, sys
import numpy as np, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path += [p for p in (AQUI, B + '/praia', os.path.dirname(AQUI), B + '/chao', B + '/andar', B + '/corpo') if p not in sys.path]; os.environ['CHAO_SEM_REACAO'] = '1'
import lugar as L, planos_ab as P, costa as C, roteiro as R
PLANO = os.environ['PLANO']; T = {}
COR = dict(k3=dict(clareza=1., molhado=.06, areia=.22, espiral=0.), k0=dict(clareza=0., molhado=.55, areia=.10, espiral=0.)); TOM = dict(k3=(0., 0., 0.), k0=(-.05, -.28, .45))


def junta_pedacos(o): return [o] + list(o.children_recursive)
def copia(pecas, n):
    """outro bicho com as mesmas malhas: peças e o que anda preso nelas (cerda, grão, craca)"""
    R_ = {}
    for nome, o in pecas.items():
        q = o.copy(); q.parent = None; q.name = f'b{n}_{nome}'; bpy.context.scene.collection.objects.link(q); R_[nome] = q
        for f in o.children_recursive: g = f.copy(); g.parent = q; g.matrix_parent_inverse = f.matrix_parent_inverse; bpy.context.scene.collection.objects.link(g)
    return R_
def pinta(pecas, povo, k):
    """a cor do povo mais a diferença de um bicho para outro, sempre a mesma para o mesmo número"""
    import pele; s = pele.sorteio(k + 1); g = np.random.default_rng(500 + k); c = dict(COR[povo]); c['clareza'] = float(np.clip(c['clareza'] - .12 * g.random(), 0, 1)); tom = tuple(float(a + .35 * b) for a, b in zip(TOM[povo], s['tom'])) if povo == 'k3' else tuple(float(a + .25 * b) for a, b in zip(TOM[povo], s['tom'])); pin = tuple(.5 * x for x in s['pin']) if povo == 'k3' else tuple(float(x) for x in (-.10, -.30, .20)); todos = [x for o in pecas.values() for x in junta_pedacos(o)]
    pele.muda([x for x in todos if any(q.startswith('kr_') for q in x.keys())], tom=tom, pin=pin, viva=tuple(.6 * x for x in s['viva']), mancha=s['mancha'], gasto=s['gasto'], mist=s['mist'], **c)


def toca(P_, cena):
    """a malha do monte com o túnel; a areia da praia mergulha embaixo dela"""
    Pt, Q = L.casca(); me = __import__('praia').malha_faces('toca', Pt, Q); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); pr = __import__('praia'); z = np.zeros(len(Pt), np.float32); pr.atributo(me, 'perto', z); import graos; pr.atributo(me, 'claro', graos.claro(Pt[:, 0], Pt[:, 1]).astype(np.float32)); me.update(); o = P_.poe(bpy.data.objects.new('toca', me)); T['toca'] = o; print('TOCA', len(Pt), 'pontos', flush=True); return o


def vento(cena, dur, quantos=520., v0=.85):
    """grão solto que o vento leva rente à areia: três lençóis ralos, cada um na sua velocidade. O objeto inteiro anda, então o desfoque faz o risco sozinho"""
    import praia; from pincel import Mat; g = np.random.default_rng(77); m = Mat('grao_no_vento'); mat = m.sai(m.difuso((.17, .155, .140))); L0, LA = 1.5, 2.6
    for i, v in enumerate((v0, v0 * 1.35, v0 * 1.8)):
        comp = 2 * L0 + v * (dur + .2); n = int(quantos * comp * LA / 3); a = L0 - comp * g.random(n); b = -.7 + LA * g.random(n); rajada = .5 + .5 * np.sin(a * 2.1 + i * 2. + .6 * np.sin(b * 3.)); k = g.random(n) < rajada ** 1.5; a, b = a[k], b[k]; x, y = L.mundo(a, b); x0, y0 = L.mundo(0., 0.); z0 = float(C.altura(np.array(x0), np.array(y0))); ax, ay = (float(C.altura(np.array(x0 + d * 1.), np.array(y0 + e * 1.))) - z0 for d, e in ((1, 0), (0, 1))); alto = .003 + g.exponential(.007 + .004 * i, len(a)); P3 = np.stack([x, y, z0 + .002 + ax * (x - x0) + ay * (y - y0) + alto], 1)
        me = bpy.data.meshes.new('vento'); me.vertices.add(len(a)); praia.poe_co(me, *P3.T); praia.atributo(me, 'raio', (.00017 * np.exp(g.normal(0, .35, len(a)))).astype(np.float32)); o = bpy.data.objects.new('vento', me); cena.collection.objects.link(o); o.modifiers.new('pontos', 'NODES').node_group = praia.grupo_pontos(mat); q = L.U * v; passo = (float(q[0]), float(q[1]), float(ax * q[0] + ay * q[1]))
        for f, t in ((1, 0.), (1 + int(30 * dur) + 6, int(30 * dur) / 30. + .2)): o.location = tuple(p * t for p in passo); o.keyframe_insert('location', frame=f)
        for c in o.animation_data.action.fcurves:
            for p in c.keyframe_points: p.interpolation = 'LINEAR'
    print('VENTO em três lençóis', flush=True)


def assenta(v, a, b):
    """deita a laje: a face de cima vinha inclinada e a concha parecia equilibrada na ponta. Acha o plano da face de cima, gira a pedra até ele ficar quase de nível e gasta as pontas debaixo da concha"""
    v = np.asarray(v, float)
    def cume(v):
        q = np.round(v[:, :2] / .006).astype(int); k = (q[:, 0] - q[:, 0].min()) * 10000 + q[:, 1] - q[:, 1].min(); o = np.lexsort((v[:, 2], k)); f = np.r_[k[o][1:] != k[o][:-1], True]; return v[o[f]]
    for _ in range(3):
        c = cume(v); r = np.hypot(c[:, 0] - a * .5, c[:, 1] - b * .5); c = c[(r < .060) & (c[:, 2] > np.percentile(c[:, 2], 30))]; n = np.linalg.lstsq(np.c_[c[:, :2], np.ones(len(c))], c[:, 2], rcond=None)[0]; n = np.array((-n[0], -n[1], 1.)); n /= np.linalg.norm(n); eixo = np.cross(n, (0, 0, 1.)); s = np.linalg.norm(eixo)
        if s < .01: break
        v = v @ np.array(__import__('mathutils').Matrix.Rotation(float(np.arcsin(s)) * .92, 3, (eixo / s).tolist())).T; v -= (v.min(0) + v.max(0)) / 2
    c = cume(v); d = np.hypot(c[:, 0] - a, c[:, 1] - b) < .026; m = float(np.median(c[d, 2])) if d.any() else 0.; r = np.hypot(v[:, 0] - a, v[:, 1] - b); k = (1 - np.clip((r - .022) / .016, 0, 1)) * (v[:, 2] > m - .012); v[:, 2] += k * .78 * (m - v[:, 2]); b = v[:, 2] < m - .006; v[b, 2] = m - .006 - (m - .006 - v[b, 2]) * 1.7; print('LAJE deitada, faltam', round(math.degrees(math.asin(min(s, 1))), 1), 'graus', flush=True); return v


def rebate(cena, k=1.):
    """dentro da toca: a areia ao sol, na frente da boca, devolve luz para o teto e a parede. O desenho só dá quatro rebatidas numa areia escura e tudo ficava preto; aqui a boca vira uma janela fraca, que a câmera não vê"""
    sol = max((o.data.energy for o in cena.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), default=3.); l = bpy.data.lights.new('rebate', 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = .17, .08; l.energy = .0045 * sol * k; l.color = (1., .90, .80); o = bpy.data.objects.new('rebate', l); cena.collection.objects.link(o); x, y = L.mundo(*(L.TOCA + L.M * .03)); m = L.M[0] * L.U + L.M[1] * L.F
    from mathutils import Vector; o.location = (x, y, L.ORIG['z'] + .030); o.rotation_euler = Vector((-float(m[0]), -float(m[1]), .30)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False; print('REBATE', round(l.energy, 5), 'W', flush=True)


def cartao(cena, em, k=1.):
    """o claro do céu e da areia que cai no lado da sombra: um cartão grande fora do quadro, do lado de cá e oposto ao sol. Ninguém o vê nem no reflexo"""
    from mathutils import Vector; sol = max((o.data.energy for o in cena.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), default=3.); l = bpy.data.lights.new('cartao', 'AREA'); l.shape = 'SQUARE'; l.size = .9; l.energy = .30 * sol * k; l.color = (.93, .97, 1.); o = bpy.data.objects.new('cartao', l); cena.collection.objects.link(o); x, y = L.mundo(*em); a, b = L.mundo(em[0] + .55, em[1] - .70); z = L.ORIG['z']
    o.location = (a, b, z + .55); o.rotation_euler = Vector((x - a, y - b, -.50)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False; print('CARTAO', round(l.energy, 3), 'W; sol', round(sol, 2), flush=True)


def areia_clara(cena, k=1.):
    """ensina_baixo: o claro da areia ao sol que sobe para a cara do doente, pela esquerda e por baixo. Fraco, três pontos abaixo do sol, e quase não alcança o companheiro"""
    from mathutils import Vector; sol = max((o.data.energy for o in cena.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), default=3.); l = bpy.data.lights.new('areia_clara', 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = .18, .07; l.energy = .028 * sol * k; l.color = (1., .92, .84); o = bpy.data.objects.new('areia_clara', l); cena.collection.objects.link(o)
    cx, cy = L.CIMA; x, y = L.mundo(cx - .09, cy - .23); a, b = L.mundo(cx, cy - .035); z = max(float(L.base(*map(np.array, p))) for p in ((x, y), (a, b))); o.location = (x, y, z + .045); o.rotation_euler = Vector((a - x, b - y, -.008)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False; print('AREIA CLARA', round(l.energy, 4), 'W', flush=True)


CARTAO = dict(k3_pedra_larga=(-.20, .08), k3_pedra_chegam=(-.20, .05), k3_pedra_costas=(-.20, .05), k3_concha_perto=(-.20, .03), k3_toca_doente=(.55, .85), k3_pedra_toca=(-.10, .10), k3_pedra_toca_b=(-.10, .10), k3_ensina_baixo=(L.CIMA[0] + .05, L.CIMA[1]))


def monta(cena, op):
    L.ORIG['k3'] or L.usa(); import chao, praia, cena_a, taru; chao._Perto.__init__.__defaults__ = (.02, 16.)          # a busca do CHÃO só olhava 1,2 m em volta da cova; estes lugares ficam a 6 e a 13 m dela
    T['op'] = op; r = dict(nevoa=[]); N = len(P.bichos(PLANO))
    if N:
        arq = op['corpo']; v = re.match(r'taru_pronto_(v\d+)', os.path.basename(arq)); taru.VERSAO = os.environ['TARU'] = v[1]; taru.T = f'{taru.PH}/taru_{v[1]}/video/etapa1'; taru.caminhos(); um = cena_a.corpo_taru(arq); todos = [um] + [copia(um, n) for n in range(1, N)]; [pinta(q, P.POVO.get(PLANO, PLANO[:2]) if hasattr(P, 'POVO') else PLANO[:2], k) for k, q in enumerate(todos)]; print('BICHOS', N, flush=True)
        def mexe(mov):
            J = []
            for n in range(N):
                m = mov if not n else {k: x for k, x in np.load(f"{os.environ.get('PHAB') or os.environ['PH']}/ab_{n}.npz", allow_pickle=False).items()}
                if n: m['pecas'] = [str(x) for x in m['pecas']]; m['qps'] = float(m['qps'])
                J.append(taru.mexe(m))
            return dict(J[0], pecas=J[0]['pecas'] + [f'b{n}_{x}' for n in range(1, N) for x in J[n]['pecas']], mundo=np.concatenate([np.asarray(j['mundo'], float)[:len(J[0]['mundo'])] for j in J], 1))
        r['mexe'] = mexe
    livre = lambda x, y, raio: min(np.hypot(*(np.array(L.local(x, y, k)))) for k in ('k3', 'k0')) > 3.2 + raio or abs(L.local(x, y)[1]) > 99
    p = T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1)), livre); fora = 0
    for o in list(bpy.data.objects):                                # planta, caco e alga no meio do lugar tapariam a história; mais longe ficam
        if o.name.split('.')[0] in ('planta', 'alga', 'graveto', 'caco', 'seixo', 'rock_09_0', 'moon_rock_01_0', 'lavinha') and o.name not in p.peca:
            a, b = L.local(o.matrix_world.translation.x, o.matrix_world.translation.y)
            if math.hypot(a - .1, b - .3) < 2.3 or (-2.2 < b < 0 and abs(a) < 1.2) or math.hypot(a - L.CIMA[0], b - L.CIMA[1]) < 1.1 or math.hypot(*L.local(o.matrix_world.translation.x, o.matrix_world.translation.y, 'k0')) < 1.0: bpy.data.objects.remove(o); fora += 1
    print('TIREI', fora, 'coisas do lugar', flush=True)
    if PLANO.startswith('k3') and 'ensina' not in PLANO:
        x, y = L.mundo(*L.PEDRA['em']); me = p.peca['laje'].data.copy(); me.materials.clear(); me.materials.append(p.mat_pedra('laje', .125)); v = praia.co(me) * L.PEDRA['tam']; v -= (v.min(0) + v.max(0)) / 2; g = math.radians(L.PEDRA['gira']); v = v @ np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1.]]).T; cx, cy = L.mundo(*L.CONCHA); v = assenta(v, cx - x, cy - y); perto = np.hypot(v[:, 0] + x - cx, v[:, 1] + y - cy) < .024; alto = float(np.percentile(v[perto, 2], 96)) if perto.any() else float(v[:, 2].max()); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update(); o = p.poe(bpy.data.objects.new('pedra_chata', me)); o.location = (x, y, L.nivel_pedra() - alto); print('PEDRA', np.round(np.ptp(v, 0) * 100, 1), 'cm; onde a concha pousa a pedra varia', round(float(np.ptp(v[perto, 2])) * 1000, 1) if perto.any() else '?', 'mm', flush=True)
    if PLANO.startswith('k0'):                                      # a pedra que esconde a câmera no plano rente ao chão: fica fora do quadro na vista de cima
        me = p.peca['lava'].data.copy(); me.materials.clear(); me.materials.append(p.mat_pedra('lava', .070)); x, y = L.mundo(.215, -.60, 'k0'); p.coisa('pedra_k0', me, x, y, .52, 2.1, (.15, -.1), .012)
    if PLANO in P.CONCHA_NA_PEDRA or any('concha' in b for b in P.bichos(PLANO)):
        import concha; o = concha.faz(cena, 1. if PLANO in ('k3_concha_perto', 'k3_pedra_toca_b') else .15); PLANO in P.CONCHA_NA_PEDRA and setattr(o, 'matrix_world', praia.Matrix(P.concha_na_pedra(L).tolist()))
    if PLANO in ('k3_pedra_de_dentro', 'k3_toca_doente', 'k3_pedra_larga'): rebate(cena, {'k3_pedra_de_dentro': 8., 'k3_pedra_larga': 4.}.get(PLANO, 2.))
    if PLANO == 'k3_ensina_baixo': areia_clara(cena, float(os.environ.get('CLARA', 1)))
    if PLANO in CARTAO: cartao(cena, CARTAO[PLANO])
    if PLANO in COM_VENTO: import cameras_ab; vento(cena, cameras_ab.DUR)
    return r


COM_VENTO = ('k3_pedra_chegam', 'k3_pedra_toca', 'k3_pedra_toca_b', 'k3_pedra_costas', 'k3_toca_doente')
FOCO = dict(k3_pedra_toca=dict(em=(0., -.25), fino=.0022, longe=2.2), k3_pedra_toca_b=dict(em=(0., -.15), fino=.0022, longe=2.2), k3_toca_doente=dict(em=(.45, .7), fino=.0022, longe=2.6), k3_pedra_de_dentro=dict(em=(.3, .5), fino=.0022, longe=1.8), k3_concha_perto=dict(em=(-.20, .10), fino=.0018, longe=1.4), k3_ensina_cima=dict(em=L.CIMA, fino=.0022, longe=2.0), k3_ensina_baixo=dict(em=(L.CIMA[0] + .04, L.CIMA[1] - .15), fino=.0018, longe=1.6), k0_de_cima=dict(em=(0., 0.), qual='k0', fino=.0022, longe=2.0, bolhas=1), k0_de_cima_b=dict(em=(0., 0.), qual='k0', fino=.0022, longe=2.0, bolhas=1), k0_do_chao=dict(em=(0., -.25), qual='k0', fino=.0022, longe=1.6, bolhas=1), k0_olho=dict(em=(0., -.05), qual='k0', fino=.0018, longe=1.0), k3_pedra_chegam=dict(em=(-.2, .1), fino=.0022, longe=2.0, pisa=1), k3_pedra_larga=dict(em=(-.25, .15), fino=.0016, longe=1.4, pisa=1), k3_pedra_costas=dict(em=(-.2, .2), fino=.0020, longe=1.8, pisa=1))
def marcas():
    """onde cada pata pisa neste plano: a areia seca guarda uma cova rasa, que aparece na hora em que a pata encosta"""
    import chao; M = []
    for n in range(len(P.bichos(PLANO))): M += [(x, y, a, b, .0042, ux, uy, 99., 0.) for x, y, a, b, _, ux, uy in chao.pisadas_do_andar(dict(np.load(f"{os.environ.get('PHAB') or os.environ['PH']}/ab_{n}.npz", allow_pickle=False)))]
    print('MARCAS', len(M), flush=True); return M
def plano(cena, nome, quadros, percurso):
    cena.view_settings.look = R.VISUAL; k = FOCO[nome]; p = T['praia']; x, y = L.mundo(*k['em'], k.get('qual', 'k3')); s, l = (float(v) for v in C.COSTA.beira(x, y)); p.foca(quadros, s=s, l=l, fino=k['fino'], cresce=.0075, com_graos=k.get('graos', (1, 2)), longe=k['longe'], atras=k.get('atras', 3.5), janela=(s - 1.7, 3.4, l - 1.7, 3.4), marcas=marcas() if k.get('pisa') else None, bolhas=(1.9, l - 1.6, l + 3.) if k.get('bolhas') else None)
    if PLANO.startswith('k3') and 'ensina' not in PLANO:
        if 'toca' not in T: toca(p, cena)
        T['toca'].data.materials.clear(); T['toca'].data.materials.append(p.m_areia); me = p.chao_.data; import praia; v = praia.co(me).copy(); cx, cy = L.mundo(*(L.TOCA - L.M * .12)); q = .46 - np.maximum(np.abs(v[:, 0] - cx), np.abs(v[:, 1] - cy)); v[:, 2] -= .20 * C.sobe(.012, .040, q); me.vertices.foreach_set('co', v.ravel()); me.update()
        for o in [o for o in bpy.data.objects if o.name.startswith('praia_graos')]:          # grão que a praia plantou no ar, dentro da boca da toca, desce para longe da vista
            v = praia.co(o.data).copy(); i = np.flatnonzero(np.maximum(np.abs(v[:, 0] - cx), np.abs(v[:, 1] - cy)) < .8); i = i[L.vazio(*v[i].T) > .0025]; v[i, 2] -= 3.; o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); print('GRAOS no ar da toca', len(i), flush=True)
def atualiza(cena, t):
    if P.bichos(PLANO): import taru; taru.lente(cena)
    T['praia'].atualiza(t); print('PREPARA t=%.2f %.1f s' % (t, T['praia'].seg), flush=True)
