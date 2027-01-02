"""cornea.py: a superfície do olho. Lisa, escura, com facetas bem de leve, reflexo nítido do céu e a mancha escura que parece olhar para a câmera."""
import bpy, math

def material(nome='rosto_cornea', escuro=.0):
    """parâmetros por objeto (propriedades): kr_olho_tom 0..1 (1 = quase preto)"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    def no(t, **k):
        x = N.new('ShaderNode' + t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def liga(a, b): L.new(a, b)
    def conta(op, *v, prende=False):
        x = no('Math', operation=op, use_clamp=prende)
        for i, y in enumerate(v):
            if isinstance(y, bpy.types.NodeSocket): liga(y, x.inputs[i])
            else: x.inputs[i].default_value = y
        return x.outputs[0]
    def vet(op, *v, s=None):
        x = no('VectorMath', operation=op)
        for i, y in enumerate(v):
            if isinstance(y, bpy.types.NodeSocket): liga(y, x.inputs[i])
            else: x.inputs[i].default_value = y
        if s is not None: x.inputs['Scale'].default_value = s
        return x.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH') else 'Vector']
    def faixa(v, a, b, c=0., d=1.):
        x = no('MapRange', interpolation_type='SMOOTHSTEP'); liga(v, x.inputs['Value']); [setattr(x.inputs[k], 'default_value', q) for k, q in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d))]; return x.outputs['Result']
    def mistura(f, a, b):
        x = no('Mix', data_type='RGBA')
        for i, y in ((0, f), (6, a), (7, b)):
            if isinstance(y, bpy.types.NodeSocket): liga(y, x.inputs[i])
            else: x.inputs[i].default_value = (*y, 1) if hasattr(y, '__len__') else y
        return x.outputs[2]
    uv = no('UVMap').outputs[0]; g = no('NewGeometry')
    # ---------- facetas: rede de seis lados, 0,062 mm de ponto a ponto
    p = 1 / .062; s = vet('SCALE', uv, s=p); q = math.sqrt(3)
    def centro(desl):
        a = vet('SUBTRACT', s, desl); x = vet('DIVIDE', a, (1, q, 1)); r = vet('FLOOR', vet('ADD', x, (.5, .5, 0))); return vet('ADD', vet('MULTIPLY', r, (1, q, 1)), desl)
    c1, c2 = centro((0, 0, 0)), centro((.5, q / 2, 0)); d1, d2 = vet('LENGTH', vet('SUBTRACT', s, c1)), vet('LENGTH', vet('SUBTRACT', s, c2)); d = conta('MINIMUM', d1, d2); dd = conta('ABSOLUTE', conta('SUBTRACT', d1, d2)); lente_ = conta('SUBTRACT', .25, conta('MULTIPLY', d, d))
    cam = no('CameraData').outputs['View Distance']; perto = faixa(cam, .10, .55, 1., 0.)
    bp = no('Bump'); bp.inputs['Distance'].default_value = .0000055; liga(lente_, bp.inputs['Height']); liga(perto, bp.inputs['Strength'])
    # ---------- cor por dentro: preto profundo, com nuvem quase apagada
    so = no('ObjectInfo').outputs['Random']; cx = no('CombineXYZ'); liga(conta('MULTIPLY', so, 37.), cx.inputs[0]); liga(conta('MULTIPLY', so, 91.), cx.inputs[1]); uvs = vet('ADD', uv, cx.outputs[0])   # cada olho com a sua nuvem e o seu tom
    no1 = no('TexNoise'); no1.inputs['Scale'].default_value = .9; no1.inputs['Detail'].default_value = 5; no1.inputs['Roughness'].default_value = .62; liga(uvs, no1.inputs['Vector']); nu = no1.outputs[0]; no2 = no('TexNoise'); no2.inputs['Scale'].default_value = 7.; no2.inputs['Detail'].default_value = 3; liga(uvs, no2.inputs['Vector']); cor = mistura(faixa(nu, .35, .68), (.0030, .0027, .0023), (.0105, .0088, .0064)); cor = mistura(conta('MULTIPLY', faixa(no2.outputs[0], .5, .72), .5), cor, (.016, .0130, .0090))
    cor = mistura(conta('MULTIPLY', so, .42), cor, (.0022, .0018, .0014))
    # mancha que olha para a câmera: a faceta que aponta para quem olha engole a luz; em volta, pontos menores e mais fracos
    nc = vet('DOT_PRODUCT', g.outputs['True Normal'] if False else g.outputs['Normal'], g.outputs['Incoming']); pup = conta('ADD', nc, conta('MULTIPLY', conta('SUBTRACT', no2.outputs[0], .5), .012)); centro_ = faixa(pup, .9865, .9935); halo = conta('MULTIPLY', faixa(pup, .90, .985), .45); cor = mistura(halo, cor, (.0022, .0020, .0016)); cor = mistura(centro_, cor, (.0005, .0004, .0004))
    # beira clara fina e anel escuro antes dela
    at = no('Attribute', attribute_name='beira').outputs['Fac']; cor = mistura(faixa(at, .55, .12), cor, (.014, .010, .007)); cor = mistura(conta('MULTIPLY', faixa(at, .10, -.06), .8), cor, (.11, .060, .028))
    # as facetas separam um pouco a cor
    cor = mistura(conta('MULTIPLY', conta('MULTIPLY', faixa(dd, .10, .0), perto), .35), cor, (.0012, .0010, .0009))
    b = no('BsdfPrincipled'); I = b.inputs; liga(cor, I['Base Color']); I['Roughness'].default_value = .30; I['IOR'].default_value = 1.5; I['Specular IOR Level'].default_value = .10; liga(bp.outputs[0], I['Normal']); I['Coat Weight'].default_value = 1.; I['Coat Roughness'].default_value = .018; I['Coat IOR'].default_value = 1.42; bc = no('Bump'); bc.inputs['Distance'].default_value = .0000012; liga(lente_, bc.inputs['Height']); liga(perto, bc.inputs['Strength']); liga(bc.outputs[0], I['Coat Normal']); I['Subsurface Weight'].default_value = 0.
    o = no('OutputMaterial'); liga(b.outputs[0], o.inputs[0]); return M
