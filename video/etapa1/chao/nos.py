"""Atalhos do Blender usados pelo chão: nós de material em poucas linhas e malha direto de matriz."""
import bpy
import numpy as np


class Nos:
    """Nos(arvore)('ShaderNodeMath', a, b, operation='ADD') cria o nó, liga ou preenche as entradas em ordem e devolve a primeira saída.
    Entrada por nome: entra={'Scale': 5}. Para outra saída: de='Distance'."""
    def __init__(self, arvore): self.a = arvore

    def liga(self, valor, tomada):
        if isinstance(valor, bpy.types.NodeSocket): self.a.links.new(valor, tomada)
        elif valor is not None:
            if hasattr(tomada.default_value, '__len__') and not isinstance(valor, str):
                v = [valor] * len(tomada.default_value) if isinstance(valor, (int, float)) else list(valor)
                tomada.default_value = v + [1.0] * (len(tomada.default_value) - len(v))
            else: tomada.default_value = valor

    def no(self, tipo, *ordem, entra=None, **props):
        n = self.a.nodes.new(tipo)
        for k, v in props.items(): setattr(n, k, v)
        for v, s in zip(ordem, n.inputs): self.liga(v, s)
        for k, v in (entra or {}).items(): self.liga(v, n.inputs[k])
        return n

    def __call__(self, tipo, *ordem, de=0, **k): return self.no(tipo, *ordem, **k).outputs[de]

    def conta(self, op, a, b=None, c=None): return self('ShaderNodeMath', a, b, c, operation=op)
    def vezes(self, a, b): return self.conta('MULTIPLY', a, b)
    def soma(self, a, b): return self.conta('ADD', a, b)
    def vetor(self, op, a, b=None): return self('ShaderNodeVectorMath', a, b, operation=op)

    def faixa(self, v, de, ate, para0=0., para1=1., liso=True):
        return self('ShaderNodeMapRange', entra={'Value': v, 'From Min': de, 'From Max': ate, 'To Min': para0, 'To Max': para1}, interpolation_type='SMOOTHSTEP' if liso else 'LINEAR')

    def mistura(self, f, a, b, modo='MIX'):
        n = self.a.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = modo
        self.liga(f, n.inputs[0]); self.liga(a, n.inputs[6]); self.liga(b, n.inputs[7])
        return n.outputs[2]

    def rampa(self, v, paradas, modo='LINEAR'):
        n = self.a.nodes.new('ShaderNodeValToRGB'); e = n.color_ramp; e.interpolation = modo
        while len(e.elements) < len(paradas): e.elements.new(.5)
        for k, (p, c) in enumerate(sorted(paradas)): e.elements[k].position = p; e.elements[k].color = (*c, 1)
        self.liga(v, n.inputs[0]); return n.outputs[0]

    def ruido(self, vetor, escala, detalhe=3., aspero=.55):
        return self('ShaderNodeTexNoise', entra={'Vector': vetor, 'Scale': escala, 'Detail': detalhe, 'Roughness': aspero})

    def relevo(self, altura, distancia, forca=1., normal=None):
        return self('ShaderNodeBump', entra={'Height': altura, 'Distance': distancia, 'Strength': forca, 'Normal': normal})


def material(nome):
    m = bpy.data.materials.new(nome); m.use_nodes = True; m.node_tree.nodes.clear()
    return m, Nos(m.node_tree)


def fecha(n, sombreado): n.a.links.new(sombreado, n.a.nodes.new('ShaderNodeOutputMaterial').inputs[0])


def malha(nome, V, F, mats=(), liso=True):
    """malha de matrizes: V (n,3); F (m,k) com todas as faces de k lados"""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); k = F.shape[1]
    me = bpy.data.meshes.new(nome)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(F), liso))
    for m in mats: me.materials.append(m)
    return me


def atributo(me, nome, valores, tipo='FLOAT', onde='POINT'):
    a = me.attributes.get(nome) or me.attributes.new(nome, tipo, onde)
    a.data.foreach_set('vector' if tipo == 'FLOAT_VECTOR' else 'color' if tipo == 'FLOAT_COLOR' else 'value', np.asarray(valores, np.int32 if tipo == 'INT' else np.float32).ravel())


def objeto(nome, dado, colecao=None):
    o = bpy.data.objects.new(nome, dado); (colecao or bpy.context.scene.collection).objects.link(o); return o
