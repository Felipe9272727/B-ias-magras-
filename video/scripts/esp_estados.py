# estados do corpo, facho da deusa, sinal de conversão, multidão e vulcão (reunião 7). Carregado pelo esp_filme antes dos planos.
LUZ_DE = {'chatgpt': (.26, 1, .72), 'gemini': (.34, .58, 1), 'claude': (1, .62, .28)}
def _peso(e, q): _, a, b, f = e; return f * vai(q, a, a + 45) * (1 - vai(q, b, b + 60)) if a > 1 else f * (1 - vai(q, b, b + 60))
def estado(z, qual, a=1, b=10 ** 9, forte=1.):
    """muda o corpo e a cor do bicho entre os quadros a e b. qual: doente (curvado, tremendo, cor apagada) | caido (no chão, sem força) | velho (curvo, lento, desbotado) | medo (encolhido, tremendo, sem perder cor) | fome (cabeça baixa, magro de cor). Pode chamar mais de uma vez no mesmo bicho"""
    if not hasattr(z, 'estados'): z.estados = []; _pinta_estado(z)
    z.estados.append((qual, a, b, forte))
    if getattr(z, 'E', None) and 'doente' in z.E.ac and qual in ('doente', 'caido', 'fome') and 'pinca_E_mao' in z.arm.pose.bones: d = z.E.ac['doente'].frame_range; z.faz('doente', int(a), .5, max(1, (min(b, D + 60) - a) * .5 / (d[1] - d[0])), 30)
    return z
APAGA = {'doente': .62, 'caido': .80, 'velho': .55, 'medo': .0, 'fome': .38}
def _pinta_estado(z):
    V = []
    for c in (z.b.mal if z in Octo.todos else z.mal):
        if c.name.startswith(('pena', 'garra')): continue
        c.data = c.data.copy()
        for i, mt in enumerate(c.data.materials):
            if not mt: continue
            mt = mt.copy(); c.data.materials[i] = mt; nt = mt.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if not b: continue
            v = no(nt, 'ShaderNodeValue'); v.outputs[0].default_value = 0; h = no(nt, 'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .34; h.inputs['Value'].default_value = .86; co = cor_de(nt, b)
            if isinstance(co, tuple): h.inputs['Color'].default_value = (*co, 1)
            else: nt.links.new(co, h.inputs['Color'])
            nt.links.new(mistura(nt, v.outputs[0], co, mistura(nt, .30, h.outputs['Color'], (.40, .41, .36))), b.inputs['Base Color']); V.append(v.outputs[0])
    def f(q):
        k = min(1, max([0] + [APAGA[e[0]] * _peso(e, q) for e in z.estados]))
        for v in V: v.default_value = k
    cada(f)
def _estados(z, q):
    """roda no fim da camada de vida: soma a postura"""
    if not getattr(z, 'estados', None): return
    W = {}
    for e in z.estados: W[e[0]] = max(W.get(e[0], 0), _peso(e, q))
    g = lambda *n: sum(W.get(k, 0) * v for k, v in n); t = q / FPS; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); tr = g(('doente', .8), ('caido', .4), ('velho', .35), ('medo', 1.1)) * (.6 + .4 * ondas(t * 1.7, z.fas))
    if z.tipo == 'pinguim':
        for o, v in (('tronco', g(('doente', 13), ('velho', 10), ('medo', -5), ('fome', 8))), ('pescoco_1', g(('doente', 15), ('velho', 17), ('medo', 9), ('fome', 12), ('caido', -14))), ('pescoco_2', g(('doente', 15), ('velho', -3), ('medo', 7), ('fome', 12), ('caido', -10))), ('cabeca', g(('doente', 12), ('velho', -12), ('medo', -9), ('fome', 14), ('caido', 6)))): _gira(z, o, X, v)
        _gira(z, 'cabeca', Y, g(('doente', 9), ('caido', 20))); _gira(z, 'peito', Z, 1.3 * tr * math.sin(q * .97 + z.fas)); _gira(z, 'cabeca', X, 1.1 * tr * math.sin(q * 1.11 + z.fas))
        c = W.get('caido', 0)
        if c: z.eixo.rotation_euler.x = z.eixo.rotation_euler.x + 1.28 * c; z.eixo.location.z += .11 * z.esc * c
    elif z.tipo == 'caranguejo':
        c = W.get('caido', 0); b = g(('doente', 1), ('fome', .5), ('medo', .6), ('velho', .4)); z.eixo.location.z -= .035 * z.esc * min(1, b) ; _gira(z, 'corpo', Z, 1.0 * tr * math.sin(q * 1.13 + z.fas)); _gira(z, 'corpo', X, 5 * b)
        if c: z.eixo.rotation_mode = 'XYZ'; z.eixo.rotation_euler.y += gr(27) * c; z.eixo.location.z += .045 * z.esc * c
    else: b = g(('doente', 1), ('velho', .6), ('medo', .5), ('caido', 1.3), ('fome', .5)); _gira(z, 'Bone003_01', X, 20 * b); _gira(z, 'Bone003_01', Y, 7 * b + 1.2 * tr * math.sin(q * .9))
