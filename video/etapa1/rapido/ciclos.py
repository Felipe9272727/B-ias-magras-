"""ciclos.py: o mesmo quadro, já montado, com um ajuste do Cycles mudado por vez. Diz quanto cada ajuste custa em tempo e em imagem.
   render.py ... quadros=271 provas=rapido/ciclos.py lista=rapido/lista_a.txt recorte=200,330,800,450
lista: uma prova por linha, "nome chave=valor chave=valor"; o que não aparece fica como o render.py deixou. Saem <nome>_<quadro>.png (cor do filme, sem granulado de 8 bits) e tempos.json
recorte: x,y,largura,altura em pontos do quadro inteiro, a partir do canto de cima à esquerda. Sem ele, o quadro inteiro.   ate=75: não começa prova nova depois de 75 minutos"""
import json, os, time
import bpy
T0 = time.time()
ONDE = dict(am=('c', 'samples', int), lim=('c', 'adaptive_threshold', float), min=('c', 'adaptive_min_samples', int), adap=('c', 'use_adaptive_sampling', int), arv=('c', 'use_light_tree', int), luzlim=('c', 'light_sampling_threshold', float),
            ceu=('w', 'sampling_method', str), mapa=('w', 'sample_map_resolution', int), limpa=('c', 'use_denoising', int), pre=('c', 'denoising_prefilter', str), qual=('c', 'denoising_quality', str), guia=('c', 'denoising_input_passes', str),
            max=('c', 'max_bounces', int), dif=('c', 'diffuse_bounces', int), bri=('c', 'glossy_bounces', int), tra=('c', 'transmission_bounces', int), vaza=('c', 'transparent_max_bounces', int), cind=('c', 'sample_clamp_indirect', float), cdir=('c', 'sample_clamp_direct', float),
            padrao=('c', 'sampling_pattern', str), semente=('c', 'seed', int), anim=('c', 'use_animated_seed', int), borrao=('r', 'use_motion_blur', int), filtro=('c', 'filter_width', float), fosco=('c', 'blur_glossy', float))


_antes = {}
def tinta_do_grao(modo):
    """tinta=liso: o grão perde o relevo fino (o Cycles calcula o ruído dele 3 vezes por raio); tinta=raso: também o ruído fica com uma oitava só; sem nada: volta ao que era. Só nas tintas de grão"""
    for m in bpy.data.materials:
        if not (m.name.startswith('grao_') and m.use_nodes): continue
        t = m.node_tree; p = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None); e = p and p.inputs['Normal']
        if not p: continue
        if m.name not in _antes: _antes[m.name] = (e.links[0].from_socket if e.links else None, {n.name: n.inputs['Detail'].default_value for n in t.nodes if n.type == 'TEX_NOISE'})
        de, det = _antes[m.name]
        if modo and e.links: t.links.remove(e.links[0])
        if not modo and de and not e.links: t.links.new(de, e)
        for n, v in det.items(): t.nodes[n].inputs['Detail'].default_value = 0. if modo == 'raso' else v


def contagem(arq):
    """média de amostras por ponto, lida do passe do próprio Cycles"""
    try:
        import OpenImageIO as oiio, numpy as np
        i = oiio.ImageInput.open(arq); s = i.spec(); n = list(s.channelnames); k = next(q for q, c in enumerate(n) if 'Sample Count' in c); a = np.asarray(i.read_image(k, k + 1, oiio.FLOAT)); i.close(); return float(a.mean()), float(a.max()), float(a.min())
    except Exception as e: print('SEM CONTAGEM', repr(e)[:160], flush=True); return None


