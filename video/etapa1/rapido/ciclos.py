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
            padrao=('c', 'sampling_pattern', str), semente=('c', 'seed', int), borrao=('r', 'use_motion_blur', int), filtro=('c', 'filter_width', float), fosco=('c', 'blur_glossy', float))


def contagem(arq):
    """média de amostras por ponto, lida do passe do próprio Cycles"""
    try:
        import OpenImageIO as oiio, numpy as np
        i = oiio.ImageInput.open(arq); s = i.spec(); n = list(s.channelnames); k = next(q for q, c in enumerate(n) if 'Sample Count' in c); a = np.asarray(i.read_image(k, k + 1, oiio.FLOAT)); i.close(); return float(a.mean()), float(a.max()), float(a.min())
    except Exception as e: print('SEM CONTAGEM', repr(e)[:160], flush=True); return None


def roda(cena, op, quadros, troca, diz):
    r, c, w = cena.render, cena.cycles, cena.world.cycles; dono = dict(r=r, c=c, w=w); base = {k: getattr(dono[d], a) for k, (d, a, _) in ONDE.items() if hasattr(dono[d], a)}; r.dither_intensity = 0; W, H = r.resolution_x, r.resolution_y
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
            for k, v in {**base, **muda}.items():
                d, a, tipo = ONDE[k]; v = tipo(v)
                if getattr(dono[d], a) != v: setattr(dono[d], a, v)
            if 'ceu' in muda or 'mapa' in muda or (R and R[-1].get('mexeu_ceu')): cena.world.update_tag()
            print('PROVA', nome, f + 1, flush=True); i.file_format = 'OPEN_EXR_MULTILAYER' if conta else 'PNG'; i.color_depth = '16' if conta else '8'
            if conta: i.exr_codec = 'ZIPS'
            r.filepath = tmp if conta else f'{op["saida"]}/{nome}_{f + 1:05d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t; n = contagem(tmp) if conta else None
            if conta: i.file_format = 'PNG'; i.color_mode = 'RGB'; i.color_depth = '8'; i.compression = 60; bpy.data.images['Render Result'].save_render(f'{op["saida"]}/{nome}_{f + 1:05d}.png', scene=cena)
            R.append(dict(nome=nome, quadro=f + 1, muda=muda, total=round(t, 2), contagem=n, mexeu_ceu='ceu' in muda or 'mapa' in muda)); json.dump(R, open(f'{op["saida"]}/tempos.json', 'w'), indent=0); diz('FEITA', nome, f + 1, muda, '%.1f s' % t, 'amostras', n)
