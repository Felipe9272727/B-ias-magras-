# camada de vida: soma movimento pequeno por cima das ações, em todo bicho, sem ninguém pedir. Roda depois de assenta() e antes dos objetos presos.
# Uso nos planos (tudo opcional): z.olhe = [(quadro, alvo), ...]  alvo = outro bicho, (x, y, z acima do chão) ou None (volta ao automático)
#   z.vida = 0..2 intensidade | z.frio = 0..1 treme | z.susto = [quadros] encolhe de repente e volta | z.sacode = [quadros] sacode a cabeça/penas
ondas = lambda t, s: (math.sin(t * 1.0 + s * 7.1) + .6 * math.sin(t * 1.73 + s * 3.3) + .4 * math.sin(t * 2.91 + s * 11.7)) / 2
_ease = lambda u: suave(u) + .10 * math.sin(math.pi * s01(u)) * (u > .55) * (1 - s01((u - .55) / .45)) if 0 < u < 1 else s01(u)
def _gira(s, osso, eixo, graus):
    """gira o osso num eixo do esqueleto (X = lado, Y = frente-trás, Z = alto), somando ao que a ação já fez"""
    if abs(graus) < .01: return
    b = s.arm.pose.bones[osso]; M = b.matrix.to_3x3().normalized(); ax = M.transposed() @ Vector(eixo); b.matrix_basis = b.matrix_basis @ Matrix.Rotation(gr(graus), 4, ax)
def _lugar(z, q):
    """onde está o bicho e a altura da cabeça"""
    x, y, g, *h = z.onde(q); return Vector((x, y, (h[0] if h else alt(x, y)) + z.esc * {'pinguim': .72, 'caranguejo': .30}.get(getattr(z, 'tipo', ''), .45))), g
def _todos(): return [(z, z) for z in Bicho.todos] + [(o, o) for o in Octo.todos]
def _plano_olhar(z):
    """agenda do olhar: olha quem se mexe ou está perto, segura, troca de alvo ou espia de lado. Sempre a mesma para o mesmo bicho"""
    r = random.Random(z.n * 31 + 5); L = []; q = 1 - r.randint(0, 60); outros = [o for o, _ in _todos() if o is not z]
    while q < D + 60:
        qq = max(1, min(D, q)); p, g = _lugar(z, qq); C = []
        for o in outros:
            a, _ = _lugar(o, qq); b, _ = _lugar(o, min(D, qq + 40)); d = (a - p).length; an = (math.atan2(a.y - p.y, a.x - p.x) - g + math.pi) % (2 * math.pi) - math.pi
            if d < 5 and abs(an) < 1.75: C.append((1 / (.4 + d) + 5 * min(.5, (b - a).length), o))
        u = r.random()
        if C and u < .72: C.sort(key=lambda c: -c[0]); al = C[min(len(C) - 1, int(r.random() ** 2.2 * 3))][1]
        else: al = ('livre', r.uniform(-42, 42), r.uniform(-14, 8))
        L.append((q, al)); q += r.randint(55, 150)
    return L
def _angulos(z, al, q, p, g):
    if isinstance(al, tuple) and al and al[0] == 'livre': return al[1], al[2]
    if isinstance(al, (tuple, list, Vector)): a = Vector((al[0], al[1], alt(al[0], al[1]) + (al[2] if len(al) > 2 else 0)))
    else: a, _ = _lugar(al, q)
    d = a - p; y = math.degrees((math.atan2(d.y, d.x) - g + math.pi) % (2 * math.pi) - math.pi); return max(-78, min(78, y)), max(-48, min(25, math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))))
def _olhar(z, q, atraso=0, dur=13):
    """(giro, altura) da cabeça em graus: rápido na ida, passa um tico do ponto e assenta, como ave"""
    q = q - atraso; A = z._ag; i = max([0] + [k for k in range(len(A)) if A[k][0] <= q]); p, g = _lugar(z, max(1, q)); b = _angulos(z, A[i][1], max(1, q), p, g)
    if not i: return b
    a = _angulos(z, A[i - 1][1], max(1, q), p, g); dd = dur + .16 * abs(b[0] - a[0]); k = _ease((q - A[i][0]) / dd); return mix(a[0], b[0], k), mix(a[1], b[1], k)
