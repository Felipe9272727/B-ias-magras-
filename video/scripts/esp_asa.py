"""Asa de voo do pinguim: penas modeladas uma a uma (rêmiges com raque e vexilo, coberteiras em fileiras dos dois lados) sobre um braço maciço que nasce dentro do ombro.
Troca penas(s, n, comp) e asas(s, k, sobe) da base, com as mesmas chamadas. Carregar logo depois do esp_pena.py. poe_asa, garra e segura continuam as do filme.
A asa é desenhada já aberta e levada de volta à pose de descanso pela conta inversa dos ossos; 'recolhe' e 'leque' são as chaves que a fecham (dirigidas por asas); 'fechada' fica só para o código antigo mexer sem efeito."""
ASA_U1, ASA_U2 = .265, .515           # cotovelo e ponta da mão com a asa aberta (altura do corpo = 1)
ASA_SOBE, ASA_DOBRA = (-.38, .88), math.radians(24)   # limites: batida do braço (rad) e dobra do punho
ASA_CORDA = .40                       # a nadadeira escaneada afina para caber dentro das coberteiras
_abre_cob = lambda k: _sm((k - .20) / .05); _abre_pena = lambda k: _sm((k - .25) / .37); _abre_gola = lambda k: _sm((k - .26) / .24)   # primeiro as coberteiras cobrem a nadadeira, depois o leque sai
_sm = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))
def _asa_medidas(E):
    """ossos, comprimentos e miolo da nadadeira de cada lado, uma vez por espécie"""
    if hasattr(E, '_asa'): return E._asa
    o = max((m for m in E.mal if m.vertex_groups.get('asa_1.L') and not m.name.startswith('pluma')), key=lambda m: len(m.data.vertices)); bo = E.arm.data.bones; R = {}; ng = {g.index: g.name for g in o.vertex_groups}; PV = {}
    for v in o.data.vertices:
        for g in v.groups:
            if g.weight > .5 and ng[g.group].startswith('asa_'): PV.setdefault(ng[g.group], []).append(v.co.copy())
    for la in 'LR':
        b1, b2 = bo['asa_1.' + la], bo['asa_2.' + la]; p1, p2 = b1.head_local.copy(), b2.head_local.copy(); t1 = (p2 - p1).normalized(); mao = PV['asa_2.' + la]; lim = sorted(mao, key=lambda v: (v - p2).dot(t1))[-max(8, len(mao) // 50):]; fim = sum(lim, Vector()) / len(lim); t2 = (fim - p2).normalized(); L2 = max((v - p2).dot(t2) for v in mao); sg = 1 if p1.x > 0 else -1
        F = []
        for t in (t1, t2): c = Vector((0, 1, 0)); c = (c - t * c.dot(t)).normalized(); F.append((t, c, t.cross(c)))
        L1 = (p2 - p1).length; B = [[] for _ in range(9)]
        for nome, p, f, a0, L in (('asa_1.' + la, p1, F[0], 0, L1), ('asa_2.' + la, p2, F[1], .5, L2)):
            for v in PV[nome]: d = v - p; B[int(max(0, min(8, 8 * (a0 + .5 * d.dot(f[0]) / L) + .5)))].append((d.dot(f[1]), d.dot(f[2])))
        M = []
        for b in B:
            if len(b) < 6: M.append(None); continue
            c_, n_ = sorted(x[0] for x in b), sorted(x[1] for x in b); k = len(b) // 20; M.append(((c_[k] + c_[-1 - k]) / 2, (n_[k] + n_[-1 - k]) / 2, (c_[-1 - k] - c_[k]) / 2))
        ok = [i for i, m in enumerate(M) if m]; M = [M[min(ok, key=lambda j: abs(j - i))] for i in range(9)]
        R[la] = dict(p1=p1, p2=p2, L1=L1, L2=L2, F=F, sg=sg, miolo=M, pai=b1.parent.name, recua=Vector((-.010, .095, 0)) if la == 'L' else Vector((.010, -.060, 0)))
        print('ASA', la, 'braco', round(L1, 3), 'mao', round(L2, 3), 'osso x linha', [round(math.degrees(b.matrix_local.to_3x3().col[1].angle(t)), 1) for b, t in ((b1, t1), (b2, t2))], 'miolo', [tuple(round(x, 3) for x in m) for m in M[::2]], flush=True)
    E._asa = R; return R
def _asa_pose(m, k, sobe, veste_=True):
    """deformação do braço e da mão (no espaço de descanso do peito) com a asa aberta em k. Nunca dobra ao contrário, nunca cruza o peito. Devolve [(matriz, origem, t, c, n)] dos dois ossos"""
    sg = m['sg']; f = max(ASA_SOBE[0], min(ASA_SOBE[1], sobe * mix(1, 1.3, _sm((k - .6) / .3)))); T = []
    for i, (fi, rec) in enumerate(((f, .06), (f * 1.18 - .03, .17))):
        t0, c0, n0 = m['F'][i]; t1 = Vector((sg * math.cos(fi), math.sin(fi), -rec)).normalized(); c1 = Vector((0, 0, -1)); c1 = (c1 - t1 * c1.dot(t1)).normalized(); R = Matrix((t1, c1, t1.cross(c1))).transposed() @ Matrix((t0, c0, n0)); t = Matrix.Identity(3).to_quaternion().slerp(R.to_quaternion(), k) @ t0
        t.y = max(t.y, -.34); t.x = sg * max(sg * t.x, .15 + .25 * min(1, k * 2)); T.append(t.normalized())   # nem para a frente do peito, nem para dentro do corpo
    a = T[0].angle(T[1]); T[1] = T[0].slerp(T[1], ASA_DOBRA / a) if a > ASA_DOBRA else T[1]
    tau = _sm((k - .30) / .55); S = []; q = m['p1'] + m['recua'] * min(1, k * 1.7)
    for i, t in enumerate(T):
        t0, c0, n0 = m['F'][i]; cb = Vector((sg * .20 * min(1, k * 4), 1, 0)); cd = Vector((0, 0, -1)); c = (cb - t * cb.dot(t)).normalized() * (1 - tau) + (cd - t * cd.dot(t)) * tau; c = (c - t * c.dot(t)).normalized(); n = t.cross(c); F0 = Matrix((t0, c0, n0)).transposed()
        e = mix(1, (ASA_U1 / m['L1'], (ASA_U2 - ASA_U1) / m['L2'])[i], k) if veste_ else mix(1, 1.45, k); w = mix(1, ASA_CORDA, _abre_cob(k)) if veste_ else mix(1, 1.2, k); A = Matrix((t, c, n)).transposed() @ Matrix.Diagonal((e, w, w)) @ F0.transposed(); p = m[('p1', 'p2')[i]]; S.append((Matrix.Translation(q) @ A.to_4x4() @ Matrix.Translation(-p), q.copy(), t, c, n)); q = q + A @ (m['p2'] - p)
    return S
def asas(s, k, sobe, *_):
    """abre as duas asas (k de 0 a 1) com a batida no ângulo sobe (rad, para as costas) e abre as penas junto"""
    PB, bo = s.arm.pose.bones, s.arm.data.bones; med = _asa_medidas(s.E); k = max(0., min(1., k)); ps = next((o for o in s.mal if o.name.startswith('penas')), None); bpy.context.view_layer.update()
    for la in 'LR':
        m = med[la]; pai = PB[m['pai']]; Mp = pai.matrix.copy(); D = Mp @ pai.bone.matrix_local.inverted(); L = _asa_pose(m, k, sobe, ps is not None)
        for n, (A, *_x) in zip(('asa_1.' + la, 'asa_2.' + la), L): r = bo[n]; M = D @ A @ r.matrix_local; PB[n].matrix_basis = (Mp @ r.parent.matrix_local.inverted() @ r.matrix_local).inverted() @ M; Mp = M
    if ps:
        if not getattr(s, '_asa_sua', 0): ps.data = ps.data.copy(); s._asa_sua = 1; s.penas = ps.data.shape_keys.key_blocks['fechada']   # quem abre a asa ganha malha própria; os outros dividem uma só
        K = ps.data.shape_keys.key_blocks; a = _abre_pena(k); b = _abre_cob(k); K['recolhe'].value = 1 - a; K['leque'].value = 4 * a * (1 - a); K['cobre'].value = 1 - b; K['gola'].value = 1 - _abre_gola(k)
        for c in s.mal:
            for md in c.modifiers:
                if md.name == 'sem_nadadeira': md.show_render = md.show_viewport = k >= .25
# ---------- malha
COR_ASA = {'remige': ((.0105, .0105, .0130), (.115, .110, .108)), 'costas': ((.0170, .0162, .0180), (.125, .118, .112)), 'baixo': ((.30, .30, .31), (.52, .52, .53)), 'baixo2': ((.085, .085, .092), (.26, .26, .265)), 'braco': ((.010, .010, .012), (.010, .010, .012))}
def _folha(L, wf, wt, nl, tip=2.4, arco=.10, cai=.06, varre=0., raque=.0011, r=None):
    """uma pena no plano: devolve (ao longo, de lado, altura, u, v) em grade nl+1 x 7 (ou x 3 nas pequenas). wf = vexilo da frente (estreito), wt = de trás"""
    G = []; X = (-1, -.52, -.07, 0, .07, .52, 1) if nl > 6 else (-1, 0, 1); W = wf + wt
    for j in range(nl + 1):
        v = j / nl; v = 1 - (1 - v) ** 1.5 if nl > 6 else 1 - (1 - v) ** 1.25; g = (.30 + .70 * min(1, v / .16) ** .7) * max(0, 1 - max(0, (v - .62) / .38) ** tip) ** .5; g = max(g, (.34 if tip > 2.5 else .15) if nl > 6 else .46); rec = max(0, v - .55) ** 2 * (.34 if nl > 6 else .62)
        for x in X:
            b = x * (wf if x > 0 else wt) * g; d = 0
            if r and nl > 6 and abs(x) == 1 and .25 < v < .97: b *= r.uniform(.965, 1.015); d = r.uniform(-.003, .003) * L
            G.append((v * L + d - .10 * abs(b) * (x != 0) - rec * L * x * x * (.35 if nl > 6 else .8), b - varre * L * v * v, -cai * L * v * v - arco * b * b / W + (raque * (1 - v) + .0002 if x == 0 else 0), .5 + .5 * x, v))
    return np.array(G, np.float64), len(X)
def _asa_malha(E, filhote=False):
    med = _asa_medidas(E); rd = random.Random(11); V, K1, K2, K3, F, UV, C1, C2, J, W2, LA, K4, WP = [], [], [], [], [], [], [], [], [], [], [], [], []; nv = [0]; np3 = lambda v: np.array(v, np.float64)
    for la in 'LR':
        m = med[la]; P = _asa_pose(m, 1, 0); (A1, q1, t1, c1, n1), (A2, q2, t2, c2, n2) = P; dor = 1 if n1.y > 0 else -1; A1, A2 = np.array(A1), np.array(A2); q1, q2, t1, t2, c1, c2 = map(np3, (q1, q2, t1, t2, c1, c2)); n1, n2 = np3(n1) * dor, np3(n2) * dor; F0 = [[np3(x) for x in f] for f in m['F']]; p1, p2 = np3(m['p1']), np3(m['p2'])
        def eixo(u):
            """ponto do osso, três direções e peso da mão, com a asa aberta"""
            w = _sm((u - ASA_U1 + .07) / .14); t = t1 * (1 - w) + t2 * w; t /= np.linalg.norm(t); c = c1 * (1 - w) + c2 * w; c -= t * c.dot(t); c /= np.linalg.norm(c); n = n1 * (1 - w) + n2 * w; n -= t * n.dot(t) + c * n.dot(c); n /= np.linalg.norm(n); return (q1 + t1 * u if u < ASA_U1 else q2 + t2 * (u - ASA_U1)), t, c, n, w
        def volta(X, w): A = np.linalg.inv(A1 * (1 - w) + A2 * w); return X @ A[:3, :3].T + A[:3, 3]
        def dentro(u, v, w):
            """ponto na nadadeira em descanso: u da asa aberta, v e w em meia largura da nadadeira"""
            i = 0 if u < ASA_U1 else 1; x = u / ASA_U1 if i == 0 else (u - ASA_U1) / (ASA_U2 - ASA_U1); g = max(0, min(7.999, 4 * (i + x))); j = int(g); a, b = m['miolo'][j], m['miolo'][j + 1]; cc, nn, hc = [a[z] + (b[z] - a[z]) * (g - j) for z in range(3)]; hc *= max(.25, min(1, 1.15 - .55 * max(0, (i + x) - 1.45)))
            t, c, n = F0[i]; return (p1 if i == 0 else p2) + t * (x * (m['L1'] if i == 0 else m['L2'])) + c * (cc + v * hc) + n * (nn + w * dor * .010)
        def solta(X, Xm, Xf, Xc, faces, uv, cor, w, j, Xg=None, preso=None):
            """guarda a peça. X aberta; Xm leque a meio; Xf recolhida; Xc = peça do braço (fecha pela chave 'cobre')"""
            b = volta(X, w); pr = np.zeros(len(b), bool) if preso is None else preso; b[pr] = np.asarray(X)[pr]; V.append(b); z = b * 0; K4.append(Xg - b if Xg is not None else z); WP.append(pr.astype(float))   # preso = fica no peito
            K1.append(Xf - b if Xf is not None else z); K2.append(volta(Xm, w) - (b + Xf) / 2 if Xm is not None else z); K3.append(Xc - b if Xc is not None else z)
            F.extend([tuple(a + nv[0] for a in f) for f in faces]); n = len(b); nv[0] += n; UV.append(uv); c, e = COR_ASA[cor]
            if filhote: c, e = [(.17 * .5 + x * .5, .130 * .5 + x * .5, .105 * .5 + x * .5) for x in [sum(c) / 3]][0], (.26, .21, .17)
            C1.append(np.tile([*c, 1.], (n, 1))); C2.append(np.tile([*e, 1.], (n, 1))); J.append(np.full(n, j)); W2.append(np.full(n, w)); LA.append(np.full(n, la))
        grade = lambda nl, nx: [(a * nx + b, a * nx + b + 1, (a + 1) * nx + b + 1, (a + 1) * nx + b) for a in range(nl) for b in range(nx - 1)]
        # braço: fuso maciço que começa dentro do corpo
        corda = lambda u: float(np.interp(u, [-.07, .0, .08, ASA_U1, .42, ASA_U2, .55], [.030, .044, .050, .045, .034, .018, .004])); gros = lambda u: float(np.interp(u, [-.07, .0, .08, ASA_U1, .42, ASA_U2, .55], [.014, .022, .024, .019, .014, .008, .002])); meio = lambda u: corda(u) * .55
        def casca(u, a): h = corda(u); return meio(u) - h * math.cos(a), gros(u) * math.sin(a) * (1 - .35 * max(0, -math.cos(a)))   # a = 0 na borda da frente, 90 graus em cima
        US = np.linspace(.0, .55, 18); N = 14; fundo = lambda a, r=1.: np3(m['p1']) * .32 + np.array([0, -.060, .470]) * .68 + np.array([0, .055 * math.sin(a), .062 * math.cos(a)]) * r   # a = volta do anel
        X0 = np.array([fundo(2 * math.pi * a / N) for a in range(N)]); solta(X0, None, None, None, [], np.tile([.25, .4], (N, 1)), 'braco', 0., 1., None, np.ones(N, bool))
        for i, u in enumerate(US[:-1]):
            X, Xc, ww = [], [], None
            for uu in (u, US[i + 1]):
                o, t, c, n, w = eixo(uu)
                for a in range(N): v, h = casca(uu, 2 * math.pi * a / N); X.append(o + c * v + n * h); Xc.append(dentro(min(uu, ASA_U2 * .97), -.72 * math.cos(2 * math.pi * a / N), .5 * math.sin(2 * math.pi * a / N)))
                ww = [w] if ww is None else ww + [w]
            # dois anéis com pesos próprios: guarda anel por anel para não quebrar no cotovelo
            X, Xc = np.array(X), np.array(Xc)
            if i == 0: solta(X[:N], None, None, Xc[:N], [(a - N, (a + 1) % N - N, (a + 1) % N, a) for a in range(N)], np.tile([.25, .4], (N, 1)), 'braco', ww[0], 1.)
            solta(X[N:], None, None, Xc[N:], [(a - N, (a + 1) % N - N, (a + 1) % N, a) for a in range(N)], np.tile([.25, .4], (N, 1)), 'braco', ww[1], 1.)
        # rêmiges: 3 terciárias, 11 secundárias, 10 primárias
        R = [(-.022 + .030 * i, -2 + 2 * i, (.20, .225, .245)[i], .030, .5, 0) for i in range(3)] + [(.066 + .0205 * i, 2 + 1.45 * i, .262 + .0016 * i, .029, .45, 0) for i in range(11)] + [(.295 + .0232 * i, 24 + 50 * (i / 9) ** 1.05, (.280, .292, .306, .321, .336, .350, .362, .370, .372, .358)[i], .0305 - .0009 * i, .40 - .018 * i, 1) for i in range(10)]
        for i, (u, th, L, la_, fr, pri) in enumerate(R):
            o, t, c, n, w = eixo(u); th = math.radians(th + rd.uniform(-1.2, 1.2)); L *= rd.uniform(.975, 1.02); W = la_ * 2; G, nx = _folha(L, W * fr, W * (1 - fr), 12, 3.0 if not pri else 1.9, .30, .055 if pri else .085, .05 + .02 * pri, .0016, rd); uv = G[:, 3:]
            def poe_(G, th, kl, kw, o=o, t=t, c=c, n=n): d = c * math.cos(th) + t * math.sin(th); l = t * math.cos(th) - c * math.sin(th); ro = math.radians(9); l2 = l * math.cos(ro) + n * math.sin(ro); n2_ = n * math.cos(ro) - l * math.sin(ro); return o + c * (meio(min(u, ASA_U2)) * .9) + np.outer(G[:, 0] * kl, d) + np.outer(G[:, 1] * kw, l2) + np.outer(G[:, 2], n2_)
            X = poe_(G, th, 1, 1); Xm = poe_(G, th + (math.radians(84) - th) * .55, .74, .9); ub = max(.02, u); res = max(.02, ASA_U2 * .96 - ub); lf = min(.75 * L, res); Xf = np.array([dentro(ub + g[0] / L * lf, .05 + .45 * g[1] / W + .25 * (1 - g[0] / L), .30 * (i / 12 - 1)) for g in G])
            solta(X, Xm, Xf, None, grade(12, nx), uv, 'remige', w, rd.uniform(.80, 1.25))
        # coberteiras: fileiras em volta do braço, de cima e de baixo; (ângulo, comprimento, meia largura, quantas, abre)
        for cima in (1, -1):
            for fi, (ang, L, hw, nq, abre) in enumerate(((3, .040, .0115, 36, 62), (24, .040, .0120, 35, 44), (48, .044, .0130, 33, 24), (74, .054, .0140, 31, 12), (100, .080, .0165, 28, 5), (128, .125, .0190, 25, 0))):
                if cima < 0 and fi == 0: continue
                for i in range(nq):
                    x = (i + .5 * (fi % 2) + rd.uniform(-.22, .22)) / nq; u = .002 + .528 * x; o, t, c, n, w = eixo(u); ar = math.radians(ang); v, h = casca(u, ar); v2, h2 = casca(u, ar + .05); tg = np.array([v2 - v, h2 - h]); tg /= np.linalg.norm(tg); d = c * tg[0] + n * tg[1] * cima; no_ = n * tg[0] * cima - c * tg[1]
                    th = math.radians(float(np.interp(u, [0, .28, .40, .53], [2, 11, 30, 56])) * max(0, 1 - abre / 90) + abre + rd.uniform(-6, 6)); z = float(np.interp(u, [-.05, .02, .30, .53], [.9, 1.05, 1., .72])); kL = L * z * rd.uniform(.84, 1.16); kw = hw * rd.uniform(.92, 1.1) * (1.1 if u < .1 else 1)
                    if fi == 5: d = d * .0 + c * .985 - n * cima * .10; no_ = n * cima * .985 + c * .10
                    if fi == 4: d = c * .975 - n * cima * .16; no_ = n * cima * .975 + c * .16
                    d = d / np.linalg.norm(d); l = t - d * t.dot(d); l /= np.linalg.norm(l); d, l = d * math.cos(th) + l * math.sin(th), l * math.cos(th) - d * math.sin(th); no_ = np.cross(d, l); no_ *= np.sign(no_.dot(n * cima) + 1e-6) if fi > 1 else np.sign(no_.dot(n * cima * h - c * max(0, meio(u) - v)) + 1e-9); G, nx = _folha(kL, kw, kw, 4, 2.2, .25, .05, 0, .0006); b = o + c * v + n * h * cima
                    lev = .0006 + .0012 * (i % 2) * .5; X = b + np.outer(G[:, 0], d) + np.outer(G[:, 1], l) + np.outer(G[:, 2] + lev + G[:, 0] * .035, no_)
                    Xc = np.array([dentro(max(.0, min(ASA_U2 * .96, u + g[1] * .5)), max(-.8, min(.75, -.75 * math.cos(ar) + .5 * g[0] / L * (.4 if fi < 4 else .7))), cima * (.45 * math.sin(ar) + .03)) for g in G])
                    solta(X, None, Xc if fi > 3 else None, None if fi > 3 else Xc, grade(4, nx), G[:, 3:], 'costas' if cima > 0 or fi < 2 else 'baixo2' if fi == 5 else 'baixo', w, rd.uniform(.72, 1.3))
        # gola do ombro: penas que saem de dentro do corpo e deitam sobre a raiz da asa
        for cima in (1, -1):
            for fi, u0 in enumerate((-.012, -.034, -.058)):
                for i in range(13):
                    ar = math.radians(4 + 11.5 * (i + .5 * (fi % 2)) + rd.uniform(-3, 3)); o, t, c, n, w = eixo(u0); inc = 1.22 + .10 * fi; v, h = casca(.03, ar); v, h = meio(.03) + (v - meio(.03)) * inc, h * inc; L = (.105 if cima > 0 else .088) * rd.uniform(.85, 1.15); v1, h1 = casca(u0 + L, ar); al = o + t * L + c * (v1 + .035 * math.sin(ar)) + n * (h1 + .005) * cima; b = o + c * v + n * h * cima; d = al - b; d /= np.linalg.norm(d); fora = c * (v - meio(.03)) + n * h * cima; l = np.cross(fora, d); l /= np.linalg.norm(l); no_ = np.cross(d, l); no_ *= np.sign(no_.dot(fora)); G, nx = _folha(L, .0165, .0165, 4, 2.2, .25, .05, 0, .0006); X = b + np.outer(G[:, 0], d) + np.outer(G[:, 1], l) + np.outer(G[:, 2] + .0015 * (i % 2), no_)
                    Xc = np.array([dentro(max(0., u0 + g[0]), -.6 * math.cos(ar), cima * .4 * math.sin(ar)) for g in G]); pr = G[:, 4] < .01; Xc[pr] = fundo(0, 0); solta(X, None, None, None, grade(4, nx), G[:, 3:], 'costas' if cima > 0 or i < 3 else 'baixo', w, rd.uniform(.75, 1.25), Xc, pr)
    V, K1, K2, K3, UV, C1, C2, J, W2, LA, K4, WP = [np.concatenate(x) for x in (V, K1, K2, K3, UV, C1, C2, J, W2, LA, K4, WP)]; me = bpy.data.meshes.new('penas'); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV[li].astype(np.float32).ravel())
    for nome, c in (('corpena', C1), ('corborda', C2)): me.attributes.new(nome, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.astype(np.float32).ravel())
    me.attributes.new('jeito', 'FLOAT', 'POINT').data.foreach_set('value', J.astype(np.float32)); me.materials.append(_mat_asa()); o = bpy.data.objects.new('penas_molde', me)
    for la in 'LR':
        for g, w in (('asa_1.', (1 - W2) * (1 - WP)), ('asa_2.', W2 * (1 - WP)), ('peito', WP)):
            vg = o.vertex_groups.get('peito') if g == 'peito' and 'peito' in o.vertex_groups else o.vertex_groups.new(name=g if g == 'peito' else g + la); q = np.round(w * 40).astype(int) * (LA == la)
            for v in np.unique(q):
                if v > 0: vg.add(np.nonzero(q == v)[0].tolist(), float(v) / 40, 'REPLACE')
    o.shape_key_add(name='aberta')
    for nome, k in (('fechada', V * 0), ('recolhe', K1), ('leque', K2), ('cobre', K3), ('gola', K4)): b = o.shape_key_add(name=nome); b.data.foreach_set('co', (V + k).astype(np.float32).ravel())
    print('ASA malha', len(V), 'vertices', len(F), 'faces', flush=True); return o
def _mat_asa():
    """preto de pena com barbas finas saindo da raque, borda clara gasta e raque lustrosa"""
    if 'pena_asa' in bpy.data.materials: return bpy.data.materials['pena_asa']
    M, nt, b = material('pena_asa'); at = lambda n: no(nt, 'ShaderNodeAttribute', attribute_name=n); c, e, j = at('corpena'), at('corborda'), at('jeito'); uv = no(nt, 'ShaderNodeUVMap'); uv.uv_map = 'UVMap'; x = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], x.inputs[0]); U = conta(nt, 'MULTIPLY', conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', x.outputs['X'], .5)), 2); Y = x.outputs['Y']
    gasta = conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', ruido(nt, 120, 4, .25, .75, 'Object'), .5), .16); bo_ = conta(nt, 'MAXIMUM', faixa_(nt, conta(nt, 'ADD', U, gasta), .84, .99), faixa_(nt, conta(nt, 'ADD', Y, conta(nt, 'MULTIPLY', gasta, .5)), .945, .995))
    fio = conta(nt, 'SINE', conta(nt, 'ADD', conta(nt, 'MULTIPLY', Y, 420), conta(nt, 'MULTIPLY', U, -60))); barba = conta(nt, 'ADD', conta(nt, 'MULTIPLY', fio, .13), 1); tom = conta(nt, 'MULTIPLY', barba, j.outputs['Fac']); t3 = no(nt, 'ShaderNodeCombineXYZ'); [nt.links.new(tom, t3.inputs[q]) for q in range(3)]; cor = mistura(nt, 1, mistura(nt, conta(nt, 'MULTIPLY', bo_, .75), c.outputs['Color'], e.outputs['Color']), t3.outputs[0], 'MULTIPLY'); ra = conta(nt, 'MULTIPLY', faixa_(nt, U, .075, .035), faixa_(nt, Y, .97, .80)); nt.links.new(mistura(nt, conta(nt, 'MULTIPLY', ra, .8), cor, (.040, .034, .030)), b.inputs['Base Color'])
    nt.links.new(conta(nt, 'SUBTRACT', .62, conta(nt, 'MULTIPLY', ra, .28)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .28; b.inputs['Sheen Weight'].default_value = .05; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .0012; nt.links.new(fio, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return M
def _asa_mascara(E):
    """marca a nadadeira escaneada em cada malha da espécie; com a asa aberta ela some (senão a pele estica do corpo até a mão) e o braço modelado fica no lugar"""
    for o in E.mal + [p for p in E.pluma.values() if p not in E.mal]:
        ng = {g.index for g in o.vertex_groups if g.name.startswith('asa_')}
        if not ng or o.name.startswith('olhos'): continue
        passo = 5 if o.name.startswith('pluma') else 1; VT = o.data.vertices; I = []; muda = {}; pt = o.vertex_groups['peito']
        for i in range(0, len(VT), passo):
            w = sum(g.weight for g in VT[i].groups if g.group in ng)
            if w <= 0: continue
            w2 = max(0., min(1., (w - .35) / .40))   # a axila para de puxar a pele do corpo junto com a asa
            if w2 > .05: I.append(i)
            if w2 < w:
                for j in range(passo):
                    for g in VT[i + j].groups:
                        if g.group in ng: g.weight *= w2 / w
                muda.setdefault(round(w - w2, 2), []).extend(range(i, i + passo))
        for d, L in muda.items(): pt.add(L, d, 'ADD')
        vg = o.vertex_groups.new(name='nadadeira'); vg.add([i + j for i in I for j in range(passo)], 1, 'REPLACE')
        md = o.modifiers.new('sem_nadadeira', 'MASK'); md.vertex_group = 'nadadeira'; md.invert_vertex_group = True; md.show_render = md.show_viewport = False
_empluma_sem_asa = empluma
def empluma(E): _empluma_sem_asa(E); _asa_mascara(E)
def penas(s, n=13, comp=.27):
    """asa de voo presa aos ossos. Todos os bichos dividem uma malha só até abrirem a asa"""
    E = s.E; fi = s.esc < .8; G = E.__dict__.setdefault('_asa_molde', {})
    if fi not in G: G[fi] = _asa_malha(E, fi)
    o = G[fi].copy(); o.name = 'penas'; sc.collection.objects.link(o); o.parent = s.arm; md = o.modifiers.new('a', 'ARMATURE'); md.object = s.arm; s.penas = o.data.shape_keys.key_blocks['fechada']; s.mal.append(o); return o
