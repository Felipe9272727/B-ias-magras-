# câmera de diretor: enquadra pelo tamanho do bicho, acompanha quem anda, desvia de pedra e nunca corta a cabeça. Carregada pelo esp_filme.
ENQ = {'olhos': (.50, 100, 4.0), 'busto': (.82, 90, 4.0), 'inteiro': (1.55, 75, 4.5), 'aberto': (2.9, 50, 4.5), 'geral': (6.0, 32, 5.6)}
CENAS = []
def cena(a, b, alvo, enq='inteiro', lado=35, altura=None, lente=None, deriva=7, aproxima=.08, mundo=None, desloc=.10, f=None, gira=0):
    """tomada do quadro a ao b. alvo = bicho, lista de bichos ou ponto (x, y, z acima do chão, tamanho).
    enq: olhos | busto | inteiro | aberto | geral (em alturas do bicho; grupo abre sozinho até caber todo mundo).
    lado = graus em volta do 1º bicho: 0 de frente para a cara, 35 três quartos, 90 perfil, 180 por trás (ombro); negativo = outro lado. mundo = direção fixa em graus no lugar de lado (270 = câmera ao sul, mar/serra no fundo).
    altura = altura da câmera em alturas do bicho (padrão: olho; .12 = rente ao chão, heroico; 2.2 = de cima). deriva = graus que a câmera gira na tomada. aproxima = quanto chega perto. desloc = espaço para onde ele olha"""
    CENAS.append(dict(a=max(1, int(a)), b=int(b), L=list(alvo) if isinstance(alvo, list) else [alvo], enq=enq, lado=lado, altura=altura, lente=lente, deriva=deriva, aproxima=aproxima, mundo=mundo, desloc=desloc, f=f, gira=gira))
def _frente(z, q): return z.onde(q)[2] + (math.pi / 2 if z in Bicho.todos and 'corpo' in z.arm.pose.bones else 0)   # o caranguejo anda de lado: a cara fica a 90 graus do rumo
def _rosto(z):
    """ponto do rosto no mundo e altura total acima do chão, com a pose de agora"""
    if isinstance(z, tuple): return Vector((z[0], z[1], alt(z[0], z[1]) + z[2])), z[3]
    o = z.arm.matrix_world; PB = z.arm.pose.bones
    if z in Octo.todos: p = o @ PB['Bone005_03'].head; return p, max(.3 * z.esc, p.z - alt(p.x, p.y) + .16 * z.esc)
    if 'cabeca' in PB: p = o @ ((PB['cabeca'].head + PB['cabeca'].tail) / 2); return p, p.z - alt(p.x, p.y) + .10 * z.esc
    p = o @ PB['corpo'].head; return p, .60 * z.esc   # a largura manda: pinça a pinça
def _chao_de(z, q): return Vector(z[:2]) if isinstance(z, tuple) else sum((Vector(z.onde(max(1, q + d))[:2]) for d in (-24, -12, 0, 12, 24)), Vector((0, 0))) / 5
def _voo(z, q): v = None if isinstance(z, tuple) else z.onde(q); return max(0, v[3] - alt(v[0], v[1])) if v and len(v) > 3 else 0
def _centro(c, q): P = [_chao_de(z, q) for z in c['L']]; return (Vector((min(p.x for p in P), min(p.y for p in P))) + Vector((max(p.x for p in P), max(p.y for p in P)))) / 2
def _monta_tomada(c, q, az, dist):
    """(câmera, alvo) no quadro q"""
    u = s01((q - c['a']) / max(1, c['b'] - c['a'])); az = az + gr(c['deriva'] * (u - .5) + c['gira'] * suave(u)); d = dist * (1 - c['aproxima'] * (u - .5)); fh = c['fh'] * d / dist; C = _centro(c, q); base = sum(alt(*(C + Vector((k, j)))) for k, j in ((0, 0), (.3, 0), (-.3, 0), (0, .3), (0, -.3))) / 5 + min(_voo(z, q) for z in c['L'])
    di = Vector((math.cos(az), math.sin(az), 0)); r = Vector((-di.y, di.x, 0)); H = c['H']; zt = H + .13 * fh - fh / 2 if fh < 1.9 * H else H * .5 + .04 * fh; zt = max(zt, c['rosto'] - .12 * fh) if len(c['L']) == 1 and fh < 1.2 * H else zt
    al = Vector((C.x, C.y, base + zt)) + r * (c['vira'] * c['desloc'] * fh * 16 / 9); p = al + di * d; p.z = base + c['alt'] * H; p.z = max(p.z, alt(p.x, p.y) + .07 + .02 * d)
    return p, al