def _prepara(z, n, tipo):
    z.n, z.tipo = n, tipo; z.vida = getattr(z, 'vida', 1.); z.frio = getattr(z, 'frio', 1. if CLIMA['nome'] == 'nevasca' else .25 if CLIMA['neve'] and tipo == 'caranguejo' else 0)
    r = random.Random(n * 17 + 3); z.ritmo = r.uniform(.85, 1.18); z.fas = r.uniform(0, 6.28)
    z.tiques = []; q = r.randint(20, 160)
    while q < D: z.tiques.append((q, r.randint(0, 7), r.random())); q += r.randint(45, 170) if tipo == 'caranguejo' else r.randint(150, 420)
def _pulso(q, a, n):  u = (q - a) / n; return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0
def _susto(z, q):
    """encolhe em 7 quadros, segura, volta em 70"""
    return max([0] + [vai(q, a, a + 7) * (1 - vai(q, a + 26, a + 96)) for a in getattr(z, 'susto', ())])
def _anda(z, q): a, b = z.onde(q)[:2], z.onde(q + 4)[:2]; return s01(math.hypot(a[0] - b[0], a[1] - b[1]) / 4 * FPS / (.25 * z.esc))
def vida_pinguim(z, q):
    t = q / FPS * z.ritmo; k = z.vida; an = _anda(z, q); pa = 1 - .75 * an; su = _susto(z, q); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    PB = z.arm.pose.bones; lz = PB['pe.L'].matrix.translation - PB['pe.R'].matrix.translation; ro = 8.5 * math.tanh(-lz.z / .022) * (1 if lz.x > 0 else -1) * an; _gira(z, 'tronco', Y, ro); _gira(z, 'pescoco_2', Y, -.7 * ro); _gira(z, 'asa_1.L', Y, .5 * ro); _gira(z, 'asa_1.R', Y, .5 * ro)   # no passo o corpo cai para o pé que apoia
    re = math.sin(t * 2.3 + z.fas); pe = z.arm.pose.bones['peito']; pe.matrix_basis = pe.matrix_basis @ Matrix.Diagonal((1 + .020 * re * k, 1, 1 + .030 * re * k, 1)); _gira(z, 'peito', X, -.9 * re * k)
    w = math.tanh(2.2 * ondas(t * .55, z.fas)); _gira(z, 'tronco', Y, 4.2 * w * k * pa); _gira(z, 'pescoco_1', Y, -3.0 * w * k * pa)   # peso de um pé para o outro; o pescoço compensa
    _gira(z, 'tronco', X, (1.6 * ondas(t * .8, z.fas + 2) * pa + 7 * su + (4 if CLIMA['nome'] == 'nevasca' else 0)) * k)
    gi, al = _olhar(z, q); g2, _ = _olhar(z, q, 9, 34); f = (1 - .45 * an) * min(1, k); _gira(z, 'tronco', Z, .13 * g2 * f)
    for o, a, b in (('pescoco_1', .14, .22), ('pescoco_2', .20, .24), ('pescoco_3', .22, .22), ('cabeca', .31, .30)): _gira(z, o, Z, a * gi * f); _gira(z, o, X, (-b * al * f + 5 * su) * 1)
    _gira(z, 'cabeca', Y, 7 * ondas(t * .7, z.fas + 5) * k * pa * (1 - su))   # inclina a cabeça de lado, curioso
    vz = (ondas((t + .05) * 1.3, z.fas + 1) - ondas(t * 1.3, z.fas + 1)) * 8; ab = {s: z._abre if hasattr(z, '_abre') else 0 for s in 'LR'}
    for sg, l in ((1, 'L'), (-1, 'R')): m = (2.6 * ondas(t * 1.1, z.fas + sg) + 1.6 * re + 12 * su + 3 * w * sg) * k * (1 - ab[l]); _gira(z, 'asa_1.' + l, Y, -m * (1 if z.arm.data.bones['asa_1.' + l].head_local.x > 0 else -1)); _gira(z, 'asa_2.' + l, Y, -.6 * (m + vz) * (1 if z.arm.data.bones['asa_1.' + l].head_local.x > 0 else -1))
    for a, c, v in z.tiques:
        if c % 3 == 0: _gira(z, 'rabo', Z, 16 * _pulso(q, a, 42) * math.sin((q - a) * .75) * k)
        elif c % 3 == 1 and not an: s = _pulso(q, a, 34) * math.sin((q - a) * .62) * k; _gira(z, 'cabeca', Z, 13 * s); _gira(z, 'pescoco_2', Z, 5 * s)
    for a in getattr(z, 'sacode', ()): s = _pulso(q, a, 48) * math.sin((q - a) * .68); _gira(z, 'cabeca', Z, 20 * s); _gira(z, 'pescoco_2', Z, 8 * s); _gira(z, 'tronco', Z, -4 * s)
    if z.frio: tr = z.frio * k * (.55 + .45 * ondas(t * 1.9, z.fas)) ; _gira(z, 'peito', Z, 1.1 * tr * math.sin(q * .93 + z.fas)); _gira(z, 'cabeca', X, .9 * tr * math.sin(q * 1.07 + z.fas))
