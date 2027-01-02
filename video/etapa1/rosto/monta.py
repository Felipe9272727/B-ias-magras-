"""monta.py: constrói o rosto a partir do corpo_base_v0 e grava rosto_v1.blend (peças), rosto_esqueleto.json e o recorte. argumento: versão (v1)"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from fixo import *
import boca, olho, antena, pelos, atlas
sys.path.insert(0, PH)
from recorte import apaga, no_arquivo
VER = ([a for a in sys.argv[sys.argv.index('--') + 1:] if not a.startswith('-')] + ['v1'])[0] if '--' in sys.argv else 'v1'
ESQ = dict(unidade='m', largura_carapaca=.08, pecas={}, poses={}); OBJ = {}

def imagem(nome, A):
    """foto própria em 8 bits (cor linear entra, sRGB sai), guardada dentro do .blend"""
    h, l = A.shape[:2]; im = bpy.data.images.new(nome, l, h, alpha=False); im.pixels.foreach_set(np.concatenate([np.clip(srgb(A), 0, 1), np.ones((h, l, 1))], 2).astype(np.float32).ravel()); im.file_format = 'PNG'; im.pack(); im.use_fake_user = True; return im

def casca_simples(nome, im):
    """pele com foto: o bloco PELE troca por krav_casca; sozinha já serve de prova"""
    return simples(nome, aspero=.48, imagem=im)

def aproxima(o, r, nome):
    """versão mais leve da malha, com o UV junto"""
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.remove(m); me.name = nome; me.use_fake_user = True; return me

def peca(nome, pai, pivo, eixos, limites, partes, mats, cerda=False, **extra):
    """partes: dicionários com V (mm, eixo do arquivo), F e, se tiver, uvf (por canto) ou uv (por ponto), M (por face), mat, cor"""
    k = 0; Vs, Fs, Us, Ms, Cs, Qs = [], [], [], [], [], []
    for p in partes:
        F = p['F']; n = len(p['V'])
        if not cerda and 'cor' not in p and nome != 'rosto_fixo':
            a, b, c = (p['V'][F[:, e]] for e in range(3)); g = np.cross(b - a, c - a)
            if (g * ((a + b + c) / 3 - p['V'].mean(0))).sum() < 0: F = F[:, ::-1]; p = dict(p, **({'uvf': p['uvf'][:, ::-1]} if 'uvf' in p else {}))
        Vs.append(p['V']); Fs.append(F + k); k += n; Us.append(p['uvf'] if 'uvf' in p else p['uv'][F] if 'uv' in p else np.zeros((len(F), 3, 2))); Ms.append(p['M'] if 'M' in p else np.full(len(F), p.get('mat', 0))); Cs.append(np.broadcast_to(p['cor'], (n, 3)) if 'cor' in p else np.full((n, 3), .2)); Qs.append(p['q'] if 'q' in p else np.zeros(n))
    V, F, UV, M, C, q = (np.concatenate(x) for x in (Vs, Fs, Us, Ms, Cs, Qs)); pv = para_contrato(np.asarray(pivo)[None])[0]; X = para_contrato(V) - pv; atr = dict(tom=('FLOAT_COLOR', np.concatenate([C, np.ones((len(C), 1))], 1)))
    if any('beira' in p for p in partes): atr['beira'] = ('FLOAT', np.concatenate([p['beira'] if 'beira' in p else np.zeros(len(p['V'])) for p in partes]))
    def faz(sufixo, fica=None):
        if fica is None: return malha(nome, X, F, mats, M, UV, True, atr).data
        f = fica[F[:, 0]]; X2, F2, us = compacta(X, F[f]); return malha(nome, X2, F2, mats, M[f], UV[f], True, dict(tom=('FLOAT_COLOR', atr['tom'][1][us]))).data
    o = malha('krav:' + nome, X, F, mats, M, UV, True, atr); o.data.name = nome + '@perto'; o['peca'] = nome; o.location = pv; o.rotation_mode = 'QUATERNION'; o.data.use_fake_user = True
    if cerda:
        for s, p in (('medio', .30), ('multidao', .05)): me = faz(s, q < p); me.name = f'{nome}@{s}'; me.use_fake_user = True
        for x in [x for x in bpy.data.objects if x.name.split('.')[0] == nome]: bpy.data.objects.remove(x)
    else:
        bpy.context.view_layer.update()
        for s, r in (('medio', .22), ('multidao', .035)): aproxima(o, max(r, 60 / len(F)), f'{nome}@{s}')
    ESQ['pecas'][nome] = dict(pai=pai, pivo=[round(float(v), 7) for v in pv], eixos=[[round(float(v), 6) for v in dir_contrato(e / np.linalg.norm(e))] for e in np.asarray(eixos, float).reshape(-1, 3)], limites=limites, **extra); OBJ[nome] = o; diz('PECA', nome, 'pontos', len(V), 'tri', len(F), {s: len(bpy.data.meshes[f'{nome}@{s}'].polygons) for s in ('medio', 'multidao')}); return o

def mat_cor(nome, aspero, translu=0., brilho=.5, verniz=0.):
    """cor guardada no ponto (atributo tom), para cerda e antena"""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tom'; nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = aspero; b.inputs['Specular IOR Level'].default_value = brilho; b.inputs['Coat Weight'].default_value = verniz; b.inputs['Coat Roughness'].default_value = .12
    if translu: t = nt.nodes.new('ShaderNodeBsdfTranslucent'); g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = .72; nt.links.new(a.outputs['Color'], g.inputs[0]); nt.links.new(g.outputs[0], t.inputs[0]); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = translu; nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m

def rugoso(m):
    """mancha e grão miúdo na antena, para não parecer conta de plástico"""
    nt = m.node_tree; L = nt.links; b = nt.nodes['Principled BSDF']; a = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); tc = nt.nodes.new('ShaderNodeTexCoord'); n1, n2 = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeTexNoise')
    for n, s_, d in ((n1, 1500., 4), (n2, 9000., 2)): n.inputs['Scale'].default_value = s_; n.inputs['Detail'].default_value = d; L.new(tc.outputs['Object'], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .36, .66, .35, 1.7; L.new(n1.outputs[0], r.inputs['Value']); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; L.new(a.outputs['Color'], v.inputs[0]); L.new(r.outputs['Result'], v.inputs['Scale']); L.new(v.outputs['Vector'], b.inputs['Base Color'])
    s_ = nt.nodes.new('ShaderNodeMath'); s_.operation = 'ADD'; L.new(n1.outputs[0], s_.inputs[0]); L.new(n2.outputs[0], s_.inputs[1]); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .00009; bp.inputs['Strength'].default_value = .8; L.new(s_.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])

def main():
    sc, kb = abre_base(); ims = imagens_base(); P, F, UV, Mi, pelo = base(); F0, UV0, M0 = F[~pelo], UV[~pelo], Mi[~pelo]; diz('base', len(P), len(F0)); s, a, sm, w, n = volume(P, F0); c = P[F0].mean(1); rasg = (le(a, LO, H, c) > .16) & ((c > LO) & (c < HI)).all(1); diz('rasgado', int(rasg.sum())); ok = ~rasg; ft = Foto(P, F0[ok], UV0[ok], M0[ok], ims); Y = frente(sm); diz('foto pronta')
    # ---------- foto da boca, relevo e peças que mexem
    C, tem, _ = boca.mapa_frente(ft); C = preenche(C, tem); diz('mapa', C.shape, 'com foto', round(float(tem.mean()), 3)); C = boca.sem_brilho(C); h = boca.relevo_da_foto(C); rng = np.random.default_rng(11); med = {}; lados = {}; olhos = {}
    for l in 'DE': porta, palpo, lobs, med[l] = boca.constroi(l, Y, h, rng, C); lados[l] = (porta, palpo, lobs)
    fb = boca.foto_boca(C, rng, [med[l]['isquio'] for l in 'DE']); im_boca = imagem('krav_boca', fb); tam = (fb.shape[1], fb.shape[0]); col = dict(D=boca.WH[0] + boca.AVESSO, E=boca.WH[0] + boca.AVESSO + med['D']['isquio'].shape[1])
    for l in 'DE': olhos[l] = olho.constroi_olho(l, ft, rng)
    diz('boca e olhos prontos')
    # ---------- parte parada
    sf, lugar = boca.abre_lugar(sm.copy(), n, med, Y); boca.tira_prateleira(sf, n); boca.fossa(sf, n)
    for l in 'DE': tira_olho(sf, n, olhos[l][2])
    diz('volume aberto'); V, Q, f, L, d = casca_fixa(sf, None, ft, w, None); V, Q = sem_lasca(V, Q); im_r, uvq = atlas.assa(V, Q, ft, rng, diz); T_ = triang(Q); uvt = np.concatenate([uvq[:, [0, 1, 2]], uvq[:, [0, 2, 3]]]); diz('fixo', len(V), 'quadros', len(Q))
    cerda = mat_cor('rosto_cerda', .36, .22, .5); mb = casca_simples('casca_boca', im_boca); mr = casca_simples('casca_rosto', imagem('krav_rosto', im_r)); ant = mat_cor('rosto_antena', .50, 0, .5, .15); rugoso(ant); import cornea; mc = cornea.material(); zero = para_mm(np.zeros((1, 3)))[0]
    peca('rosto_fixo', 'corpo', zero, [], [], [dict(zip(('V', 'F', 'uvf'), saia(V, T_, uvt)), mat=0), dict(zip(('V', 'F', 'uvf'), forro(P, F0, V, T_, uvt)), mat=0)], [mr]); peca('cerda_rosto', 'rosto_fixo', zero, [], [], [pelos.pelos_fixos(V, Q, rng)], [cerda], True)
    for l in 'DE':
        porta, palpo, lobs, m = *lados[l], med[l]; pp, lo_ = m['palpo'], m['lobulo']
        for p in porta + palpo:
            if p['mat'] != 2: p['uv'] = boca.uv_foto(p, tam, col[l]); p['mat'] = 0
        for p in lobs:
            if p['mat'] != 2: p['uv'] = boca.uv_foto(p, tam, col[l]); p['mat'] = 0
        liso = lambda L: [p for p in L if p['mat'] != 2]; fio = lambda L: [dict(p, mat=0) for p in L if p['mat'] == 2]
        peca('boca_' + l, 'corpo', m['pivo'], m['eixos'], m['limites'], liso(porta), [mb]); peca('cerda_boca_' + l, 'boca_' + l, m['pivo'], [], [], fio(porta), [cerda], True)
        peca('palpo_' + l, 'boca_' + l, pp['pivo'], pp['eixos'], pp['limites'], liso(palpo), [mb]); peca('cerda_palpo_' + l, 'palpo_' + l, pp['pivo'], [], [], fio(palpo), [cerda], True)
        peca('miolo_' + l, 'corpo', lo_['pivo'], lo_['eixos'], lo_['limites'], liso(lobs), [mb]); peca('cerda_miolo_' + l, 'miolo_' + l, lo_['pivo'], [], [], fio(lobs), [cerda], True)
        partes, Co, mo = olhos[l]; im = imagem('krav_olho_' + l, Co); mh = casca_simples('casca_olho_' + l, im); peca('olho_' + l, 'corpo', mo['pivo'], mo['eixos'], mo['limites'], [partes[0]], [mh], deita_graus=round(mo['deita'], 1)); pc = para_contrato(mo['centro'][None])[0]; peca('cornea_' + l, 'olho_' + l, mo['pivo'], [], [], [dict(partes[1], mat=0)], [mc], centro=[round(float(v), 6) for v in pc], olha=[round(float(v), 4) for v in dir_contrato(mo['cornea'])]); peca('cerda_olho_' + l, 'olho_' + l, mo['pivo'], [], [], [dict(p, mat=0) for p in partes[2:]], [cerda], True)
        for nome, faz in (('antena_', antena.constroi_antena), ('antenula_', antena.constroi_antenula)): pa, ma = faz(l, rng); peca(nome + l, 'corpo', ma['pivo'], ma['eixos'], ma['limites'], pa, [ant, cerda])
    # ---------- cursos: cabe sem atravessar? distância de cada ponto da peça até a casca parada (mm; negativo = atravessou)
    import krav
    esq = krav.le_esqueleto(ESQ)
    def choque(nome, filhos, ang):
        M = krav.mundo(esq, ang); r = []
        for p in [nome] + filhos: o = OBJ[p]; co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', co); q = co.reshape(-1, 3)[::3].astype(float) + np.array(esq['pecas'][p]['pivo']); q = para_mm(q @ M[p][:3, :3].T + M[p][:3, 3]); r.append(le(sf, LO, H, q))
        r = np.concatenate(r); return f'{r.min():.2f}/{(r < -.15).mean() * 100:.1f}%'
    for l in 'DE':
        for g in (0, 15, 30, 45, 60, 72, 78): diz('CHOQUE boca', l, g, choque('boca_' + l, ['palpo_' + l], {'boca_' + l: [g, 0]}))
        d = ESQ['pecas']['olho_' + l]['deita_graus']
        for g in np.linspace(0, 1, 7): diz('CHOQUE olho', l, round(float(g * d)), choque('olho_' + l, ['cornea_' + l], {'olho_' + l: [g * d, 0]}))
    M = {g: krav.mundo(esq, {'boca_E': [g, 0], 'boca_D': [g, 0]}) for g in (0, 72)}; pd = {l: np.concatenate([p['V'] for p in lados[l][1] if p['mat'] != 2]) for l in 'ED'}; pl = {l: np.concatenate([p['V'] for p in lados[l][0] if p['mat'] != 2]) for l in 'ED'}
    for g in M:
        r = {}
        for l in 'ED': lv = lambda q: (lambda w: w @ M[g]['boca_' + l][:3, :3].T + M[g]['boca_' + l][:3, 3])(para_contrato(q)); r[l] = (np.abs(lv(pd[l])[:, 0] - K.MEIO * U / 1000).min() * 1000, np.abs(lv(pl[l])[:, 0] - K.MEIO * U / 1000).min() * 1000)
        diz('VÃO', g, 'graus: entre palpos', round((r['E'][0] + r['D'][0]) / 80, 3), 'L; entre placas', round((r['E'][1] + r['D'][1]) / 80, 3), 'L')
    dE, dD = (ESQ['pecas']['olho_' + l]['deita_graus'] for l in 'ED'); ESQ['poses'] = dict(neutro={}, boca_abre=dict(boca_E=[72, 0], boca_D=[72, 0], palpo_E=[22, 8], palpo_D=[22, 8]), olho_recolhe=dict(olho_E=[dE, 0], olho_D=[dD, 0], antena_E=[-8, 6], antena_D=[8, 6]), mastiga=dict(boca_E=[5, 0], boca_D=[60, 0], palpo_E=[0, 0], palpo_D=[0, 10])); ESQ['o_que_e'] = 'rosto do Kravi. pecas do contrato: boca_*, olho_*, antena_*, antenula_*. extras: rosto_fixo (parte parada, sem eixo), palpo_* (filho da portinha), miolo_* (segundo maxilipede, atras da portinha), cornea_*, cerda_* (presas, sem eixo). eixo 1 da boca abre, eixo 2 tomba para a frente; eixo 1 do olho deita na orbita, eixo 2 gira na haste. gestos com tempo medido em rosto/vida.py'
    json.dump(ESQ, open(f'{SAIDA}/rosto_esqueleto.json', 'w'), indent=1)
    # ---------- recorte do corpo
    fora = apaga(para_contrato(P[F].mean(1))); np.savez_compressed(f'{SAIDA}/rosto_recorte_{VER}.npz', apaga=fora, faces=len(F)); diz('recorte', int(fora.sum()), 'faces de', len(F))
    for o in list(bpy.data.objects):
        if not o.name.startswith('krav:'): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        if '@' not in m.name: bpy.data.meshes.remove(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None; bpy.ops.wm.save_as_mainfile(filepath=f'{SAIDA}/rosto_{VER}.blend', compress=True); diz('GRAVOU', round(os.path.getsize(f'{SAIDA}/rosto_{VER}.blend') / 1e6, 1), 'MB')

if __name__ == '__main__': main()
