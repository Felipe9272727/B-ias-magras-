"""Pele do Krávi: casca de caranguejo, seca ou molhada, para Blender 4.2 e Cycles. Tudo em metros.

    prepara(pecas)              uma vez por corpo, na pose do escaneamento: mede a geometria, limpa a luz gravada e guarda nos pontos da malha o que o material lê
    krav_casca(pecas, ...)      veste um bicho; devolve os objetos extras (cerdas, grãos, cracas), presos às peças
    muda(pecas, molhado=.6)     troca parâmetro depois; com quadro=N grava chave de animação

pecas: dicionário nome -> objeto (nomes do contrato) ou lista de objetos. A espiral mora em pinca_E_palma."""
import bpy, math
import numpy as np
from mathutils import Vector

LUM = np.array([.2126, .7152, .0722]); PARAM = ('clareza', 'molhado', 'areia', 'espiral', 'gasto', 'mancha', 'tom', 'des', 'r0', 'r1', 'l0', 'lr')
VEU = (.90, .97, 1.08)          # cor do véu claro que ficou gravado no dorso


# ======================================================================= montador de nós
class Nos:
    """escreve material como conta: cada função devolve a saída do nó"""
    def __init__(s, nt): s.nt, s.k = nt, 0

    def novo(s, tipo, **pro):
        n = s.nt.nodes.new('ShaderNode' + tipo); n.location = (s.k // 12 * 190, -(s.k % 12) * 170); s.k += 1; n.hide = True
        for a, v in pro.items(): setattr(n, a, v)
        return n

    def poe(s, ent, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, ent); return
        if hasattr(ent.default_value, '__len__'):
            v = tuple(v) if hasattr(v, '__len__') else (v,) * 3; n = len(ent.default_value); v = (v + (1.,))[:n] if len(v) < n else v[:n]
        ent.default_value = v

    def conta(s, op, *v, prende=False):
        n = s.novo('Math', operation=op, use_clamp=prende); [s.poe(n.inputs[i], x) for i, x in enumerate(v)]; return n.outputs[0]

    def vet(s, op, *v, esc=None):
        n = s.novo('VectorMath', operation=op); [s.poe(n.inputs[i], x) for i, x in enumerate(v)]
        if esc is not None: s.poe(n.inputs['Scale'], esc)
        return n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']

    def mix(s, f, a, b, modo='MIX'):
        n = s.novo('Mix', data_type='RGBA', blend_type=modo); s.poe(n.inputs[0], f); s.poe(n.inputs[6], a); s.poe(n.inputs[7], b); return n.outputs[2]

    def mixf(s, f, a, b):
        n = s.novo('Mix', data_type='FLOAT'); s.poe(n.inputs[0], f); s.poe(n.inputs[2], a); s.poe(n.inputs[3], b); return n.outputs[0]

    def faixa(s, v, a, b, c=0., d=1., suave=True):
        n = s.novo('MapRange', interpolation_type='SMOOTHSTEP' if suave else 'LINEAR'); [s.poe(n.inputs[k], x) for k, x in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (v, a, b, c, d))]; return n.outputs['Result']

    def ruido(s, p, mm, det=2., rug=.5, torce=0.):
        """ruído com mancha do tamanho pedido, em milímetros; p em milímetros"""
        n = s.novo('TexNoise'); s.poe(n.inputs['Vector'], p); [s.poe(n.inputs[k], x) for k, x in (('Scale', 1 / mm), ('Detail', det), ('Roughness', rug), ('Distortion', torce))]; return n.outputs[0]

    def celula(s, p, mm):
        """uma bolinha sorteada por célula: distância ao centro (em célula) e três sorteios"""
        n = s.novo('TexVoronoi'); s.poe(n.inputs['Vector'], p); s.poe(n.inputs['Scale'], 1 / mm); return n.outputs['Distance'], *s.separa(n.outputs['Color'])

    def riscos(s, p, mm, larg, chance):
        """arranhões retos e curtos, um por célula sorteada: a linha é um plano ao acaso cortando a casca"""
        n = s.novo('TexVoronoi'); s.poe(n.inputs['Vector'], p); s.poe(n.inputs['Scale'], 1 / mm); c = n.outputs['Color']; t = s.conta('ABSOLUTE', s.vet('DOT_PRODUCT', s.vet('SUBTRACT', p, n.outputs['Position']), s.vet('NORMALIZE', s.vet('SUBTRACT', c, (.5, .5, .5)))))
        return s.vezes(s.faixa(t, larg, larg * .25), s.faixa(n.outputs['Distance'], .50, .25), s.conta('LESS_THAN', s.separa(c)[2], chance))

    def separa(s, c): n = s.novo('SeparateColor'); s.poe(n.inputs[0], c); return tuple(n.outputs)

    def lum(s, c): n = s.novo('RGBToBW'); s.poe(n.inputs[0], c); return n.outputs[0]

    def atr(s, nome, tipo='GEOMETRY'): return s.novo('Attribute', attribute_name=nome, attribute_type=tipo)

    def obj(s, nome): return s.atr('kr_' + nome, 'INSTANCER').outputs['Fac']

    def objv(s, nome): return s.atr('kr_' + nome, 'INSTANCER').outputs['Vector']

    # atalhos
    def soma(s, *v):
        r = v[0]
        for x in v[1:]: r = s.conta('ADD', r, x)
        return r

    def vezes(s, *v):
        r = v[0]
        for x in v[1:]: r = s.conta('MULTIPLY', r, x)
        return r

    def menos(s, a, b): return s.conta('SUBTRACT', a, b)

    def nao(s, a): return s.conta('SUBTRACT', 1., a)