PATAS = [f'pata_{l}_{i}' for i in (1, 2, 3, 4) for l in 'ED']
def vida_caranguejo(z, q):
    t = q / FPS * z.ritmo; k = z.vida; an = _anda(z, q); pa = 1 - .8 * an; su = _susto(z, q); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    b = z.arm.pose.bones['corpo']; _gira(z, 'corpo', X, (1.3 * ondas(t * 1.2, z.fas) + 5 * su) * k); _gira(z, 'corpo', Y, 1.1 * ondas(t * .9, z.fas + 3) * k)
    for sg, l, m in ((1, 'E', 1.), (-1, 'D', .8)):   # as pinças nunca param: sobem, testam o ar, abrem e fecham
        u = ondas(t * .9, z.fas + sg * 2); _gira(z, f'pinca_{l}_braco', X, (4.5 * u * pa - 10 * su) * m * k); _gira(z, f'pinca_{l}_antebraco', Z, 5 * ondas(t * 1.15, z.fas + 4 + sg) * m * k * pa); _gira(z, f'pinca_{l}_mao', Y, 4 * ondas(t * 1.4, z.fas + 6 + sg) * m * k)
    for a, c, v in z.tiques:
        if c < 5 and an < .2: o = PATAS[(c + z.n) % 8]; h = _pulso(q, a, 20); _gira(z, o + '_coxa', Y, (15 if '_E_' in o else -15) * h * k * z._lado); _gira(z, o + '_canela', Y, (-9 if '_E_' in o else 9) * h * k * z._lado)   # levanta uma pata e repõe
        else: l = 'ED'[c % 2]; h = _pulso(q, a, 24) + .8 * _pulso(q, a + 20, 20); _gira(z, f'pinca_{l}_dedo', X, 16 * h * k)
    if z.frio: tr = z.frio * k; _gira(z, 'corpo', Z, .8 * tr * math.sin(q * 1.13 + z.fas)); [_gira(z, f'pinca_{l}_braco', Z, 1.3 * tr * math.sin(q * 1.31 + i)) for i, l in enumerate('ED')]
def vida_polvo(o, q):
    t = q / FPS * o.ritmo; k = o.vida; su = _susto(o, q); re = math.sin(t * 2.0 + o.fas) + .25 * math.sin(t * 4.0 + 2 * o.fas); PB = o.arm.pose.bones
    for n, a in (('Bone004_02', .055), ('Bone005_03', .050)): b = PB[n]; e = 1 + a * re * k - .05 * su; b.matrix_basis = b.matrix_basis @ Matrix.Diagonal((1 + (e - 1) * .3, e, e, 1))   # o manto enche e esvazia
    _gira(o, 'Bone003_01', (1, 0, 0), (3.5 * ondas(t * .6, o.fas) - 9 * su) * k); _gira(o, 'Bone003_01', (0, 1, 0), 3.0 * ondas(t * .5, o.fas + 3) * k)
def _zera(*_):
    """antes de cada quadro: osso volta ao neutro, senão o que a camada soma iria acumulando nos canais que a ação não anima"""
    if CONGELA[0]: return   # o render dispara este aviso de novo; a pose já está pronta
    for z in Bicho.todos + Octo.todos:
        for b in z.arm.pose.bones: b.matrix_basis.identity()
def prepara_vida():
    bpy.app.handlers.frame_change_pre.append(_zera)
    for n, z in enumerate(Bicho.todos):
        tipo = 'pinguim' if 'cabeca' in z.arm.pose.bones else 'caranguejo'; _prepara(z, n, tipo)
        if tipo == 'caranguejo': z._lado = 1 if z.arm.data.bones['pata_E_2_coxa'].head_local.x > 0 else -1
        for b in z.arm.pose.bones: b.rotation_mode = 'QUATERNION'
    for n, o in enumerate(Octo.todos): _prepara(o, 40 + n, 'polvo')
    for z in Bicho.todos:
        z._ag = _plano_olhar(z)
        for a, al in sorted(getattr(z, 'olhe', ()), key=lambda v: v[0]):   # o que o plano mandou olhar vale até a próxima ordem
            fim = min([v[0] for v in z.olhe if v[0] > a] + [10 ** 9]); z._ag = [v for v in z._ag if not a <= v[0] < fim] + ([(a, al)] if al is not None else []); z._ag.sort(key=lambda v: v[0])