def _onde_z(al, q):
    if isinstance(al, tuple): return Vector((al[0], al[1], alt(al[0], al[1]))), .5
    x, y, g, *h = al.onde(q); return Vector((x, y, h[0] if h else alt(x, y))), al.esc * (.42 if al in Bicho.todos and 'cabeca' in al.arm.pose.bones else .58)
def facho(cor, alvo, a=1, b=10 ** 9, forte=1., raio=None):
    """a deusa presente: coluna de luz estreita que desce só sobre quem ela escolheu e o acompanha; o resto fica na cor natural. Acende em a, sobe e some em b. cor: chatgpt | gemini | claude"""
    c = LUZ_DE.get(cor, cor); H = 5.2; neve = GEO.get('onde') == 'escarpa'; forte *= 1.9 if neve else 1.25;   # na neve branca a luz precisa ser mais forte e mais saturada
    c = tuple(max(0, v - .35 * (sum(c) / 3)) for v in c) if neve else c; L = bpy.data.lights.new('facho', 'SPOT'); o = bpy.data.objects.new('facho', L); sc.collection.objects.link(o); L.color = c; L.spot_blend = .55; L.shadow_soft_size = .16; o.rotation_euler = (0, 0, 0); r = raio or _onde_z(alvo, max(1, int(a)))[1] * 1.45; L.spot_size = 2 * math.atan(r / H) * 1.35; n, K = 40, 12
    M, nt, bs = material('facho'); sa = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); em = no(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (*c, 1); tr = no(nt, 'ShaderNodeBsdfTransparent'); mx = no(nt, 'ShaderNodeMixShader'); lw = no(nt, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; uv = no(nt, 'ShaderNodeTexCoord'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['Generated'], z.inputs[0]); v = no(nt, 'ShaderNodeValue'); v.outputs[0].default_value = 0
    bo = conta(nt, 'POWER', conta(nt, 'SUBTRACT', 1, lw.outputs['Facing']), 4.5); al_ = conta(nt, 'MULTIPLY', faixa_(nt, z.outputs['Z'], 1.0, .45), faixa_(nt, z.outputs['Z'], -.02, .10)); nt.links.new(conta(nt, 'MULTIPLY', conta(nt, 'MULTIPLY', bo, al_), conta(nt, 'MULTIPLY', v.outputs[0], .15)), mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], sa.inputs['Surface']); nt['nevoa'] = 1
    R_ = r * 1.35; V = [(R_ * (1 - .55 * k / K) * math.cos(6.2832 * i / n), R_ * (1 - .55 * k / K) * math.sin(6.2832 * i / n), H * k / K) for k in range(K + 1) for i in range(n)]; cn = malha_('facho', V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K) for i in range(n)], M); cn.visible_shadow = False; cn.visible_diffuse = cn.visible_glossy = False
    def f(q):
        p = sum((_onde_z(alvo, max(1, q + d))[0] for d in (-12, 0, 12)), Vector()) / 3; w = (vai(q, a, a + 50) if a > 1 else 1) * (1 - vai(q, b, b + 55)); w *= 1 + .05 * math.sin(q * .06); sobe = 3.2 * vai(q, b, b + 70); o.location = p + Vector((0, 0, H)); cn.location = p + Vector((0, 0, sobe - .02)); L.energy = 620 * forte * w; v.outputs[0].default_value = forte * w * max(.18, min(1, ((cam.location - p).length - 1.2) / 6)); cn.hide_render = w < .01
    cada(f); return o