# ======================================================================= material
def espiral_imagem(n=1024):
    """desenho da marca do Taru: R pigmento, G relevo, B fio escuro da borda. Duas voltas que engrossam para fora"""
    if 'krav_espiral' in bpy.data.images: return bpy.data.images['krav_espiral']
    L = 1.3; y, x = np.meshgrid(np.linspace(-L, L, n), np.linspace(-L, L, n), indexing='ij'); rg = np.random.default_rng(7)
    def nuvem(t):
        g = rg.standard_normal((t + 3, t + 3)); u = np.linspace(0, t, n); i = np.minimum(u.astype(int), t); f = u - i; f = f * f * (3 - 2 * f); a = g[i][:, i] * (1 - f) + g[i][:, i + 1] * f; b = g[i + 1][:, i] * (1 - f) + g[i + 1][:, i + 1] * f; return a * (1 - f[:, None]) + b * f[:, None]
    x2 = x + .018 * nuvem(9) + .009 * nuvem(28); y2 = y + .018 * nuvem(9) + .009 * nuvem(28); r = np.hypot(x2, y2); th = np.arctan2(y2, x2)
    r0, r1, voltas = .15, 1., 1.95; b = math.log(r1 / r0) / (2 * math.pi * voltas); d = np.full_like(r, 9.); t = np.zeros_like(r)
    for k in range(-1, 4):
        fi = th + 2 * math.pi * k; fi2 = np.clip(fi, 0, 2 * math.pi * voltas); rr = r0 * np.exp(b * fi2); q = np.where(fi == fi2, np.abs(r - rr) * math.cos(math.atan(b)), np.hypot(x2 - rr * np.cos(fi2), y2 - rr * np.sin(fi2))); m = q < d; d = np.where(m, q, d); t = np.where(m, fi2 / (2 * math.pi * voltas), t)
    larg = .052 + .085 * t; larg = larg * (1 - .55 * np.clip((t - .86) / .14, 0, 1) ** 1.5) + .006 * nuvem(40); s = (larg - d); borda = .016
    pig = np.clip(s / borda + .5, 0, 1); falha = np.clip(.5 + .55 * nuvem(60) + .45 * nuvem(150) + 1.6 * (1 - np.clip((t - .72) / .28, 0, 1)), 0, 1); pig = pig * (.80 + .20 * np.clip(.5 + .6 * nuvem(14), 0, 1)) * (.35 + .65 * falha)
    rel = np.clip(s / .055, 0, 1); rel = rel * rel * (3 - 2 * rel); fio = np.exp(-((d - larg) / .020) ** 2) * (.55 + .45 * np.clip(.5 + .8 * nuvem(50), 0, 1))
    im = bpy.data.images.new('krav_espiral', n, n, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.stack([pig, rel, fio, np.ones_like(pig)], -1).astype(np.float32).ravel()); im.pack(); return im


