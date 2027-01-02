# rende_fundo.py: o render.py da LUZ (lido, nunca copiado) com o fundo reaproveitado. Pedido igual ao do render.py mais  rets=<fundo_P4.json do planeja.py>
#   quadro inteiro: sai normal, mais a profundidade (guia/g*.exr, 1 amostra sem desfoque nem foco). Quadro do meio: só os retângulos do json, em q00405_0.png, q00405_1.png ...   Depois: guia.py e junta_fundo.py
import json, os, sys, time
AQ = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.join(os.path.dirname(AQ), 'luz', 'render.py'); fonte = open(ARQ).read().rstrip(); assert fonte.endswith('principal()')
g = {'__name__': '__main__', '__file__': ARQ}; exec(compile(fonte[:-len('principal()')], ARQ, 'exec'), g); bpy, op, diz = g['bpy'], g['op'], g['diz']; P = json.load(open(op['rets'])); R = {int(k): v for k, v in P['retangulos'].items()}; INT = set(P['inteiros'])
def borda(f):
    r = bpy.context.scene.render; v = R.get(f); r.use_border = r.use_crop_to_border = v is not None
    if v: borda.ret(r, v[0])
def ret(r, v): W, H = r.resolution_x, r.resolution_y; x0, y0, x1, y1 = v; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + .25) / W, (x1 + .25) / W, (H - y1 + .25) / H, (H - y0 + .25) / H
borda.ret = ret
@bpy.app.handlers.persistent
def troca(cena, *_): borda(cena.frame_current + 1)
def anota(**k): open(op['saida'] + '/tempos.jsonl', 'a').write(json.dumps(k) + '\n')
def depois(cena, arq):
    r, c, v, i = cena.render, cena.cycles, cena.view_layers[0], cena.render.image_settings; f = cena.frame_current + 1; n = '%05d' % f; anota(quadro=f, nome='inteiro' if f in INT else 'ret0', s=round(time.time() - depois.t, 2)); cam = cena.camera
    if f in R:
        os.replace(arq, arq[:-4] + '_0.png')
        for j, v_ in enumerate(R[f][1:], 1): ret(r, v_); r.filepath = f'{arq[:-4]}_{j}.png'; t = time.time(); bpy.ops.render.render(write_still=True); anota(quadro=f, nome=f'ret{j}', s=round(time.time() - t, 2))
    else:
        ex = (i.file_format, i.color_depth, i.compression, c.samples); os.makedirs(op['saida'] + '/guia', exist_ok=True); v.use_pass_z = True; r.use_motion_blur = False; c.use_denoising = False; c.samples = 1; cam.data.dof.use_dof = False; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIP'; r.filepath = f'{op["saida"]}/guia/g{n}.exr'; t = time.time(); bpy.ops.render.render(write_still=True); anota(quadro=f, nome='profundidade', s=round(time.time() - t, 2))
        v.use_pass_z = False; r.use_motion_blur = float(op['desfoque']) > 0; c.use_denoising = op['limpeza'] != 'nao'; cam.data.dof.use_dof = True; i.file_format, i.color_depth = ex[:2]; i.compression = ex[2]; i.color_mode = 'RGB'; c.samples = ex[3]
    json.dump(dict(pos=list(cam.matrix_world.translation), giro=[list(l) for l in cam.matrix_world.to_3x3()], mm=cam.data.lens, sensor=cam.data.sensor_width, janela=[0, 0, 1920, 1080]), open(f'{op["saida"]}/cam{n}.json', 'w')); diz('FEITO', f, 'inteiro' if f in INT else f'{len(R[f])} retangulos'); depois.t = time.time()
depois.t = time.time(); _cria = g['cria_cameras']
def cria(*a): k = _cria(*a); bpy.app.handlers.frame_change_post.append(troca); return k
g['cria_cameras'] = cria; g['revela'] = depois; eval(compile('principal()', ARQ, 'exec'), g)
