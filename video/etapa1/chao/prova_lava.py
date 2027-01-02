"""Mostra as pedras em três camadas de cor (foto, saia de areia, pronta) e sob a luz da cena, sem areia em volta. Uso: prova_lava.py"""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, palco, coisas, areia, graos

S = os.environ['SAIDA']; bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; chao.usa('A'); palco.ajusta(cena, 800, 450, 16); palco.camera(cena, 'aberta'); palco.luz(cena, 70); [areia.tinta_grao(k) for k in graos.NOMES]; coisas.monta(); m = bpy.data.materials['basalto_lava']; a = m.node_tree; fim = next(n for n in a.nodes if n.type == 'BSDF_PRINCIPLED'); saida = next(n for n in a.nodes if n.type == 'OUTPUT_MATERIAL')
for o in bpy.data.objects:
    if o.name.startswith('rocha'): v = np.empty(len(o.data.vertices), np.float32); o.data.attributes['pe'].data.foreach_get('value', v); print('PE', o.name, v.min().round(4), np.median(v).round(4), v.max().round(4), flush=True)
foto = next(n for n in a.nodes if n.type == 'TEX_IMAGE'); print('FOTO', foto.image.name, tuple(foto.image.size), foto.image.colorspace_settings.name, 'media', round(coisas._media(foto.image), 4), flush=True)
def mostra(nome, tomada):
    e = a.nodes.new('ShaderNodeEmission'); a.links.new(tomada, e.inputs[0]); a.links.new(e.outputs[0], saida.inputs[0]); cena.render.filepath = f'{S}/{nome}.png'; bpy.ops.render.render(write_still=True)
cor = fim.inputs['Base Color'].links[0].from_node; antes = cor.inputs[6].links[0].from_node
cena.render.filepath = f'{S}/luz.png'; bpy.ops.render.render(write_still=True)
mostra('cor', cor.outputs[2]); mostra('saia', antes.inputs[0].links[0].from_socket); mostra('foto', foto.outputs[0]); mostra('base', antes.inputs[6].links[0].from_socket)