def casca(im):
    """o material; um por imagem do escaneamento, dividido por todos os bichos"""
    nome = 'krav_casca_' + im.name
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); S, V_, X, F, N = n.soma, n.vezes, n.mix, n.faixa, n.nao
    # ---------- o que a malha guarda
    a = n.atr('kr_a'); sulco, quina, fina = n.separa(a.outputs['Color'])[:3]; ponta = a.outputs['Alpha']
    r = n.atr('kr_r'); pinca, pata, memb = n.separa(r.outputs['Color'])[:3]; barriga = r.outputs['Alpha']; casco = n.atr('kr_casco').outputs['Fac']
    c = n.atr('kr_cor'); limpa, buraco = c.outputs['Color'], c.outputs['Alpha']; c = n.atr('kr_med'); media, veu = c.outputs['Color'], c.outputs['Alpha']
    p0 = n.atr('pos_corpo').outputs['Vector']; mm = n.vet('SCALE', n.vet('ADD', p0, n.objv('des')), esc=1000.)
    # ---------- o que é de cada bicho
    clareza, molhado, areia, marca, gasto, mancha = (n.obj(k) for k in ('clareza', 'molhado', 'areia', 'espiral', 'gasto', 'mancha')); tom = n.vet('ADD', n.objv('tom'), (1., 1., 1.))
    # ---------- tamanho do ponto de tela no bicho: some com o relevo que a câmera não resolve
    pix = V_(n.novo('CameraData').outputs['View Distance'], n.atr('kr_pix', 'VIEW_LAYER').outputs['Fac'], 1000.); perto = F(pix, .16, .55, 1., 0.)
    # ---------- a foto, sem o véu e sem a luz larga: sobra o detalhe
    t = n.novo('TexImage', image=im, interpolation='Cubic'); foto = t.outputs['Color']; vv = n.vet('SCALE', VEU, esc=veu)
    alto = n.vet('MAXIMUM', n.vet('SUBTRACT', foto, vv), n.vet('SCALE', foto, esc=.12)); baixo = n.vet('MAXIMUM', n.vet('SUBTRACT', media, vv), n.vet('SCALE', media, esc=.12))
    det = n.vet('MINIMUM', n.vet('DIVIDE', alto, n.vet('MAXIMUM', baixo, (.002,) * 3)), (2.6,) * 3); det = X(buraco, det, (1., 1., 1.)); dl = n.lum(det)
    # ---------- ruídos de escala real, sem repetir
    g1 = n.ruido(mm, 7., 3.); g2 = n.ruido(mm, 2.2, 4., .6); g3 = n.ruido(mm, .55, 3., .6); fino = n.ruido(mm, .085, 2., .6)
    d1, s1, s1b, s1c = n.celula(mm, .46)                                            # grânulo
    d2, s2, s2b, _ = n.celula(mm, .24)                                              # pinta de pigmento e poro
    # ---------- casca escura
    escura = X(1., X(1., limpa, det, 'MULTIPLY'), tom, 'MULTIPLY')
    nuv = F(S(V_(g1, .75), V_(g2, .25)), .36, .64); escura = X(V_(mancha, .55), escura, X(1., escura, X(nuv, (.50, .47, .46), (1.42, 1.34, 1.24)), 'MULTIPLY'))
    # ---------- casca clara: areia manchada com poro
    m1 = n.ruido(mm, 1.5, 4., .65); densa = F(n.ruido(mm, 12., 2.), .36, .66)
    al = X(F(g1, .38, .62), (.385, .312, .220), (.560, .482, .362)); al = X(V_(F(g2, .45, .75), .5), al, (.300, .225, .150)); al = X(1., al, X(.85, (1., 1., 1.), det), 'MULTIPLY')
    borrao = F(S(m1, V_(densa, .085), V_(mancha, .03)), .585, .645); sarda = F(S(g3, V_(densa, .075)), .610, .665); al = X(V_(borrao, .80), al, X(g3, (.060, .036, .022), (.165, .105, .064))); al = X(V_(sarda, .70), al, (.080, .050, .032))
    lar = n.separa(limpa); laranja = V_(F(n.conta('DIVIDE', lar[2], n.conta('MAXIMUM', lar[0], .004)), .42, .16), F(lar[0], .05, .16)); al = X(V_(laranja, .72), al, X(1., escura, (1.25, 1.2, 1.15), 'MULTIPLY')); al = X(1., al, tom, 'MULTIPLY')
    # quanto cada região clareia, e o meio do caminho em manchas, não em mistura lisa
    onde = S(V_(casco, 1.), V_(N(casco), S(V_(pinca, .34), V_(pata, .30), V_(N(n.conta('MAXIMUM', pinca, pata)), .12)))); meio = V_(clareza, N(clareza), 4.)
    cl = V_(F(S(clareza, V_(n.menos(S(V_(g1, .55), V_(g2, .30), V_(g3, .15)), .5), 2.1, meio)), .02, .98, suave=False), onde); cor = X(cl, escura, al)
    # ---------- quina gasta, ponta da unha, pinta na pinça
    ga = V_(quina, F(S(g2, V_(g3, .4)), .52, .86), S(.25, gasto), .62); cor = X(ga, cor, X(.5, (.47, .375, .265), X(1., cor, (1.9, 1.85, 1.75), 'MULTIPLY')))
    chifre = X(F(g2, .35, .65), (.030, .019, .012), (.085, .050, .027)); pt = V_(F(S(ponta, V_(n.menos(g2, .5), .22)), .52, .80), S(.45, V_(pata, .5))); cor = X(V_(pt, .9), cor, chifre)
    pinta = V_(F(d2, .40, .22), F(S(s2, V_(g1, .8)), 1.18, 1.34), pinca, N(pt)); cor = X(V_(pinta, .5), cor, (.16, .095, .060))
    # ---------- pinça usada: nuvem de encardido, pó de areia nas beiradas e arranhão fino
    enc = V_(pinca, F(S(V_(g2, .6), V_(g1, .4)), .47, .68), N(pt)); cor = X(V_(enc, .34), cor, X(1., cor, (.66, .54, .40), 'MULTIPLY')); arr = V_(n.riscos(mm, 5.5, .055, S(.16, V_(gasto, .22))), S(pinca, V_(casco, .5)), F(g3, .36, .52)); cor = X(V_(arr, .45), cor, X(pinca, (.34, .26, .19), (.58, .49, .37)))
    # ---------- risco e lasca do indivíduo
    r0, r1 = n.objv('r0'), n.objv('r1'); ab = n.vet('SUBTRACT', r1, r0); ap = n.vet('SUBTRACT', p0, r0); q = n.conta('DIVIDE', n.vet('DOT_PRODUCT', ap, ab), n.conta('MAXIMUM', n.vet('DOT_PRODUCT', ab, ab), 1e-9), prende=True)
    dr = V_(n.vet('LENGTH', n.vet('SUBTRACT', ap, n.vet('SCALE', ab, esc=q))), 1000.); tem = F(n.vet('LENGTH', ab), .0005, .001); lg = V_(S(.10, V_(g3, .22)), F(V_(q, N(q)), 0., .12)); risco = V_(n.faixa(S(dr, V_(n.menos(g2, .5), .5)), lg, V_(lg, .35)), tem, F(g2, .30, .46))
    dl0 = S(V_(n.vet('LENGTH', n.vet('SUBTRACT', p0, n.objv('l0'))), 1000.), V_(n.menos(g2, .5), 1.6), V_(n.menos(g3, .5), .5)); lr = V_(n.obj('lr'), 1000.); lasca = V_(n.faixa(dl0, lr, V_(lr, .80)), F(lr, .1, .3)); ferida = n.conta('MAXIMUM', V_(risco, .75), lasca); cor = X(V_(ferida, .8), cor, X(g3, (.36, .29, .215), (.60, .51, .40)))
    # ---------- espiral do Taru: pigmento dentro da casca
    e = n.atr('kr_e').outputs['Vector']; sx = n.novo('SeparateXYZ'); n.poe(sx.inputs[0], e); ev = n.novo('CombineXYZ'); n.poe(ev.inputs[0], S(V_(sx.outputs[0], 1 / 2.6), .5)); n.poe(ev.inputs[1], S(V_(sx.outputs[1], 1 / 2.6), .5))
    ti = n.novo('TexImage', image=espiral_imagem(), interpolation='Cubic', extension='CLIP'); n.poe(ti.inputs[0], ev.outputs[0]); pig, erel, fio = n.separa(ti.outputs['Color'])[:3]; vale = V_(sx.outputs[2], marca)
    pg = V_(pig, vale, F(S(g3, V_(dl, -.16), V_(g2, .35)), .30, .52, .38, 1.)); ouro = X(F(S(g2, V_(g3, .5)), .55, .95), (.215, .084, .0060), (.410, .190, .0175)); ouro = X(.6, ouro, X(1., ouro, det, 'MULTIPLY')); ouro = X(V_(F(g3, .56, .66), .6), ouro, (.085, .034, .008)); cor = X(V_(fio, vale, .55), cor, (.100, .048, .015)); cor = X(V_(pg, .95), cor, ouro)
    # ---------- água: entra primeiro nos sulcos; escurece por dentro
    ag = F(S(molhado, V_(S(V_(sulco, .8), V_(n.menos(g1, .5), 1.3), -.12), V_(molhado, N(molhado), 2.6))), .36, .62)
    pp = V_(ag, .40); cor_m = n.vet('DIVIDE', n.vet('SCALE', cor, esc=N(pp)), n.vet('SUBTRACT', (1., 1., 1.), n.vet('SCALE', cor, esc=pp)))
    # ---------- pó nos sulcos e grão grudado
    po = V_(F(S(sulco, V_(barriga, .22), V_(pata, .10), V_(n.menos(g2, .5), 1.0)), .30, .95), areia, N(V_(ag, .7))); cor_p = X(V_(po, .72), cor_m, X(g3, (.120, .104, .088), (.235, .208, .175)))
    dg, sg, sgb, sgc = n.celula(mm, .62); pega = V_(areia, S(V_(ponta, .42), V_(F(sulco, .35, .9), .40), V_(barriga, .16), .012)); grao = V_(n.conta('LESS_THAN', sg, pega), F(dg, .40, .33)); gc = n.novo('ValToRGB'); gc.color_ramp.interpolation = 'CONSTANT'; el = gc.color_ramp.elements
    for i, (x, k) in enumerate(((0, (.055, .051, .051)), (.46, (.145, .122, .102)), (.72, (.300, .250, .168)), (.88, (.62, .56, .48)))): z = el[i] if i < 2 else el.new(x); z.position = x; z.color = (*k, 1)
    n.poe(gc.inputs[0], sgb); cor_f = X(V_(grao, .95), cor_p, X(V_(ag, .5), gc.outputs[0], (.03, .028, .027)))
    # ---------- relevo, em metros
    liso = S(V_(pinca, .50), V_(memb, .7)); fg = V_(N(liso), N(V_(ponta, .8))); cup = F(d1, S(.16, V_(s1b, .26)), .02); temg = F(S(s1, V_(g1, .7)), .62, .78)
    h = S(V_(n.conta('MINIMUM', n.menos(dl, 1.), .9), 5.2e-5, S(.35, V_(fg, .65))), V_(cup, temg, 3.4e-5, S(.16, V_(fg, .84)), perto), V_(g3, 3.0e-5), V_(fino, 7.5e-6, perto), V_(g2, 3.5e-5), V_(F(d2, .30, .10), V_(pinca, F(s2b, .55, .62)), -1.6e-5))
    h = S(h, V_(erel, vale, 7.5e-5), V_(ferida, -6.5e-5), V_(arr, perto, -1.8e-5)); h = S(V_(h, N(V_(ag, .30))), V_(grao, F(dg, .42, .05), 1.5e-4)); b = n.novo('Bump'); n.poe(b.inputs['Strength'], 1.); n.poe(b.inputs['Distance'], 1.); n.poe(b.inputs['Height'], h); nb = b.outputs['Normal']; ng = n.novo('NewGeometry').outputs['Normal']
    nv = n.vet('NORMALIZE', n.vet('ADD', n.vet('SCALE', ng, esc=S(.28, V_(ag, .50))), n.vet('SCALE', nb, esc=S(.72, V_(ag, -.50)))))
    # ---------- brilho por região
    rug = S(.50, V_(pinca, -.15), V_(memb, .28), V_(ponta, -.10), V_(n.menos(g2, .5), .22), V_(n.menos(g3, .5), .14), V_(N(perto), .07)); rug = n.mixf(po, rug, .92); rug = n.mixf(grao, rug, .62); rug = n.mixf(ferida, rug, .82); rug = n.mixf(V_(pg, .5), rug, .44); rug = n.mixf(ag, rug, .30)
    seco = V_(S(.34, V_(pinca, .04), V_(memb, -.30)), F(S(V_(g1, .5), V_(g2, .5)), .34, .62, .25, 1.), N(V_(po, .9)), N(ferida), N(V_(pg, .35)))
    s = n.novo('BsdfPrincipled', subsurface_method='RANDOM_WALK'); I = s.inputs
    for k, v in (('Base Color', cor_f), ('Roughness', rug), ('IOR', 1.52), ('Specular IOR Level', n.mixf(ag, .5, .22)), ('Normal', nb), ('Coat Weight', n.mixf(V_(ag, N(grao)), seco, 1.)), ('Coat Roughness', n.mixf(ag, S(.27, V_(pinca, -.07), V_(n.menos(g2, .5), .20)), .045)), ('Coat IOR', n.mixf(ag, 1.5, 1.33)), ('Coat Normal', nv),
                 ('Subsurface Weight', V_(S(V_(F(fina, .25, .9), S(V_(pinca, .45), V_(pata, .28))), V_(memb, .25)), N(po), N(grao))), ('Subsurface Radius', (1., .42, .20)), ('Subsurface Scale', .0011)): n.poe(I[k], v)
    # ---------- só o raio que sai da câmera paga o material inteiro; reflexo e luz rebatida veem a cor lisa
    d = n.novo('BsdfDiffuse'); n.poe(d.inputs[0], X(V_(clareza, casco), limpa, (.38, .31, .22))); m = n.novo('MixShader'); l = n.novo('LightPath'); n.poe(m.inputs[0], n.conta('MAXIMUM', l.outputs['Is Camera Ray'], l.outputs['Is Transmission Ray'])); n.poe(m.inputs[1], d.outputs[0]); n.poe(m.inputs[2], s.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], m.outputs[0]); return M