def faixa_de(z, a=1):
    """a marca de quem passou a seguir o pinguim: uma volta de fibra dourada no pescoço (pinguim) ou na pinça grande (caranguejo), aparece no quadro a"""
    M = liso('fibra', (.34, .17, .02), (.62, .38, .07), .62, 60, 0, 0); n, m = 40, 10; car = 'pinca_E_mao' in z.arm.pose.bones; R, r = ((.064, .012) if car else (.092, .018)); V = []
    for i in range(n):
        u = 6.2832 * i / n
        for j in range(m): w = 6.2832 * j / m; k = 1 + .10 * math.sin(9 * u + j); V.append(((R + r * k * math.cos(w)) * math.cos(u), r * 1.9 * k * math.sin(w) + .004 * math.sin(5 * u), (R + r * k * math.cos(w)) * math.sin(u)))
    o = malha_('fibra', V, [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)], M); o.scale = (z.esc,) * 3; segura(z, o, 'pinca_E_mao' if car else 'pescoco_1', (0, .02, 0)); a > 1 and cada(lambda q: setattr(o, 'hide_render', q < a)); return o
def converte(z, de, para, q):
    """o sinal de conversão, sempre igual no filme todo: a luz antiga sobe e some, o bicho olha para cima, a luz nova desce e (se for para o Gemini) a faixa dourada aparece"""
    q = int(q); facho(de, z, 1, q - 10); facho(para, z, q + 45); z.sacode = getattr(z, 'sacode', []) + [q + 95]; z.susto = getattr(z, 'susto', []) + [q]; para == 'gemini' and z not in Octo.todos and faixa_de(z, q + 70); return z
_mt = [0]
def multidao(tipo, pontos, esc=1., anda=None, moldes=3, **kw):
    """muita gente barata: pontos = [(x, y, olhar em graus), ...]; poucos moldes animados, repetidos com tamanho e fase diferentes. anda = (dx, dy) que todos percorrem no plano. kw vai para o bicho (palido=.9, clara=True, faixa=True...)"""
    F_ = {'pinguim': pinguim, 'caranguejo': caranguejo, 'polvo': polvo}[tipo]; C = []; rd = random.Random(len(pontos))
    for i in range(min(moldes, len(pontos))):
        _mt[0] += 1; X = 300 + 6 * _mt[0]; PLUMA[0] = 'longe'; z = F_(X, 0, 0, esc, rota=[(1, X, 0, 0), (D, X + math.hypot(*anda), 0, 0)] if anda and tipo != 'caranguejo' else None, **kw); PLUMA[0] = 'perto'; z.vida = 1.; z.figurante = True; col = bpy.data.collections.new(f'molde{_mt[0]}'); col.instance_offset = (X, 0, alt(X, 0)); [col.objects.link(o) for o in [z.eixo, z.arm] + list(z.b.mal if z in Octo.todos else z.mal)]; C.append(col)
    for k, (x, y, g) in enumerate(pontos): o = bpy.data.objects.new('figura', None); o.instance_type = 'COLLECTION'; o.instance_collection = C[k % len(C)]; sc.collection.objects.link(o); e = rd.uniform(.82, 1.12); o.location = (x, y, alt(x, y)); o.rotation_euler = (0, 0, gr(g)); o.scale = (e, e, e)