def pegadas():
    """roda o plano uma vez sem render, acha onde cada pé pousou e deixa a marca no chão a partir daquele quadro"""
    if CLIMA['onde'] not in ('praia', 'escarpa'): return
    A = [z for z in Bicho.todos if any((Vector(z.onde(q)[:2]) - Vector(z.onde(1)[:2])).length > .12 for q in range(1, D + 1, 20))]; R = {}
    if not A: return
    PES = {z.n: (['pe.L', 'pe.R'] if z.tipo == 'pinguim' else [b.name for b in z.arm.data.bones if b.name.endswith('_ponta')]) for z in A}
    for q in range(1, D + 1, 3):
        sc.frame_set(q); assenta(q, alt)
        for z in A:
            if len(z.onde(q)) > 3 and z.onde(q)[3] > alt(*z.onde(q)[:2]) + .05: continue
            for n in PES[z.n]: b = z.arm.pose.bones[n]; p = z.arm.matrix_world @ (b.tail if z.tipo != 'pinguim' else b.head); R.setdefault((z.n, n), []).append((q, p.x, p.y, p.z - alt(p.x, p.y), z.onde(q)[2]))
    AN = ((0, .0012), (.55, .0012), (.80, .0045), (1., .0085), (1.25, .0045), (1.7, -.006)); V, F, T_ = [], [], []
    for z in A:
        peng = z.tipo == 'pinguim'; rx, ry, hh = ((.040, .058, 1.) if peng else (.011, .013, .55)); rx, ry, hh = rx * z.esc, ry * z.esc, hh * (1.35 if CLIMA['neve'] else .8)
        for n in PES[z.n]:
            L = R.get((z.n, n), []); 
            if not L: continue
            m = min(l[3] for l in L); ult = None; chao_ = False
            for a, b in zip(L, L[1:]):
                no_ = a[3] < m + .012 * z.esc and math.hypot(a[1] - b[1], a[2] - b[2]) < .012 * z.esc
                if no_ and not chao_ and (ult is None or math.hypot(a[1] - ult[0], a[2] - ult[1]) > .05 * z.esc):
                    ult = a[1:3]; k0 = len(V); g = a[4]; fx, fy = math.cos(g), math.sin(g); cx_, cy_ = (a[1] + fx * .035 * z.esc, a[2] + fy * .035 * z.esc) if peng else a[1:3]
                    for r, h in AN:
                        for s in range(14): w = 6.2832 * s / 14; u, v = ry * r * math.cos(w) * (1 + .10 * math.sin(3 * w + k0)), rx * r * math.sin(w); X, Y = cx_ + fx * u - fy * v, cy_ + fy * u + fx * v; V.append((X, Y, alt(X, Y) + .002 + h * hh)); T_.append(a[0])
                    F += [(k0 + i * 14 + s, k0 + i * 14 + (s + 1) % 14, k0 + (i + 1) * 14 + (s + 1) % 14, k0 + (i + 1) * 14 + s) for i in range(len(AN) - 1) for s in range(14)]
                chao_ = no_
    if not V: return
    o = malha_('pegadas', V, F, bpy.data.materials['chao'] if 'chao' in bpy.data.materials else bpy.data.objects['chao'].data.materials[0]); C = np.array(V, np.float32); T_ = np.array(T_); Z0 = C[:, 2].copy(); print('PEGADAS', len(V) // 84, flush=True)
    def f(q): C[:, 2] = np.where(T_ <= q, Z0, Z0 - .05); o.data.vertices.foreach_set('co', C.ravel()); o.data.update()
    cada(f)
def vida(q):
    for z in Bicho.todos:
        if CLIMA['neve'] and len(z.onde(q)) < 4: z.eixo.location.z -= .014 if z.tipo == 'pinguim' else .008   # afunda um tico na neve
        if getattr(z, 'tombo', 0): z.eixo.rotation_mode = 'XYZ'; z.eixo.rotation_euler = (z.eixo.rotation_euler.x, gr(z.tombo), z.eixo.rotation_euler.z); z.eixo.location.z += .10 * z.esc * abs(math.sin(gr(z.tombo)))
        elif hasattr(z, 'tombo'): z.eixo.rotation_euler.y = 0
    bpy.context.view_layer.update()
    for z in Bicho.todos: (vida_pinguim if z.tipo == 'pinguim' else vida_caranguejo)(z, q)
    for o in Octo.todos: vida_polvo(o, q)
    for z in Bicho.todos + Octo.todos: _estados(z, q)
    bpy.context.view_layer.update()
