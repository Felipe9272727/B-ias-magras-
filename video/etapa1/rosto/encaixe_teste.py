"""encaixe_teste.py: testa krav.tira_rosto e a emenda do rosto com o corpo articulado nos três pesos. corpo em cinza, rosto em ocre, avesso em magenta. uso: -- <versão do rosto>"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from blend import *
sys.path.insert(0, PH)
import krav, encaixa, recorte
VER = sys.argv[sys.argv.index('--') + 1]; onde = lambda n: f'{SAIDA}/{n}' if os.path.exists(f'{SAIDA}/{n}') else f'{PH}/{n}'

def duas_caras(nome, cor):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .6; g = nt.nodes.new('ShaderNodeNewGeometry'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*cor, 1); x.inputs[7].default_value = (.5, .02, .35, 1); nt.links.new(g.outputs['Backfacing'], x.inputs[0]); nt.links.new(x.outputs[2], b.inputs['Base Color']); return m

for peso, labio in (('perto', .002), ('perto', 0.), ('medio', .002), ('multidao', .002)):
    bpy.ops.wm.read_factory_settings(use_empty=True); motor(12); estudio(); ob, esq = encaixa.bicho(f'{PH}/corpo_krav_{os.environ.get("CORPO", "v4")}.blend', f'{PH}/corpo_esqueleto_{os.environ.get("CORPO", "v4")}.json', onde(f'rosto_{VER}.blend'), onde('rosto_esqueleto.json'), peso, labio=labio); krav.posa(ob, krav.mundo(esq, {}, np.eye(4)), esq); bpy.context.view_layer.update(); c = ob['corpo']; co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); q, D = encaixa.emenda(ob); ok = np.isfinite(D)
    diz('ENCAIXE', peso, 'corpo faces', len(c.data.polygons), 'caixa', co.min(0).round(3).tolist(), co.max(0).round(3).tolist(), 'oculto', c.hide_render, 'na cena', c.name in bpy.context.scene.objects, '| beira', len(D), 'descoberto', round(float((D[ok] < -.05).mean() * 100), 1), '% longe', int((~ok).sum()), 'faixas mm', np.percentile(D[ok], [1, 10, 50, 90, 99]).round(2).tolist(), 'tri total', sum(len(o.data.polygons) for o in ob.values())); np.save(f'{SAIDA}/emenda_{peso}.npy', np.c_[q, D])
    qf, nada = encaixa.fresta(ob); diz('FRESTA', peso, 'pontos', len(nada), 'vazados', int(nada.sum()), round(float(nada.mean() * 100), 1), '%', recorte.no_arquivo(qf[nada])[:12].round(2).tolist() if nada.any() else '')
    a, b = duas_caras('corpo_', (.35, .35, .36)), duas_caras('rosto_', (.42, .30, .14))
    for n, o in ob.items(): o.data.materials.clear(); o.data.materials.append(b if n in json.load(open(onde('rosto_esqueleto.json')))['pecas'] else a)
    krav.posa(ob, krav.mundo(esq, {}, np.array(VIVO)), esq); bpy.context.view_layer.update()
    for nome, alvo, de, larg in (('E', (1.30, -.75, 1.20), (.95, -1, .45), 40), ('D', (-1.27, -.75, 1.20), (-.95, -1, .45), 40), ('T', (.017, -.8, 1.42), (.1, -.7, 1.2), 80), ('B', (.3, -.95, .10), (.2, -1, -.5), 60), ('F', (.017, -1.2, .8), (0, -1, 0), 92))[:5 if peso == 'perto' else 3]: foto(f'enc_{peso}{"" if labio else "_semlabio"}_{nome}', alvo, de, larg, (1100, 700), am=12)