def vulcao(erupta=None, az=64, longe=112, alto=27):
    """a montanha que aparece no horizonte desde o começo. erupta = quadro em que explode: clarão, fonte de lava e coluna de cinza que sobe e se espalha"""
    a = gr(az); cx, cy = longe * math.cos(a), longe * math.sin(a); n, K = 96, 40; V = []; frio = CLIMA.get('onde') == 'escarpa'
    for k in range(K + 1):
        u = k / K; r = 4.6 + 62 * (1 - u) ** 2.1 if k < K else 2.4
        for i in range(n): w = 6.2832 * i / n; rr = r * (1 + .22 * nz(math.cos(w) * 2, math.sin(w) * 2, 1, 3) + .10 * nz(math.cos(w) * 7, math.sin(w) * 7 + u * 2, 1, 6) + .07 * nz(math.cos(w) * 19 + u, math.sin(w) * 19, 1, 9) * (1 - .6 * u)); V.append((cx + rr * math.cos(w), cy + rr * math.sin(w), alto * u - 3 + 1.3 * nz(math.cos(w) * 5, math.sin(w) * 5 + u * 6, 1, 4) * math.sin(3.1416 * u) + (1.5 * nz(w * 3, 0, 1, 5) if k > K - 3 else 0) - (2.2 if k == K else 0)))
    M, nt, b = material('vulcao'); g = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], z.inputs[0]); nt.links.new(mistura(nt, faixa_(nt, conta(nt, 'ADD', z.outputs['Z'], conta(nt, 'MULTIPLY', ruido(nt, .25, 8, .2, .8), 9)), 21, 25) if CLIMA.get('nome') != 'cinza' and frio else 0, mistura(nt, ruido(nt, .18, 9, .3, .7), (.045, .040, .040), (.13, .10, .085)), (.74, .80, .88)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; c = CLIMA['nevoa'][0]; nevoa(M, tuple(v * .8 for v in c), 30, 260, .50); o = malha_('vulcao', V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K) for i in range(n)], M); o.visible_shadow = False
    if erupta is None: return
    C0 = Vector((cx, cy, alto - 4)); rd = random.Random(4); MC, nt, b = material('cinza_coluna'); nt.links.new(mistura(nt, ruido(nt, .5, 8, .3, .7), (.045, .038, .036), (.17, .14, .125)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1; g = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], z.inputs[0]); nt.links.new(mistura(nt, conta(nt, 'MULTIPLY', faixa_(nt, z.outputs['Z'], alto + 13, alto - 1), ruido(nt, .35, 8, .42, .66)), (0, 0, 0), (1, .17, .018)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .85; nevoa(MC, tuple(v * .8 for v in c), 30, 260, .34); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(0, 0, -900)); mo = bpy.context.object; me = mo.data
    for v in me.vertices: p = v.co.normalized(); v.co = p * (1 + .20 * nz(p.x * 2, p.y * 2 + p.z * 3, 1, 3) + .11 * nz(p.x * 5 + p.z * 4, p.y * 5, 1, 6) + .05 * nz(p.x * 11, p.y * 11 + p.z * 9, 1, 8))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(MC); mo.hide_render = True; B_ = []
    for i in range(90): o = bpy.data.objects.new('bola', me); sc.collection.objects.link(o); o.visible_shadow = False; B_.append((o, rd.uniform(0, 1), rd.uniform(0, 6.28), rd.uniform(.7, 1.3), rd.uniform(-1, 1)))
    ML = brasa('lava', (1, .22, .03), 9); lv = malha_('lava', [(cx + 2.6 * math.cos(w), cy + 2.6 * math.sin(w), alto - 2.8) for w in [6.2832 * i / 20 for i in range(20)]], [tuple(range(20))], ML)
    L = bpy.data.lights.new('clarao', 'POINT'); lo = bpy.data.objects.new('clarao', L); lo.location = C0 + Vector((0, 0, 9)) - Vector((cx, cy, 0)).normalized() * 9; L.color = (1, .36, .10); L.shadow_soft_size = 4; sc.collection.objects.link(lo)
    def f(q):
        t = (q - erupta) / FPS; L.energy = 0 if t < 0 else 15000 * (math.exp(-t * 1.1) * 2.6 + .45 * (1 + .25 * math.sin(q * .31) * math.sin(q * .17)))
        for o, s, w, e, j in B_:
            T = t - s * 5.5; o.hide_render = T < 0
            if T < 0: continue
            v = T * 11; h = 40 * (1 - math.exp(-v / 26)) + .9 * T; es = 1.9 + .36 * h * .55 + .7 * T; rr = (.5 + h * .10) + max(0, h - 20) * .75; o.location = C0 + Vector((rr * math.cos(w + .1 * T) * abs(j) ** .5 - .10 * h * .6, rr * math.sin(w + .1 * T) * abs(j) ** .5, 2 + h)); o.scale = (es * e,) * 3; o.rotation_euler = (w + T * .14 * j, T * .11, w)
    cada(f)
