"""Material do Blender escrito como conta normal: a * b + c, m.passo(0, 1, x), m.mistura(s1, s2, f)."""
import bpy


class V:
    """saida de um no; aceita conta com numero ou com outra saida"""
    def __init__(v, m, s): v.m, v.s = m, s
    def __add__(a, b): return a.m.f('ADD', a, b)
    def __sub__(a, b): return a.m.f('SUBTRACT', a, b)
    def __rsub__(a, b): return a.m.f('SUBTRACT', b, a)
    def __mul__(a, b): return a.m.f('MULTIPLY', a, b)
    def __truediv__(a, b): return a.m.f('DIVIDE', a, b)
    def __rtruediv__(a, b): return a.m.f('DIVIDE', b, a)
    def __pow__(a, b): return a.m.f('POWER', a, b)
    def __neg__(a): return a.m.f('MULTIPLY', a, -1.)
    __radd__ = __add__; __rmul__ = __mul__


class Mat:
    def __init__(m, nome): m.mat = bpy.data.materials.new(nome); m.mat.use_nodes = True; m.nt = m.mat.node_tree; m.nt.nodes.clear(); m.guarda = {}
    @classmethod
    def de(c, mat): m = c.__new__(c); m.mat, m.nt, m.guarda = mat, mat.node_tree, {}; return m              # continua um material que ja existe
    def usa(m, g, **k):
        """poe um Grupo no material; devolve as saidas pelo nome"""
        n = m.no('Group'); n.node_tree = g.nt; [m.poe(n.inputs[a], v) for a, v in k.items()]; return {o.name: V(m, o) for o in n.outputs}
    def longe(m):
        """metros da camera ate aqui"""
        if '#cam' not in m.guarda: m.guarda['#cam'] = m.no('CameraData')
        return V(m, m.guarda['#cam'].outputs['View Distance'])
    def valor(m, v=0.): n = m.no('Value'); n.outputs[0].default_value = v; return V(m, n.outputs[0])
    def no(m, tipo, **k):
        n = m.nt.nodes.new('ShaderNode' + tipo)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def poe(m, s, v):
        if v is None: return
        if isinstance(v, V): m.nt.links.new(v.s, s)
        elif isinstance(v, (tuple, list)): s.default_value = tuple(v) + (1.,) if s.type == 'RGBA' and len(v) == 3 else tuple(v)
        elif s.type == 'RGBA': s.default_value = (v, v, v, 1)
        elif s.type == 'VECTOR': s.default_value = (v, v, v)
        else: s.default_value = v
    def f(m, op, *x):
        n = m.no('Math', operation=op)
        for i, a in enumerate(x): m.poe(n.inputs[i], a)
        return V(m, n.outputs[0])
    def corta(m, x, a=0., b=1.): n = m.no('Clamp'); m.poe(n.inputs[0], x); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return V(m, n.outputs[0])
    def passo(m, a, b, x):
        n = m.no('MapRange', interpolation_type='SMOOTHSTEP'); m.poe(n.inputs[0], x); m.poe(n.inputs[1], a); m.poe(n.inputs[2], b); return V(m, n.outputs[0])
    def reta(m, a, b, x, c=0., d=1.):
        n = m.no('MapRange', clamp=True); m.poe(n.inputs[0], x); m.poe(n.inputs[1], a); m.poe(n.inputs[2], b); m.poe(n.inputs[3], c); m.poe(n.inputs[4], d); return V(m, n.outputs[0])
    def vec(m, x, y, z=0.):
        n = m.no('CombineXYZ'); [m.poe(n.inputs[i], a) for i, a in enumerate((x, y, z))]; return V(m, n.outputs[0])
    def sep(m, v): n = m.no('SeparateXYZ'); m.poe(n.inputs[0], v); return [V(m, o) for o in n.outputs]
    def vm(m, op, *x):
        n = m.no('VectorMath', operation=op)
        for i, a in enumerate(x):
            if op == 'SCALE' and i == 1: m.poe(n.inputs['Scale'], a)
            else: m.poe(n.inputs[i], a)
        return V(m, n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector'])
    def vezes(m, c, k): return m.vm('SCALE', c, k) if not isinstance(k, (tuple, list)) else m.vm('MULTIPLY', c, k)
    def cor(m, a, b, f, modo='MIX'):
        n = m.no('Mix', data_type='RGBA', blend_type=modo); m.poe(n.inputs[0], f); m.poe(n.inputs[6], a); m.poe(n.inputs[7], b); return V(m, n.outputs[2])
    def num(m, a, b, f): n = m.no('Mix', data_type='FLOAT'); m.poe(n.inputs[0], f); m.poe(n.inputs[2], a); m.poe(n.inputs[3], b); return V(m, n.outputs[0])
    def attr(m, nome, saida='Fac'):
        if nome not in m.guarda: m.guarda[nome] = m.no('Attribute', attribute_name=nome, attribute_type='GEOMETRY')
        return V(m, m.guarda[nome].outputs[saida])
    def geo(m, saida='Position'):
        if '#geo' not in m.guarda: m.guarda['#geo'] = m.no('NewGeometry')
        return V(m, m.guarda['#geo'].outputs[saida])
    def uv(m): return V(m, m.no('TexCoord').outputs['UV'])
    def img(m, im, v, saida='Color', interp='Linear', ext='REPEAT'):
        n = m.no('TexImage', image=im, interpolation=interp, extension=ext); m.poe(n.inputs[0], v); return V(m, n.outputs[saida]) if saida else n
    def ruido(m, v, escala, det=2., rug=.5, saida='Fac'): n = m.no('TexNoise'); m.poe(n.inputs['Vector'], v); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rug; return V(m, n.outputs[saida])
    def rampa(m, x, pontos, modo='LINEAR'):
        n = m.no('ValToRGB'); r = n.color_ramp; r.interpolation = modo; m.poe(n.inputs[0], x)
        while len(r.elements) < len(pontos): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, pontos): e.position = p; e.color = tuple(c) + (1.,)
        return V(m, n.outputs[0])
    def relevo(m, h, dist, forca=1., normal=None): n = m.no('Bump'); m.poe(n.inputs['Height'], h); m.poe(n.inputs['Distance'], dist); m.poe(n.inputs['Strength'], forca); m.poe(n.inputs['Normal'], normal) if normal else None; return V(m, n.outputs[0])
    def mapa_normal(m, c, forca=1.): n = m.no('NormalMap'); m.poe(n.inputs['Color'], c); m.poe(n.inputs['Strength'], forca); return V(m, n.outputs[0])
    def _s(m, tipo, n=None, **e):
        x = m.no(tipo)
        for k, v in e.items(): m.poe(x.inputs[k.replace('_', ' ')], v)
        if n is not None: m.poe(x.inputs['Normal'], n)
        return V(m, x.outputs[0])
    def difuso(m, c, n=None, rug=0.): return m._s('BsdfDiffuse', n, Color=c, Roughness=rug)
    def passa_luz(m, c, n=None): return m._s('BsdfTranslucent', n, Color=c)
    def transp(m, c=(1, 1, 1)): return m._s('BsdfTransparent', Color=c)
    def brilho(m, c, rug, n=None): x = m.no('BsdfAnisotropic'); m.poe(x.inputs['Color'], c); m.poe(x.inputs['Roughness'], rug); m.poe(x.inputs['Normal'], n) if n else None; return V(m, x.outputs[0])
    def emite(m, c, k=1.): return m._s('Emission', Color=c, Strength=k)
    def solido(m, c, rug, n=None, **e): return m._s('BsdfPrincipled', n, Base_Color=c, Roughness=rug, **e)
    def mistura(m, a, b, f): x = m.no('MixShader'); m.poe(x.inputs[0], f); m.poe(x.inputs[1], a); m.poe(x.inputs[2], b); return V(m, x.outputs[0])
    def soma(m, a, b): x = m.no('AddShader'); m.poe(x.inputs[0], a); m.poe(x.inputs[1], b); return V(m, x.outputs[0])
    def fresnel(m, n=None, f0=.02, forca=5.):
        """reflexo da agua nos dois lados da pelicula (Schlick), sem o no do Blender, que inverte por dentro"""
        c = m.f('ABSOLUTE', m.vm('DOT_PRODUCT', n or m.geo('Normal'), m.geo('Incoming'))); return m.corta((1. - m.corta(c)) ** forca * (1. - f0) + f0)
    def sai(m, s): o = m.no('OutputMaterial'); m.poe(o.inputs[0], s); return m.mat


class Grupo(Mat):
    """conta unica usada por varios materiais: muda num lugar so. entra / sai = ((nome, tipo), ...) com tipo Float, Color, Vector ou Shader"""
    def __init__(m, nome, entra=(), sai=()):
        m.mat = None; m.guarda = {}; m.nt = bpy.data.node_groups.new(nome, 'ShaderNodeTree'); [m.nt.interface.new_socket(a, in_out=d, socket_type='NodeSocket' + t) for d, L in (('INPUT', entra), ('OUTPUT', sai)) for a, t in L]; m.ini = m.nt.nodes.new('NodeGroupInput'); m.fim = m.nt.nodes.new('NodeGroupOutput')
    def entra(m, nome): return V(m, m.ini.outputs[nome])
    def sai(m, **k): [m.poe(m.fim.inputs[a], v) for a, v in k.items()]; return m