def roda(cena, op, quadros, troca, diz):
    r, c, w = cena.render, cena.cycles, cena.world.cycles; dono = dict(r=r, c=c, w=w); base = {k: getattr(dono[d], a) for k, (d, a, _) in ONDE.items() if hasattr(dono[d], a)}; guarda = r.use_persistent_data; r.dither_intensity = 0; W, H = r.resolution_x, r.resolution_y
    print('BASE', base, 'arvore de luz', c.use_light_tree, flush=True)
    if op.get('recorte'): x, y, l, a = (int(v) for v in op['recorte'].split(',')); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x + .25) / W, (x + l + .25) / W, (H - y - a + .25) / H, (H - y + .25) / H
    aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L = []
    for l in open(next(p for p in (op['lista'], f'{aqui}/{op["lista"]}') if os.path.exists(p))):
        l = l.split('#')[0].split()
        if l: L.append((l[0], dict(p.split('=', 1) for p in l[1:])))
    conta = op.get('conta', '1') == '1'; cena.view_layers[0].cycles.pass_debug_sample_count = conta; R = []; tmp = f'{os.environ.get("PH", ".")}/_prova.exr'; i = r.image_settings
    for f in quadros:
        troca(f)
        for nome, muda in L:
            if time.time() - T0 > 60 * float(op.get('ate', 75)): diz('PAROU por tempo antes de', nome); break
            muda = dict(muda); e = muda.pop('estados', '')                                                 # estados=2: o dobro de raios de uma vez NA PLACA (variável do próprio Cycles). Só vale em sessão nova, então esta prova entrega a cena de novo
            if e: os.environ['CYCLES_CONCURRENT_STATES_FACTOR'] = e
            else: os.environ.pop('CYCLES_CONCURRENT_STATES_FACTOR', None)
            r.use_persistent_data = guarda and not e
            tinta = muda.pop('tinta', '')
            if tinta != getattr(roda, 'tinta', ''): tinta_do_grao(tinta); roda.tinta = tinta
            for k, v in {**base, **muda}.items():
                d, a, tipo = ONDE[k]; v = tipo(v)
                if getattr(dono[d], a) != v: setattr(dono[d], a, v)
            if 'ceu' in muda or 'mapa' in muda or (R and R[-1].get('mexeu_ceu')): cena.world.update_tag()
            print('PROVA', nome, f + 1, flush=True); i.file_format = 'OPEN_EXR_MULTILAYER' if conta else 'PNG'; i.color_depth = '16' if conta else '8'
            if conta: i.exr_codec = 'ZIPS'
            r.filepath = tmp if conta else f'{op["saida"]}/{nome}_{f + 1:05d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t; n = contagem(tmp) if conta else None
            if conta: i.file_format = 'PNG'; i.color_mode = 'RGB'; i.color_depth = '8'; i.compression = 60; bpy.data.images['Render Result'].save_render(f'{op["saida"]}/{nome}_{f + 1:05d}.png', scene=cena)
            R.append(dict(nome=nome, quadro=f + 1, muda=muda, total=round(t, 2), contagem=n, mexeu_ceu='ceu' in muda or 'mapa' in muda)); json.dump(R, open(f'{op["saida"]}/tempos.json', 'w'), indent=0); diz('FEITA', nome, f + 1, muda, '%.1f s' % t, 'amostras', n)
    if op.get('grava') == '1':                                                                            # quanto custa gravar o quadro: a cor do filme é calculada no processador, depois vem o arquivo
        for nome, f, x in (('png30', 'PNG', dict(color_depth='8', compression=30)), ('png5', 'PNG', dict(color_depth='8', compression=5)), ('png90', 'PNG', dict(color_depth='8', compression=90)), ('jpg93', 'JPEG', dict(quality=93)), ('exr_cru', 'OPEN_EXR', dict(color_depth='16', exr_codec='NONE')), ('exr_dwaa', 'OPEN_EXR', dict(color_depth='16', exr_codec='DWAA'))):
            i.file_format = f; i.color_mode = 'RGB'; [setattr(i, k, v) for k, v in x.items()]; p = f'{os.environ.get("PH", ".")}/_g'; S = []
            try:
                for _ in range(3): t = time.time(); bpy.data.images['Render Result'].save_render(p, scene=cena); S.append(time.time() - t)
                print('GRAVA %s: %.2f s, %.1f MB' % (nome, min(S), os.path.getsize(p) / 2 ** 20), flush=True)
            except Exception as e: print('GRAVA', nome, 'falhou', repr(e)[:120], flush=True)
