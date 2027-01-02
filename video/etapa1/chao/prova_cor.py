"""Confere em número se o chão de longe (malha pintada) tem a cor do chão de perto (grãos) e se a umidade escurece os dois igual.
Uso: prova_cor.py -- [lado=70] [alto=22, graus da câmera]"""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('CHAO_FASE', '0')          # a cor é medida sem o fator de ângulo
import chao, palco, areia, graos

os.environ['CHAO_SEM_REACAO'] = '1'; A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}
S = os.environ['SAIDA']; MEDIDO = {}
palco.LENTES['cor'] = ((.300, .050, .0), .16, 0, float(A.get('alto', 22)), 60, 64)
for umido in (0, 1):
    bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; chao.usa('A'); guarda = chao.umido; chao.umido = lambda x, y, t=0.: np.full(np.broadcast(x, y).shape, float(umido))
    palco.ajusta(cena, 640, 360, 96); palco.camera(cena, 'cor'); palco.luz(cena, float(A.get('lado', 70))); areia.monta(cena, 'media', coisas=False, provisao=False); chao.umido = guarda
    cena.render.image_settings.file_format = 'OPEN_EXR'; cena.render.image_settings.color_depth = '32'
    for nome in ('graos', 'malha'):
        for o in bpy.data.objects:
            if o.name.startswith('graos_'): o.hide_render = nome == 'malha'
        if nome == 'malha': me = bpy.data.objects['chao'].data; areia.atributo(me, 'perto', np.zeros(len(me.vertices))); me.update()
        arq = f'{S}/cor_{nome}_{umido}.exr'; cena.render.filepath = arq; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(arq); p = np.empty(640 * 360 * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(360, 640, 4)[40:320, 40:600, :3]
        MEDIDO[nome, umido] = p.mean((0, 1)); l = p @ np.array([.2126, .7152, .0722]); print('COR', nome, 'umido', umido, 'media', np.round(p.mean((0, 1)), 4), 'vermelho/azul', round(float(p[..., 0].mean() / p[..., 2].mean()), 3), 'contraste', round(float(l.std() / l.mean()), 3), flush=True)
        os.remove(arq)
    if umido: continue
    # o mesmo lugar com um cartão cinza de 18% deitado: quanto a areia reflete de verdade nesta luz
    from nos import Nos, material, fecha, malha, objeto
    m, n = material('cartao18'); fecha(n, n('ShaderNodeBsdfDiffuse', (.18, .18, .18))); x0, y0 = palco.LENTES['cor'][0][:2]; z = float(chao.altura(x0, y0)) + .0045; lado = lambda a, b, c, d: malha('cartao', [(x0 + a, y0 + b, z), (x0 + c, y0 + b, z), (x0 + c, y0 + d, z), (x0 + a, y0 + d, z)], [(0, 1, 2, 3)], [m]); cartao = objeto('cartao', lado(-.3, -.3, .3, .3))
    arq = f'{S}/cor_cartao.exr'; cena.render.filepath = arq; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(arq); p = np.empty(640 * 360 * 4, np.float32); im.pixels.foreach_get(p); MEDIDO['cartao'] = p.reshape(360, 640, 4)[40:320, 40:600, :3].mean((0, 1)); os.remove(arq)
    for o in bpy.data.objects:
        if o.name.startswith('graos_'): o.hide_render = False
    for nome in ('graos', 'malha'): print('REFLETE', nome, 'seca ao sol, linear:', np.round(.18 * MEDIDO[nome, 0] / MEDIDO['cartao'], 4), flush=True)
    areia.atributo(me, 'perto', np.ones(len(me.vertices))); me.update(); cartao.data = lado(-.042, -.012, -.014, .016); cena.render.image_settings.file_format = 'JPEG'; cena.render.resolution_x, cena.render.resolution_y = 1280, 720; cena.render.filepath = f'{S}/areia_e_cartao.jpg'; bpy.ops.render.render(write_still=True)
for u in (0, 1): print('PERTO / LONGE com umido', u, np.round(MEDIDO['graos', u] / MEDIDO['malha', u], 3), flush=True)
print('MOLHADO / SECO graos', np.round(MEDIDO['graos', 1] / MEDIDO['graos', 0], 3), 'malha', np.round(MEDIDO['malha', 1] / MEDIDO['malha', 0], 3), flush=True)