def membrana():
    """pele fosca das juntas, para malha que não tem foto"""
    if 'krav_membrana' in bpy.data.materials: return bpy.data.materials['krav_membrana']
    M = bpy.data.materials.new('krav_membrana'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); tc = n.novo('TexCoord'); mm = n.vet('SCALE', tc.outputs['Object'], esc=1000.); g = n.ruido(mm, 1.1, 4., .6); w = n.ruido(n.vet('MULTIPLY', mm, (1., 1., 3.)), .5, 3.)
    b = n.novo('Bump'); n.poe(b.inputs['Distance'], 1.); n.poe(b.inputs['Strength'], 1.); n.poe(b.inputs['Height'], n.vezes(w, 1.1e-4)); s = n.novo('BsdfPrincipled'); I = s.inputs
    for k, v in (('Base Color', n.mix(g, (.17, .125, .085), (.40, .33, .24))), ('Roughness', .72), ('Normal', b.outputs[0]), ('Subsurface Weight', .25), ('Subsurface Radius', (1., .45, .22)), ('Subsurface Scale', .0012)): n.poe(I[k], v)
    o = n.novo('OutputMaterial'); n.poe(o.inputs[0], s.outputs[0]); return M


def simples(nome, cor_atr, rug, spec=.5, sss=0.):
    """material das miudezas: a cor vem de cada ponto"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); s = n.novo('BsdfPrincipled'); n.poe(s.inputs['Base Color'], n.atr(cor_atr).outputs['Color']); n.poe(s.inputs['Roughness'], rug); n.poe(s.inputs['Specular IOR Level'], spec); n.poe(s.inputs['Subsurface Weight'], sss); n.poe(s.inputs['Subsurface Scale'], .0006); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], s.outputs[0]); return M


# ======================================================================= leitura do corpo
def lista(pecas): return list(pecas.values()) if isinstance(pecas, dict) else list(pecas)


def imagem_do(m):
    """a foto do escaneamento que um material usa, se usar"""
    if not m or not m.use_nodes: return None
    return next((x.image for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image and x.image.name != 'krav_espiral'), None)


class Corpo:
    """todas as peças numa lista só de pontos, soldada por posição, na pose de repouso"""
    def __init__(s, pecas):
        s.obj = [o for o in lista(pecas) if o.type == 'MESH' and len(o.data.polygons)]; P, T, U, I, s.fatia = [], [], [], [], []; s.ims = []; base = 0
        for o in s.obj:
            me = o.data; me.calc_loop_triangles(); k, t = len(me.vertices), len(me.loop_triangles); co = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co); M = np.array(o.matrix_world); pc = le_atr(o, 'pos_corpo', 3) if 'pos_corpo' in me.attributes else None; P.append(pc.astype(float) if pc is not None else co.reshape(-1, 3).astype(float) @ M[:3, :3].T + M[:3, 3])
            tr = np.empty(t * 3, np.int32); me.loop_triangles.foreach_get('vertices', tr); lo = np.empty(t * 3, np.int32); me.loop_triangles.foreach_get('loops', lo); mi = np.empty(t, np.int32); me.loop_triangles.foreach_get('material_index', mi); uv = np.zeros(len(me.loops) * 2, np.float32)
            if me.uv_layers: me.uv_layers.active.data.foreach_get('uv', uv)
            qual = []
            for m in me.materials:
                i = imagem_do(m)
                if i and i not in s.ims: s.ims.append(i)
                qual.append(s.ims.index(i) if i else -1)
            T.append(tr.reshape(-1, 3) + base); U.append(uv.reshape(-1, 2)[lo].reshape(-1, 3, 2)); I.append(np.array(qual or [-1])[np.minimum(mi, max(0, len(qual) - 1))]); s.fatia.append(slice(base, base + k)); base += k
        s.P, s.T, s.U, s.I = (np.concatenate(x) for x in (P, T, U, I)); _, um, s.volta = np.unique(np.round(s.P / 2e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True); s.volta = s.volta.reshape(-1); s.p = s.P[um]; s.t = s.volta[s.T]; s.n = len(s.p)
        a, b = s.t[:, [0, 1, 2]].ravel(), s.t[:, [1, 2, 0]].ravel(); s.a, s.b = np.concatenate([a, b]), np.concatenate([b, a]); s.g = np.maximum(1, np.bincount(s.a, minlength=s.n)); s.aresta = float(np.median(np.linalg.norm(s.p[a] - s.p[b], axis=1)))
        c = np.cross(s.p[s.t[:, 1]] - s.p[s.t[:, 0]], s.p[s.t[:, 2]] - s.p[s.t[:, 0]]); s.area = np.linalg.norm(c, axis=1) / 2; N = np.stack([sum(np.bincount(s.t[:, k], c[:, d], s.n) for k in range(3)) for d in range(3)], 1); s.nor = N / np.maximum(1e-20, np.linalg.norm(N, axis=1, keepdims=True))

    def viz(s, v): return np.stack([np.bincount(s.a, v[s.b, k], s.n) for k in range(v.shape[1])], 1) / s.g[:, None]

    def alisa(s, v, raio, peso=None):
        """média em volta, com raio em metros, andando pela malha"""
        um = v.ndim == 1; v = (v[:, None] if um else v).astype(float); k = max(1, int(round((raio / s.aresta) ** 2 / .7)))
        if peso is not None:
            w = peso.astype(float)[:, None]; v = v * w
            for _ in range(k): v = .3 * v + .7 * s.viz(v); w = .3 * w + .7 * s.viz(w)
            v = v / np.maximum(w, 1e-6)
        else:
            for _ in range(k): v = .3 * v + .7 * s.viz(v)
        return v[:, 0] if um else v

    def cor_da_foto(s):
        """cor linear por ponto, e se o ponto tem foto"""
        R = np.zeros((s.n, 3)); W = np.zeros(s.n)
        for k, i in enumerate(s.ims):
            m = s.I == k; W_, H_ = i.size; px = np.empty(W_ * H_ * 4, np.float32); i.pixels.foreach_get(px); px = px.reshape(H_, W_, 4); u = (s.U[m] * .4 + s.U[m].mean(1, keepdims=True) * .6).reshape(-1, 2) % 1; q = px[np.minimum((u[:, 1] * H_).astype(int), H_ - 1), np.minimum((u[:, 0] * W_).astype(int), W_ - 1), :3].astype(float); del px
            q = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); j = s.t[m].ravel(); R += np.stack([np.bincount(j, q[:, c], s.n) for c in range(3)], 1); W += np.bincount(j, minlength=s.n)
        return R / np.maximum(1, W)[:, None], W > 0

    def grava(s, nome, v, tipo):
        """leva um valor por ponto soldado de volta para cada peça"""
        campo = {'FLOAT': 'value', 'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color'}[tipo]; w = v[s.volta].astype(np.float32)
        for o, f in zip(s.obj, s.fatia):
            at = o.data.attributes; x = at.get(nome)
            if x: at.remove(x)
            at.new(nome, tipo, 'POINT').data.foreach_set(campo, w[f].ravel())


def assa_ao(s, perto=.0016, longe=.008, dentro=.0024):
    """sombra de canto de perto e de longe, e finura (o raio que entra e sai do outro lado), por ponto, feita pelo próprio Cycles"""
    sc = bpy.context.scene; M = bpy.data.materials.new('_ao'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); e = n.novo('Emission'); c = n.novo('CombineColor')
    for k, (d, den) in enumerate(((perto, 0), (dentro, 1), (longe, 0))): x = n.novo('AmbientOcclusion', samples=24, inside=bool(den), only_local=False); n.poe(x.inputs['Distance'], d); n.poe(c.inputs[k], x.outputs['AO'])
    n.poe(e.inputs[0], c.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], e.outputs[0]); guarda = []
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    for ob in s.obj:
        me = ob.data; guarda.append([m for m in me.materials]); at = me.color_attributes.new('_ao', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; ob.select_set(True)
        for k in range(len(me.materials)): me.materials[k] = M
        if not len(me.materials): me.materials.append(M)
    bpy.context.view_layer.objects.active = s.obj[0]; sc.render.engine = 'CYCLES'; am = sc.cycles.samples; sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT', target='VERTEX_COLORS'); sc.cycles.samples = am; R = np.zeros((s.n, 3)); W = np.zeros(s.n)
    for ob, f, g in zip(s.obj, s.fatia, guarda):
        me = ob.data; at = me.color_attributes['_ao']; a = np.empty(len(me.vertices) * 4, np.float32); at.data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3]; j = s.volta[f]; R += np.stack([np.bincount(j, a[:, k], s.n) for k in range(3)], 1); W += np.bincount(j, minlength=s.n); me.color_attributes.remove(at)
        for k, m in enumerate(g): me.materials[k] = m
    bpy.data.materials.remove(M); return (R / np.maximum(1, W)[:, None]).T


def regiao_por_nome(s):
    """peso de região a partir do nome da peça"""
    R = {k: np.zeros(len(s.P)) for k in ('pinca', 'pata', 'memb', 'corpo')}
    for o, f in zip(s.obj, s.fatia): n = o.name.split('.')[0]; R['pinca' if n.startswith('pinca') else 'pata' if n.startswith('pata') else 'memb' if n.startswith('dobra') else 'corpo'][f] = 1
    w = np.maximum(1, np.bincount(s.volta, minlength=s.n)); return {k: np.bincount(s.volta, v, s.n) / w for k, v in R.items()}


def prepara(pecas, regiao=None, pontas=None, cima=(0, 0, 1), palma=None):
    """regiao: função (Corpo) -> pesos por ponto, quando as peças não têm nome. pontas: lista de (ponto, comprimento escuro), ou função (Corpo) que a devolve. cima: para onde o dorso olha. palma: (centro, para fora, para cima, raio) da espiral"""
    s = Corpo(pecas); print('PELE: pontos', len(s.P), 'soldados', s.n, 'triângulos', len(s.T), 'aresta', round(s.aresta * 1000, 3), 'mm', flush=True); pontas = pontas(s) if callable(pontas) else pontas; R = (regiao or regiao_por_nome)(s); R = {k: np.clip(s.alisa(v, .0006), 0, 1) for k, v in R.items()}
    ao, den, aol = assa_ao(s); oco = s.p - s.alisa(s.p, .0013); curva = (oco * s.nor).sum(1) / .00016; curva = s.alisa(curva, .0004); curva -= .9 * s.alisa(curva, .0035); sulco = np.clip(np.maximum((1 - ao) * 1.5 - .12, -curva), 0, 1); quina = np.clip(curva * 1.5 - .16, 0, 1) * np.clip(ao * 1.6 - .6, 0, 1); fina = np.clip((1 - s.alisa(den, .0008)) * 1.35 - .15, 0, 1)
    # ---------- cor: separa o que é pigmento do que é luz da foto
    c0, tem = s.cor_da_foto(); vivo = tem & (c0.max(1) > .0045); vivo = s.alisa(vivo.astype(float), .0005) > .72; med = s.alisa(c0, .0012, vivo); falta = s.alisa(vivo.astype(float), .0012) < .30; cheio = ~falta; x = np.where(falta[:, None], 0, med); w = cheio.astype(float)[:, None]
    for _ in range(900):
        if w.min() > 0: break
        sx, sw = s.viz(x * w), s.viz(w); m = (w[:, 0] == 0) & (sw[:, 0] > 0); x[m] = sx[m] / sw[m]; w[m] = 1
    y = x.copy()
    for _ in range(60): y = np.where(falta[:, None], s.viz(y), x)
    med = np.maximum(y, .0008); buraco = np.clip(s.alisa(1 - vivo.astype(float), .0005), 0, 1); nl = s.alisa(s.nor, .004); nl /= np.maximum(1e-9, np.linalg.norm(nl, axis=1, keepdims=True)); d = np.array(cima, float); d /= np.linalg.norm(d)
    casco = np.clip((nl @ d - .10) / .30, 0, 1) * R['corpo']; casco = np.clip(s.alisa(casco, .0012), 0, 1); barriga = np.clip((-(nl @ d) - .52) / .35, 0, 1) * np.maximum(R['corpo'], .6 * R['pata'])
    # véu: no dorso o azul sobe junto com a luz da foto; tira o que passa da proporção do próprio pigmento
    az = med[:, 2] / np.maximum(med[:, 0], 1e-4); m = casco > .9; b0 = float(np.percentile(az[m], 22)) if m.sum() > 100 else .4; veu = np.clip((med[:, 2] - b0 * med[:, 0]) / (VEU[2] - b0 * VEU[0]), 0, None) * .82 * casco; veu = np.minimum(s.alisa(veu, .0025), .8 * med.min(1)); lim = np.maximum(med - veu[:, None] * np.array(VEU), .12 * med)
    # sombra de canto gravada: devolve parte; estouro da foto: baixa para marfim; pinça clara do ano 0
    lim = lim * (np.clip(.35 + .65 * (.5 * ao + .5 * aol), .45, 1) ** -.55)[:, None]; L = lim @ LUM; L2 = np.where(L > .42, .42 + (L - .42) * .36, L); lim = lim * (L2 / np.maximum(L, 1e-5))[:, None]; k = np.clip((L - .55) / .35, 0, 1)[:, None] * .75; lim = lim * (1 - k) + k * L2[:, None] * np.array([1.11, .985, .815])
    L = lim @ LUM; q = np.clip((L - .10) / .16, 0, 1) * R['pinca']; L = L * (1 + .16 * q); L = np.where(L > .36, .36 + (L - .36) * .45, L); lim = lim * (L / np.maximum(lim @ LUM, 1e-5))[:, None]; q = .70 * q[:, None]; lim = lim * (1 - q) + q * L[:, None] * np.array([1.13, .985, .765])
    # ponta: escurece nos últimos milímetros de cada unha
    ponta = np.zeros(s.n)
    for P_, comp in (pontas or []): dd = np.linalg.norm(s.p - np.array(P_), axis=1); ponta = np.maximum(ponta, np.clip(1 - dd / comp, 0, 1) * (1 - R['corpo']))
    esp = np.zeros((s.n, 3))
    if palma is not None:
        ce, fora, alto, raio = (np.array(v, float) for v in palma); fora /= np.linalg.norm(fora); alto = alto - fora * (alto @ fora); alto /= np.linalg.norm(alto); lado = np.cross(alto, fora); r_ = s.p - ce; h = r_ @ fora; ok = (np.abs(h) < .014) & (s.nor @ fora > .15) & (np.linalg.norm(r_, axis=1) < float(raio) * 2.2) & (R['pinca'] > .5)
        u, v = r_ @ lado, r_ @ alto; rr = np.hypot(u, v); est = np.where(rr > 1e-9, np.sqrt(rr ** 2 + np.minimum(h, 0) ** 2) / np.maximum(rr, 1e-9), 1); esp = np.stack([u * est / float(raio), v * est / float(raio), np.clip(s.alisa(ok.astype(float), .0005), 0, 1)], 1)
    s.grava('pos_corpo', s.p, 'FLOAT_VECTOR'); s.grava('kr_a', np.stack([sulco, quina, fina, ponta], 1), 'FLOAT_COLOR'); s.grava('kr_r', np.stack([R['pinca'], R['pata'], R['memb'], barriga], 1), 'FLOAT_COLOR'); s.grava('kr_casco', casco, 'FLOAT'); s.grava('kr_cor', np.concatenate([lim, buraco[:, None]], 1), 'FLOAT_COLOR'); s.grava('kr_med', np.concatenate([med, veu[:, None]], 1), 'FLOAT_COLOR'); s.grava('kr_e', esp, 'FLOAT_VECTOR')
    for o in s.obj: o['kr_pronto'] = 1
    print('PELE: véu médio no dorso', round(float(veu[m].mean()), 4) if m.any() else 0, 'azul/vermelho de referência', round(b0, 3), 'sem foto', round(float((buraco > .5).mean()), 4), 'dorso', int(m.sum()), flush=True); return s


# ======================================================================= miudezas presas à casca
def pontos_na_pele(o, peso, n, rg):
    """sorteia n pontos na peça, com a chance dada por ponto da malha; devolve posição e normal no espaço da peça"""
    me = o.data; me.calc_loop_triangles(); k = len(me.vertices); co = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(k * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    w = np.linalg.norm(np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]]), axis=1) * peso[t].mean(1); tot = w.sum()
    if tot <= 0 or n < 1: return np.zeros((0, 3)), np.zeros((0, 3)), 0.
    i = t[np.minimum(np.searchsorted(np.cumsum(w), rg.random(n) * tot), len(t) - 1)]; u = np.sqrt(rg.random(n)); v = rg.random(n); b = np.stack([1 - u, u * (1 - v), u * v], 1); P = (co[i] * b[..., None]).sum(1); N = (no[i] * b[..., None]).sum(1); return P, N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True)), tot / 2


def le_atr(o, nome, k):
    at = o.data.attributes.get(nome); v = np.zeros(len(o.data.vertices) * k, np.float32)
    if at: at.data.foreach_get({1: 'value', 3: 'vector', 4: 'color'}[k], v)
    return v.reshape(-1, k) if k > 1 else v


def malha(nome, V, F, cor, mat, pai):
    """objeto preso à peça, sem deslocamento: coordenadas já no espaço dela"""
    me = bpy.data.meshes.new(nome); lados = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, lados, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    me.attributes.new('tom', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([cor, np.ones((len(cor), 1))], 1).astype(np.float32).ravel()); me.materials.append(mat); o = bpy.data.objects.new(nome, me); o.parent = pai; col = pai.users_collection[0] if pai.users_collection else bpy.context.scene.collection; col.objects.link(o); return o


def base_em(N, rg):
    """dois eixos ao acaso, perpendiculares a cada normal"""
    a = rg.standard_normal(N.shape); a -= (a * N).sum(1, keepdims=True) * N; a /= np.maximum(1e-9, np.linalg.norm(a, axis=1, keepdims=True)); return a, np.cross(N, a)


f_ = (1 + 5 ** .5) / 2; ICO = np.array([(-1, f_, 0), (1, f_, 0), (-1, -f_, 0), (1, -f_, 0), (0, -1, f_), (0, 1, f_), (0, -1, -f_), (0, 1, -f_), (f_, 0, -1), (f_, 0, 1), (-f_, 0, -1), (-f_, 0, 1)]) / math.hypot(1, f_)
ICOF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
MINERAL = np.array([(.050, .047, .047), (.120, .102, .086), (.205, .168, .120), (.330, .275, .190), (.620, .560, .480)]); CHANCE = np.array([.30, .26, .18, .13, .13])


_r = np.random.default_rng(5); ONDAS = [(_r.normal(0, e, 3), _r.uniform(0, 6.28)) for e in (.35, .5, .7, .9, 1.2, 1.5, 1.9, 2.4)]


def graos(pecas, areia, rg, maximo=5200):
    """grão de areia de verdade grudado: ponta das patas, sulco e barriga"""
    fora = []; W = []; T = []
    for o in lista(pecas):
        a, r = le_atr(o, 'kr_a', 4), le_atr(o, 'kr_r', 4); esp = le_atr(o, 'kr_e', 3)[:, 2]; q = le_atr(o, 'pos_corpo', 3) * 1000; monte = np.clip(sum(np.sin(q @ k + f) for k, f in ONDAS) / 3.2, 0, 1) ** 2; W.append((a[:, 3] ** 1.3 * np.maximum(r[:, 1], .55) + np.clip(a[:, 0] * 1.5 - .45, 0, 1) * .55 + r[:, 3] * .10 + .016) * (.06 + monte)); T.append(pontos_na_pele(o, W[-1], 1, np.random.default_rng(0))[2])
    tot = sum(T)
    for o, w, t in zip(lista(pecas), W, T):
        n = int(round(maximo * areia * t / max(tot, 1e-12)))
        if n < 3: continue
        P, N, _ = pontos_na_pele(o, w, n, rg); A, B = base_em(N, rg); tam = np.clip(np.exp(rg.normal(math.log(.00017), .42, n)), .00007, .00048); e = tam[:, None] * rg.uniform(.65, 1.15, (n, 3)); giro = rg.normal(0, .5, (n, 3)); N2 = N + giro * .5; N2 /= np.linalg.norm(N2, axis=1, keepdims=True); A = A - (A * N2).sum(1, keepdims=True) * N2; A /= np.maximum(1e-9, np.linalg.norm(A, axis=1, keepdims=True)); B = np.cross(N2, A)
        Q = ICO[None] * rg.uniform(.72, 1.18, (n, 12, 1)); V = (P + N * (tam * rg.uniform(.15, .75, n))[:, None])[:, None] + Q[..., :1] * (A * e[:, :1])[:, None] + Q[..., 1:2] * (B * e[:, 1:2])[:, None] + Q[..., 2:] * (N2 * e[:, 2:] * .85)[:, None]; cor = MINERAL[rg.choice(5, n, p=CHANCE)] * rg.uniform(.7, 1.3, (n, 1))
        fora.append(malha('graos_' + o.name, V.reshape(-1, 3), (ICOF[None] + np.arange(n)[:, None, None] * 12).reshape(-1, 3), np.repeat(cor, 12, 0), simples('krav_grao', 'tom', .55), o))
    return fora


def agua():
    """gota: a luz do sol atravessa, senão a casca embaixo fica preta"""
    if 'krav_agua' in bpy.data.materials: return bpy.data.materials['krav_agua']
    M = bpy.data.materials.new('krav_agua'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); g = n.novo('BsdfGlass'); n.poe(g.inputs['IOR'], 1.33); n.poe(g.inputs['Roughness'], 0.); t = n.novo('BsdfTransparent'); n.poe(t.inputs[0], (.94, .95, .95)); m = n.novo('MixShader'); l = n.novo('LightPath'); n.poe(m.inputs[0], n.conta('MAXIMUM', l.outputs['Is Shadow Ray'], l.outputs['Is Diffuse Ray'])); n.poe(m.inputs[1], g.outputs[0]); n.poe(m.inputs[2], t.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], m.outputs[0]); return M


def bola(voltas=2):
    """esfera de triângulos iguais, para gota"""
    V, F = [tuple(v) for v in ICO], [tuple(f) for f in ICOF]
    for _ in range(voltas):
        meio, G = {}, []
        def no_meio(a, b):
            k = (min(a, b), max(a, b))
            if k not in meio: p = np.array(V[a]) + np.array(V[b]); V.append(tuple(p / np.linalg.norm(p))); meio[k] = len(V) - 1
            return meio[k]
        for a, b, c in F: x, y, z = no_meio(a, b), no_meio(b, c), no_meio(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)


def gotas(pecas, quanto, rg, maximo=520):
    """gota parada na casca molhada: muita miúda, pouca grande, meio achatada pelo peso"""
    fora = []; BV, BF = bola(); W = []; T = []
    for o in lista(pecas): a, r, k = le_atr(o, 'kr_a', 4), le_atr(o, 'kr_r', 4), le_atr(o, 'kr_casco', 1); W.append((.35 + k + .5 * r[:, 0]) * (1 - a[:, 3]) * (1 - .7 * a[:, 1]) * (1 - .8 * r[:, 3])); T.append(pontos_na_pele(o, W[-1], 1, np.random.default_rng(0))[2])
    for o, w, t in zip(lista(pecas), W, T):
        n = int(round(maximo * quanto * t / max(sum(T), 1e-12)))
        if n < 1: continue
        P, N, _ = pontos_na_pele(o, w, n, rg); A, B = base_em(N, rg); R = np.clip(np.exp(rg.normal(math.log(.00022), .62, n)), .00008, .0011); ach = np.clip(1 - R / .0045, .7, 1); V = (P + N * (R * .30 * ach)[:, None])[:, None] + R[:, None, None] * (BV[None, :, :1] * (A * rg.uniform(.92, 1.12, (n, 1)))[:, None] + BV[None, :, 1:2] * B[:, None] + BV[None, :, 2:] * (N * ach[:, None])[:, None])
        fora.append(malha('gotas_' + o.name, V.reshape(-1, 3), (BF[None] + np.arange(n)[:, None, None] * len(BV)).reshape(-1, 3), np.ones((n * len(BV), 3)), agua(), o))
    return fora


def cerdas(raizes, rg):
    """raizes: dicionário objeto -> (posição, direção, comprimento) no espaço da peça. Pelo duro, grosso na base, torto para a ponta"""
    fora = []
    for o, (P, D, C) in raizes.items():
        n = len(P)
        if not n: continue
        D = D / np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True)); A, B = base_em(D, rg); K = 5; t = np.linspace(0, 1, K)[None, :, None]; torto = (A * rg.normal(0, .16, (n, 1)) + B * rg.normal(0, .16, (n, 1)))[:, None]; E = P[:, None] + (D[:, None] * t + torto * t ** 2) * C[:, None, None]; g = (rg.uniform(.030, .055, n) * .001)[:, None, None] * np.maximum(.10, (1 - t) ** .8)
        an = np.arange(3) * 2.0944; V = E[:, :, None] + g[:, :, None] * (A[:, None, None] * np.cos(an)[None, None, :, None] + B[:, None, None] * np.sin(an)[None, None, :, None]); q = np.array([(k * 3 + i, k * 3 + (i + 1) % 3, k * 3 + 3 + (i + 1) % 3, k * 3 + 3 + i) for k in range(K - 1) for i in range(3)])
        tom = rg.uniform(0, 1, (n, 1)); cor = (1 - tom) * np.array([(.016, .011, .008)]) + tom * np.array([(.085, .048, .022)]); cor = np.repeat(cor[:, None], K * 3, 1) * (1 + 1.5 * np.repeat(np.linspace(0, 1, K), 3)[None, :, None] ** 2); fora.append(malha('cerdas_' + o.name, V.reshape(-1, 3), (q[None] + np.arange(n)[:, None, None] * K * 3).reshape(-1, 4), cor.reshape(-1, 3), simples('krav_cerda', 'tom', .42), o))
    return fora


def craca(P, N, raio, pai, rg):
    """craca pequena: cone de seis placas com boca funda"""
    A, B = base_em(N[None], rg); A, B = A[0], B[0]; n, V = 30, []; perfil = ((1.0, 0.), (.90, .30), (.72, .62), (.52, .86), (.40, .90), (.30, .70), (.22, .35), (.0, .30)); gomo = rg.uniform(.8, 1.25, 6)
    for r, h in perfil:
        for i in range(n): w = 6.28319 * i / n; k = int(i * 6 / n) % 6; f = i * 6 / n % 1; costela = 1 + .07 * math.sin(i * 2.51 + k) * (r > .45) - .16 * math.exp(-((min(f, 1 - f)) / .10) ** 2) * (r > .25); V.append(P + (A * math.cos(w) + B * math.sin(w)) * r * raio * costela * (1 + .10 * (gomo[k] - 1)) + N * (h * raio * .78 * (gomo[k] if .3 < r < .8 else 1) - raio * .10))
    k = len(perfil); F = np.array([(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n)]); alt = np.repeat([p_[1] for p_ in perfil], n)[:, None]; rr = np.repeat([p_[0] for p_ in perfil], n)[:, None]; cor = np.array([(.40, .365, .315)]) * (.75 + .35 * alt) * rg.uniform(.8, 1.15, (len(V), 1)); cor = np.where((rr < .36), np.array([(.05, .042, .036)]), cor); return malha('craca_' + pai.name, np.array(V), F, cor, simples('krav_craca', 'tom', .78), pai)


# ======================================================================= vestir
def sorteio(semente):
    """o que muda de um bicho para outro; semente 0 é o Taru, neutro"""
    rg = np.random.default_rng(1000 + int(semente))
    if not semente: return dict(tom=(0., 0., 0.), des=(0., 0., 0.), mancha=.25, gasto=.45, cracas=0, risco=0, lasca=0)
    quente, claro = rg.normal(0, .07), rg.normal(0, .13); return dict(tom=tuple(float(x) for x in np.clip([claro + quente, claro, claro - quente * 1.2], -.32, .38)), des=tuple(float(x) for x in rg.uniform(.05, .25, 3)), mancha=float(rg.uniform(.15, 1.)), gasto=float(rg.uniform(.2, 1.)), cracas=int(rg.choice([0, 0, 1, 2, 3])), risco=int(rg.random() < .55), lasca=int(rg.random() < .35))


def muda(pecas, quadro=None, **v):
    """troca parâmetro em todas as peças; quadro=N grava chave"""
    for o in lista(pecas):
        for k, x in v.items():
            assert k in PARAM, k; o['kr_' + k] = [float(i) for i in x] if hasattr(x, '__len__') else float(x)
            if quadro is not None: o.keyframe_insert(data_path=f'["kr_{k}"]', frame=quadro)
        o.update_tag()


def krav_casca(pecas, semente=0, clareza=0., molhado=0., areia=.35, espiral=0., raizes=None, grao_solto=True, gota=None, **troca):
    """veste um bicho já preparado. espiral: 0 a 1, só o Taru usa. raizes: onde nascem as cerdas (ver cerdas). gota: 0 a 1; sem valor, acompanha a água"""
    P = lista(pecas); falta = [o.name for o in P if o.type == 'MESH' and not o.get('kr_pronto')]; assert not falta, f'rode prepara() antes: {falta[:5]}'; z = {**sorteio(semente), **troca}; rg = np.random.default_rng(77 + int(semente)); fora = []
    for o in P:
        for i, m in enumerate(o.data.materials):
            im = imagem_do(m)
            if im and not m.name.startswith('krav_casca_'): o.data.materials[i] = casca(im)
            elif not im and o.name.startswith('dobra'): o.data.materials[i] = membrana()
    muda(P, clareza=clareza, molhado=molhado, areia=areia, espiral=espiral, gasto=z['gasto'], mancha=z['mancha'], tom=z['tom'], des=z['des'], r0=(0, 0, 0), r1=(0, 0, 0), l0=(9, 9, 9), lr=0.)
    dono = max(P, key=lambda o: float(le_atr(o, 'kr_casco', 1).sum())); cas = le_atr(dono, 'kr_casco', 1); kp = le_atr(dono, 'pos_corpo', 3); alvo = np.clip(cas - .8, 0, 1)
    def no_dorso(k=1): return pontos_na_pele(dono, alvo, k, rg)[:2]
    def repouso(q): co = np.empty(len(dono.data.vertices) * 3, np.float32); dono.data.vertices.foreach_get('co', co); i = np.linalg.norm(co.reshape(-1, 3) - q, axis=1).argmin(); return kp[i]
    if z['risco']: a, na = (x[0] for x in no_dorso()); A, _ = base_em(na[None], rg); b = a + A[0] * rg.uniform(.007, .016); muda(P, r0=repouso(a), r1=repouso(b))
    if z['lasca']: a = no_dorso()[0][0]; muda(P, l0=repouso(a), lr=float(rg.uniform(.0011, .0024)))
    for _ in range(z['cracas']): a, na = (x[0] for x in no_dorso()); fora.append(craca(a, na, float(rg.uniform(.0009, .0021)), dono, rg))
    if raizes: fora += cerdas(raizes, rg)
    if grao_solto and areia > 0: fora += graos(P, areia, rg)
    gota = max(0., molhado - .35) / .65 if gota is None else gota
    if gota > 0: fora += gotas(P, gota, rg)
    return fora


def lente(cena):
    """diz ao material quanto vale um ponto de tela; chamar depois de escolher câmera e tamanho (e a cada quadro, se o zoom mudar)"""
    c = cena.camera.data; w = cena.render.resolution_x * cena.render.resolution_percentage / 100; cena['kr_pix'] = float(c.sensor_width / c.lens / w) if c.type == 'PERSP' else 0.