def _livre(p, al, c, dg):
    """0 = nada na frente; soma do que tapa"""
    ruim = 0; o_ = p.copy(); v = al - p; tot = v.length; v.normalize(); anda_ = 0; proprios = {m.name for z in c['L'] if not isinstance(z, tuple) for m in (z.b.mal if z in Octo.todos else z.mal)}
    for dx in (-.28, 0, .28):
        t = al + Vector((-v.y, v.x, 0)).normalized() * (c['fh'] * dx); w = (t - p); L = w.length; w.normalize(); k = 0; o_ = p.copy()
        for _ in range(12):
            ok, h, _n, _i, ob, _m = sc.ray_cast(dg, o_, w, distance=max(.01, L - .30 * c['H'] - k))
            if not ok: break
            k = (h - p).length + .004; o_ = p + w * k
            if not ob.hide_render and ob.name not in proprios and ob.data and ob.data.name != 'mar' and not ob.name.startswith(('flocos', 'pena', 'garra', 'facho', 'serra', 'vulcao', 'bola', 'orvalho')): ruim += 1 if dx else 2; break
    return ruim
def arma_camera():
    """resolve cada tomada: mede o bicho na pose, escolhe a distância e o lado sem nada na frente"""
    for n, c in enumerate(CENAS):
        fat, le, fs = ENQ[c['enq']]; le = c['lente'] or le; qs = (c['a'], (c['a'] + c['b']) // 2, max(c['a'], c['b'] - 2)); M = []
        for q in qs: sc.frame_set(q); quadro(q); M.append([_rosto(z) for z in c['L']])
        alvo = c['L'][0]; c['H'] = H = max(h for m in M for _, h in m); c['rosto'] = M[1][0][0].z - alt(M[1][0][0].x, M[1][0][0].y) - _voo(alvo, qs[1]); g = 0 if isinstance(alvo, tuple) else _frente(alvo, qs[1]); az0 = gr(c['mundo']) if c['mundo'] is not None else g + gr(c['lado']); c['alt'] = c['altura'] if c['altura'] is not None else (.80 if fat < 1.2 else .62); c['alt'] = c['altura'] if c['altura'] is not None else (.95 if not isinstance(alvo, tuple) and 'corpo' in (alvo.arm.pose.bones if hasattr(alvo, 'arm') else ()) else c['alt']); larg = 0
        for q in qs:
            P = [_chao_de(z, q) for z in c['L']]; r = Vector((-math.sin(az0), math.cos(az0))); X = [p.dot(r) for p in P]; larg = max(larg, max(X) - min(X) + (.9 * H if len(P) > 1 else 0))
        c['fh'] = max(fat * H, larg * 9 / 16 * 1.10); dist = c['fh'] * le / 20.25; best = None; dg = bpy.context.evaluated_depsgraph_get()
        for k in (0, 10, -10, 20, -20, 32, -32, 46, -46, 62, -62, 80, -80):
            az = az0 + gr(k); c['vira'] = 0 if isinstance(alvo, tuple) else max(-1, min(1, 1.6 * (math.cos(g) * -math.sin(az) + math.sin(g) * math.cos(az)))); ru = abs(k) / 100
            for q in (qs[0], qs[2]):
                p, al = _monta_tomada(c, q, az, dist); ru += _livre(p, al, c, dg) + (2 if topo(p.x, p.y) > p.z - .03 else 0) + (3 if p.z > alt(p.x, p.y) + 1.2 + c['alt'] * H * 1.6 else 0)
            if best is None or ru < best[0]: best = (ru, az, c['vira'], k)
            if ru < 1: break
        c['az'], c['vira'], c['dist'] = best[1], best[2], dist; c['fst'] = c['f'] or fs + (1.5 if len(c['L']) > 1 else 0); c['le'] = le
        print('TOMADA', c['a'], c['b'], c['enq'], 'H', round(H, 2), 'quadro', round(c['fh'], 2), 'dist', round(dist, 2), 'lente', le, 'desvio', best[3], 'tapado' if best[0] >= 1 else 'livre', round(best[0], 2), flush=True)
def camera_cena(q):
    L = [c for c in CENAS if 'az' in c]
    if not L: return False
    c = ([x for x in L if x['a'] <= q] or L[:1])[-1]; p, al = _monta_tomada(c, q, c['az'], c['dist']); t = q / FPS; k = c['fh'] * .0035; p = p + Vector((math.sin(t * .7), math.sin(t * .53 + 1), math.sin(t * .61 + 2))) * k; al = al + Vector((math.sin(t * 1.9) + .5 * math.sin(t * 4.3 + 1), 0, .7 * math.sin(t * 2.3 + 2) + .4 * math.sin(t * 5.1))) * k * .7
    _nevoa_longe(max(0, c['dist'] - 2.6)); olha(p, al, c['le'], al, c['fst']); return True
_nv = [None, 0]
def _nevoa_longe(d):
    """lente longa fica longe do bicho: o ar recua junto, para não lavar o quadro"""
    if abs(d - _nv[1]) < .05 and _nv[0]: return
    if not _nv[0]: _nv[0] = [(n, n.inputs['From Min'].default_value, n.inputs['From Max'].default_value) for m in bpy.data.materials if m.use_nodes and m.node_tree.get('nevoa') for n in m.node_tree.nodes if n.type == 'MAP_RANGE' and n.inputs['Value'].links and n.inputs['Value'].links[0].from_node.type == 'CAMERA']
    for n, a, b in _nv[0]: n.inputs['From Min'].default_value = a + d; n.inputs['From Max'].default_value = b + d
    _nv[1] = d
def horizonte(onde, clima, sem):
    """serra ao longe: neve na escarpa, morro seco no deserto, costa baixa do outro lado do mar"""
    if clima in ('nevasca', 'cinza', 'turvo', 'fundo', 'seca') or onde in ('fundo', 'baia'): return
    frio = onde == 'escarpa' or clima == 'neve'; rd = random.Random(sem); R0, R1, al_ = (26, 120, 30) if frio else (30, 120, 13); nA, nR = 420, 46; V = []; s0 = rd.uniform(0, 90)
    for j in range(nR + 1):
        v = j / nR; r = R0 + (R1 - R0) * v ** 1.5; env = suave(min(1, v / .45)) * (1 - .55 * suave(max(0, (v - .62) / .38)))
        for i in range(nA):
            a = 6.28318 * i / nA; x, y = r * math.cos(a), r * math.sin(a); cr = 1 - abs(nz(x + s0, y, .030, 2)); c2 = 1 - abs(nz(x - s0, y, .075, 5)); c3 = nz(x, y, .22, 8); mac = .55 + .45 * nz(math.cos(a) * 3 + s0, math.sin(a) * 3, .7, 4)
            h = al_ * env * mac * (.62 * cr ** 2.4 + .30 * c2 ** 2 * cr + .05 * c3); V.append((x, y, h - (3.2 if GEO.get('mar') else 1.6) * (1 - env)))
    F = [(j * nA + i, j * nA + (i + 1) % nA, (j + 1) * nA + (i + 1) % nA, (j + 1) * nA + i) for j in range(nR) for i in range(nA)]; M, nt, b = material('serra'); g = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], z.inputs[0]); u = conta(nt, 'ADD', z.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', ruido(nt, .35, 9, 0, 1), .5), .42))
    pedra_ = mistura(nt, ruido(nt, .22, 9, .3, .7), (.085, .090, .105), (.21, .20, .20)) if frio else mistura(nt, ruido(nt, .2, 9, .3, .7), (.20, .125, .075), (.40, .27, .165)); topo_ = (.78, .84, .92) if frio else (.44, .32, .20); nt.links.new(mistura(nt, faixa_(nt, u, .66, .84) if frio else faixa_(nt, u, .70, .96), pedra_, topo_), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .9; bp.inputs['Strength'].default_value = .8; nt.links.new(ruido(nt, .5, 10, .2, .8), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    cor = CLIMA['nevoa'][0]; nevoa(M, cor, 14, 135, .80 if frio else .74); o = malha_('serra', V, F, M); o.visible_shadow = False
