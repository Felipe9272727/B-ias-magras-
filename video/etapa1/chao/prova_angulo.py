"""Malha pintada contra grãos de verdade, no mesmo lugar e na mesma luz, conforme a câmera e o sol. É daqui que sai areia.FASE.
Uso: prova_angulo.py -- [alto=20,30 graus da câmera] [lados=0,53,90,135 graus no chão entre sol e câmera] [fase=0|1] [foto=0|1]"""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, palco, areia
from nos import material, fecha, malha, objeto

os.environ['CHAO_SEM_REACAO'] = '1'; A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]); S = os.environ['SAIDA']; fase = float(A.get('fase', 0)); W, H = 480, 270


def mede(cena, nome):
    cena.render.image_settings.file_format = 'OPEN_EXR'; cena.render.image_settings.color_depth = '32'; cena.render.resolution_x, cena.render.resolution_y = W, H; cena.render.filepath = arq = f'{S}/m.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(arq); p = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); os.remove(arq); return p.reshape(H, W, 4)[30:240, 30:450, :3].mean((0, 1))


def foto(cena, nome): cena.render.image_settings.file_format = 'JPEG'; cena.render.filepath = f'{S}/{nome}.jpg'; bpy.ops.render.render(write_still=True)


for alto in [float(v) for v in A.get('alto', '20,30').split(',')]:
    palco.LENTES['cor'] = ((.300, .050, .0), .16, 0, alto, 60, 64); bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; chao.usa('A'); chao.umido = lambda x, y, t=0.: np.zeros(np.broadcast(x, y).shape)
    palco.ajusta(cena, W, H, 64); palco.camera(cena, 'cor'); palco.luz(cena, 70.); areia.monta(cena, 'media', coisas=False, provisao=False); me = bpy.data.objects['chao'].data; perto = np.empty(len(me.vertices), np.float32); me.attributes['perto'].data.foreach_get('value', perto); G = [o for o in bpy.data.objects if o.name.startswith('graos_')]
    m, n = material('cartao18'); fecha(n, n('ShaderNodeBsdfDiffuse', (.18, .18, .18))); x0, y0 = .300, .050; z = float(chao.altura(x0, y0)) + .0045; cartao = objeto('cartao', malha('cartao', [(x0 + a, y0 + b, z) for a, b in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))], [(0, 1, 2, 3)], [m]))
    for lado in [float(v) for v in A.get('lados', '0,53,90,135').split(',')]:
        bpy.data.objects.remove(bpy.data.objects['sol']); palco.luz(cena, lado); bpy.context.view_layer.update(); areia.liga_fase(cena, quanto=fase); sol = next(o for o in bpy.data.objects if o.type == 'LIGHT'); v = cena.camera.matrix_world.to_3x3().col[2].dot(sol.matrix_world.to_3x3().col[2]); r = {}
        for nome in ('graos', 'malha', 'cartao'):
            cartao.hide_render = nome != 'cartao'
            for o in G: o.hide_render = nome != 'graos'
            me.attributes['perto'].data.foreach_set('value', perto if nome == 'graos' else 0 * perto); me.update(); r[nome] = mede(cena, nome)
            if A.get('foto') == '1' and nome != 'cartao': foto(cena, f'a{alto:.0f}_d{lado:.0f}_{nome}')
        print('ANGULO alto %.0f lado %.0f cos %.3f fase %.0f' % (alto, lado, v, fase), 'graos', np.round(.18 * r['graos'] / r['cartao'], 4), 'malha', np.round(.18 * r['malha'] / r['cartao'], 4), 'graos/malha', np.round(r['graos'] / r['malha'], 3), flush=True)
