"""Movimento dos braços do polvo vindo de animação de verdade. Troca direta: exec depois do esp_polvo_pele e TODO Octo passa a usar esta pose (z.duro = True volta à antiga).
Fontes em especies3d/mocap: kraken.json (braços soltos, gesto), rosa.json (abrir e fechar do nado), os dois de artista, CC-BY; curvas.json (curvatura medida em vídeo real) enrola as pontas.
Chão: cada braço tem passo próprio. Enquanto apoia, a ventosa (60% do braço) e o terço final ficam parados no mundo e a parte de cima dobra; depois ele solta mole, vai à frente e deita de novo. Respeita braco()/z.extra, nada, grosso, alto e quadro fracionado.
Ajustes por bicho, todos opcionais: z.solto (quanto os braços livres se mexem, 1), z.ritmo (velocidade do movimento, 1), z.curioso (levantar braço parado, 1)."""
import json
_MC = os.path.join(globals().get('AQUI') or os.path.dirname(os.path.abspath(__file__)), '..', 'especies3d', 'mocap')
def _arq(n): return os.path.join(_MC, n)
# curvatura das pontas, do vídeo real; só trechos em que o rastreio foi conferido no olho: (braço do vídeo, quadro inicial, final, sentido)
CAPTA = {   # combinação com menos braço cruzando braço (planta simulada com as próprias curvas)
 'solto': [('arco_d', 185, 368, 1), ('miolo_d', 100, 325, -1), ('arco_d', 50, 230, 1), ('arco_e', 190, 395, -1), ('miolo_e', 80, 300, -1), ('miolo_e', 185, 395, 1), ('miolo_d', 100, 325, 1), ('arco_e', 100, 395, -1)]}
FASE = (0, .37, .74, .12, .55, .91, .28, .66); _cur = {}
def _alisa(A, sg, roda=False):
    d = np.arange(-int(3 * sg), int(3 * sg) + 1); w = np.exp(-.5 * (d / sg) ** 2); w /= w.sum(); n = len(A); i = np.arange(n)[:, None] + d; return np.einsum('j,ijk->ik', w, A[i % n if roda else np.clip(i, 0, n - 1)])
def _laco(tipo, k):
    """tabela periódica (30 por segundo) do braço k: [ângulo da base, 16 voltas acumuladas]. vidro: o fim se funde no começo; jato: vai e volta (recolhe e solta). Onde a curva pula de um quadro para o outro, o tempo estica: a forma é a do vídeo, sem tranco"""
    if (tipo, k) in _cur: return _cur[tipo, k]
    if 'arq' not in _cur: _cur['arq'] = json.load(open(_arq('curvas.json')))['trechos']
    n, a, b, sg = CAPTA[tipo][k]; d = _cur['arq']['jato' if tipo == 'jato' else 'vidro']['bracos'][n]; A = _alisa(np.concatenate([np.array(d['base'])[a:b, None], np.cumsum(np.array(d['curva'])[a:b], 1)], 1), 2 if tipo == 'jato' else 3.5)
    if tipo == 'jato': i = (len(A) - 1) * (1 - (.5 + .5 * np.cos(np.arange(84) / 84 * 2 * np.pi)) ** 1.5); j = np.minimum(i.astype(int), len(A) - 2); f = (i - j)[:, None]; L = A[j] * (1 - f) + A[j + 1] * f
    else: m = min(60, len(A) // 3); n_ = len(A) - m; w = np.arange(m) / m; w = (w * w * (3 - 2 * w))[:, None]; L = A[:n_].copy(); L[:m] = A[n_:] * (1 - w) + A[:m] * w
    t = np.concatenate([[0], np.cumsum(np.maximum(1, np.abs(np.roll(L, -1, 0) - L).max(1) / .075))]); N = int(round(t[-1])); X = np.linspace(0, t[-1], N, endpoint=False); V = np.concatenate([L, L[:1]]); L = _alisa(np.stack([np.interp(X, t, c) for c in V.T], 1), 2.5, True)
    L[:, 0] = .5 * np.tanh((L[:, 0] - L[:, 0].mean()) / .5); _cur[tipo, k] = L * sg; print('CAPTURA', tipo, k, n, round(N / 30, 1), 's, emenda', round(float(np.abs(L[0] - L[-1]).max()), 3), 'maior passo', round(float(np.abs(np.roll(L, -1, 0) - L).max()), 3), flush=True); return _cur[tipo, k]
_UV = (np.arange(16) + .5) / 16
def _amostra(L, i):
    n = len(L); i %= n; j = int(i); f = i - j; p0, p1, p2, p3 = (L[(j + m) % n] for m in (-1, 0, 1, 2)); return p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))
def _volta(k, t, U): L = _laco('solto', k); return np.interp(U, _UV, _amostra(L, t * 30 + FASE[k] * len(L))[1:]) * (1 if L[:, 16].mean() >= 0 else -1)   # sempre enrolando para o lado positivo
DONO = {'kraken': ('r401', 'r301', 'r201', 'r101', 'l101', 'l201', 'l301', 'l401'), 'rosa': ('Oct_04', 'Oct_05', 'Oct_06', 'Oct_07', 'Oct_08', 'Oct_01', 'Oct_02', 'Oct_03')}   # braço k do Octo -> braço do artista com o azimute mais perto
def _artista(f, k):
    """braço do artista normalizado: por quadro, 16 pares (subida, desvio de lado) em radianos, no eixo radial do próprio braço"""
    if (f, k) in _cur: return _cur[f, k]
    if f not in _cur: _cur[f] = json.load(open(_arq(f + '.json')))
    J = _cur[f]['quadros']; nome = next(n for n in J[0] if n.startswith(DONO[f][k])); P = np.array([q[nome] for q in J], float); P -= P[:, :1]; m = P[:, 1:].mean((0, 1)); r = np.array([m[0], m[1], 0]); r /= np.linalg.norm(r); ta = np.array([-r[1], r[0], 0]); s_ = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0); s_ = np.concatenate([[0], np.cumsum(s_)]); s_ /= s_[-1]
    X = np.linspace(0, 1, 49); N = np.zeros((len(P), 49, 3)); j = np.clip(np.searchsorted(s_, X, 'right') - 1, 0, len(s_) - 2); h = s_[j + 1] - s_[j]; u = ((X - s_[j]) / h)[None, :, None]; T_ = np.gradient(P, s_, axis=1); h = h[None, :, None]   # Hermite: o braço vira curva lisa
    N = P[:, j] * (2 * u ** 3 - 3 * u ** 2 + 1) + P[:, j + 1] * (3 * u ** 2 - 2 * u ** 3) + T_[:, j] * h * (u ** 3 - 2 * u ** 2 + u) + T_[:, j + 1] * h * (u ** 3 - u ** 2); D = np.diff(N, axis=1); D /= np.linalg.norm(D, axis=2, keepdims=True) + 1e-9; D = D.reshape(len(P), 16, 3, 3).mean(2); D /= np.linalg.norm(D, axis=2, keepdims=True)
    el = np.unwrap(np.arctan2(D[..., 2], D @ r), axis=1); el = el - 2 * np.pi * np.round((el[:, :1] + .8) / (2 * np.pi)); la = np.arcsin(np.clip(D @ ta, -1, 1)); A = _alisa(np.concatenate([el, la], 1), 2., True); _cur[f, k] = A; print('ARTISTA', f, k, nome, 'subida', el.mean().round(2), 'mexe', el.std(0).mean().round(2), la.std(0).mean().round(2), flush=True); return A
def _gesto(f, k, t, U, desvio=False):
    A = _artista(f, k); v = _amostra(A, t * 24)
    if desvio:   # só o movimento, sem a pose média; braço preguiçoso do artista ganha mais
        if (f, k, 'm') not in _cur: m = A.mean(0); _cur[f, k, 'm'] = (m, min(2.2, max(.8, .34 / (A - m).std(0).mean())))
        m, g = _cur[f, k, 'm']; v = (v - m) * g
    return np.interp(U, _UV, v[:16]), np.interp(U, _UV, v[16:])
_AF = np.linspace(0, 2.35, 200); _J0 = np.cos(_AF[:, None] * np.cos(np.pi * (np.arange(60) + .5) / 60)).mean(1)
def _ls(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
class Viva:
    """memória do andar de um polvo: fase de cada braço pela distância percorrida, e onde cada ventosa pisa"""
    def __init__(v, s):
        r = random.Random('viva' + s.b.arm.name); v.s = s; v.F = [0.]; v.pos = [s.corpo(1)]; v.pe = {}; v.r = r; cur = {r.choice((2, 3)), r.choice((4, 5))}; v.a = [r.uniform(.88, 1.14) for _ in range(8)]; v.of = [(k * 3 % 8) / 8 + r.uniform(-.06, .06) for k in range(8)]; v.ap = [.46 if k in cur else r.uniform(.60, .68) for k in range(8)]; v.cur = cur; v.vel = [r.uniform(.85, 1.2) for _ in range(8)]; v.t0 = r.uniform(0, 30); v.sr = r.choice((1, -1))   # sr: para que lado os braços deitados dobram, todos iguais para não darem nó
    def fase(v, q):
        """passos dados até o quadro q; parado quase não corre"""
        s = v.s; i = int(math.floor(max(q, 1))) - 1
        while len(v.F) < i + 3:
            a = v.pos[-1]; b = s.corpo(len(v.pos) + 1); d = min(.03, math.hypot(b[0] - a[0], b[1] - a[1]) / s.esc + .30 * abs(b[2] - a[2])); v.pos.append(b); v.F.append(v.F[-1] + .0011 + d / .40)
        f = max(q, 1) - 1 - i; return v.F[i] * (1 - f) + v.F[i + 1] * f + min(0, q - 1) * .0011
    def quando(v, F):
        if F <= 0: return 1 + F / .0011
        while v.F[-1] < F and len(v.F) < 12000: v.fase(len(v.F) + 60)
        i = max(1, min(len(v.F) - 1, int(np.searchsorted(v.F, F)))); return i + (F - v.F[i - 1]) / (v.F[i] - v.F[i - 1])
    def pisa(v, k, m, alcance):
        """(ponto da ventosa, rumo do terço final) do apoio m: fixos no mundo enquanto o braço apoia"""
        if (k, m) in v.pe: return v.pe[k, m]
        s = v.s; c = v.quando((m + v.ap[k] / 2 - v.of[k]) / v.a[k]); x, y, g = s.corpo(max(1, c)); az = s.rep[k][3]; rr = random.Random(f'{s.b.arm.name}{k}/{m}'); a = az + g + math.pi / 2 + rr.uniform(-.20, .20); P0 = s.rep[k][0][0]; hip = math.hypot(P0.x - s.C.x, P0.y - s.C.y); r = hip + alcance * rr.uniform(.76, .86); v.pe[k, m] = R = (x + r * math.cos(a), y + r * math.sin(a), a, rr.uniform(.25, .75), rr.uniform(0, 40)); return R
def _prumo(Dv, hl, a, sg, H):
    """ângulos da parte de cima do braço para ela sair do corpo, fazer barriga de lado e chegar exatamente na ventosa já no rumo do que está deitado"""
    n = len(hl); s_ = (np.cumsum(hl) - hl / 2) / hl.sum(); d = math.hypot(*Dv); hD = math.atan2(Dv[1], Dv[0]); hD = a + (hD - a + math.pi) % (2 * math.pi) - math.pi; w = _ls((s_ - .5) / .5); co = np.cos(np.pi * s_)
    f = lambda e, al: (hD + e + sg * al * co) * (1 - w) + H * w
    r = lambda e, al: (lambda z: np.array([(hl * np.cos(z)).sum() - Dv[0], (hl * np.sin(z)).sum() - Dv[1]]))(f(e, al))
    e, al = 0., float(np.interp(-d / hl.sum(), -_J0, _AF))
    for _ in range(7):
        z = r(e, al); J = np.stack([(r(e + 1e-3, al) - z) / 1e-3, (r(e, al + 1e-3) - z) / 1e-3], 1)
        if abs(np.linalg.det(J)) < 1e-7: break
        de, da = np.linalg.solve(J + np.eye(2) * 1e-6, -z); e = max(-1.3, min(1.3, e + max(-.5, min(.5, de)))); al = max(-.2, min(2.35, al + max(-.5, min(.5, da))))
    return f(e, al)
def pose_viva(s, q, alt):
    if getattr(s, 'duro', False): return Octo.pose_dura(s, q, alt)
    v = s.__dict__.get('_viva') or s.__dict__.setdefault('_viva', Viva(s)); rit = getattr(s, 'ritmo', 1.); sol = getattr(s, 'solto', 1.); e = s.esc; t = q / FPS * rit + v.t0; x, y, g = s.corpo(q); Ph = v.fase(q); tau = 2 * math.pi
    va = 0
    for d in range(-24, 25, 6): a, b = s.corpo(max(1, q + d)), s.corpo(max(1, q + d) + 3); va += suave((math.hypot(b[0] - a[0], b[1] - a[1]) / 3 / e + abs(b[2] - a[2]) / 3 * .3) / .0030) / 9
    a, b = s.corpo(max(1, q - 14)), s.corpo(q + 6); mv = Vector((b[0] - a[0], b[1] - a[1], 0)) / 20; J = s01((mv.length / e - .0035) / .009) if s.nada else 0; cho = not s.nada; V = va if cho else 0; rumo = math.atan2(mv.y, mv.x)
    # corpo: respira, balança com o passo, inclina; a cabeça chega depois
    la = (-math.sin(g), math.cos(g)); ba = V * .022 * e * math.sin(tau * Ph * 1.0); x += la[0] * ba; y += la[1] * ba
    hc = sum(alt(x + .3 * e * math.cos(a), y + .3 * e * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)) / 4; z = hc + s.alto * e * mix(.94, .80, V) * (1 + .05 * math.sin(t * 1.7)) + V * .012 * e * math.sin(tau * Ph * 2 + 1) + s.nada * e + (.03 * e * math.sin(t * 1.3) + .035 * e * J * math.sin(t * 2.4) if s.nada else 0); rz = g + math.pi / 2
    R_ = Euler((s.tilt + .03 * math.sin(t * 1.1) + V * .05 * math.sin(tau * Ph * 1.0 + .6), .02 * math.sin(t * .8) + V * .07 * math.sin(tau * Ph + 2.1), rz + V * .06 * math.sin(tau * Ph * .5))).to_matrix(); QJ = Matrix.Identity(3)
    if J > 0: eixo_ = Vector((-mv.y, mv.x, 0)).normalized(); QJ = Matrix.Rotation(1.12 * suave(J), 3, eixo_); R_ = Matrix.Rotation(-.16 * suave(J), 3, eixo_) @ R_
    s.eixo.rotation_euler = R_.to_euler('XYZ', s.eixo.rotation_euler); s.eixo.location = Vector((x, y, z)) - R_ @ s.C; bpy.context.view_layer.update(); W = s.arm.matrix_world.copy(); Wi = W.inverted(); D = W @ s.W0.inverted(); bo = s.arm.data.bones; PB = s.arm.pose.bones; yw = rz + V * .06 * math.sin(tau * Ph * .5)
    for k, c in enumerate(s.cad):
        P0, M0, L, az = s.rep[k]; n = len(L); T = sum(L); L_ = np.array(L); U = (np.cumsum(L_) - L_ / 2) / T; R0 = D @ P0[0]; a = az + yw; d = Vector((math.cos(a), math.sin(a), 0)); ex = s.extra.get(k); gr_ = s.grosso.get(k, 1) if isinstance(s.grosso, dict) else 1
        if ex:
            pts = ex(q, s, R0, d, T); ac = [0]
            for i in range(len(pts) - 1): ac.append(ac[-1] + (pts[i + 1] - pts[i]).length)
            q_ = []; j = 0; pos = 0
            for l in [0] + L:
                pos += l
                while j < len(ac) - 2 and ac[j + 1] < pos: j += 1
                q_.append(pts[j].lerp(pts[j + 1], (pos - ac[j]) / max(1e-6, ac[j + 1] - ac[j])))
        else:
            raio = e * (.040 * (1 - np.cumsum(L_) / T).clip(0) ** .8 + .003) * np.interp(np.cumsum(L_) / T, (0, .8), (gr_, 1)); tk = t * v.vel[k]; Vu = _volta(k, tk, U); sv = v.sr
            onda_ = np.sin(5.4 * U - tk * 1.9 + k * 1.3) * (.05 + .26 * U) * sol; ondb = np.sin(4.3 * U - tk * 1.5 + k * 2.1) * (.04 + .22 * U) * sol; enr = 2.6 * np.maximum(0, U - .55) ** 1.3 * (1 + .35 * math.sin(tk * .7 + k))
            if cho:
                ic = int(round(.60 * n)); ell = float(L_[:ic].sum()); fk = Ph * v.a[k] + v.of[k]; m = math.floor(fk); f = fk - m; w = s01((f - v.ap[k]) / (1 - v.ap[k])); A, B = v.pisa(k, m, ell), v.pisa(k, m + 1, ell); ws = suave(w); Fx, Fy = mix(A[0], B[0], ws), mix(A[1], B[1], ws); dF = math.hypot(B[0] - A[0], B[1] - A[1]) / e
                H = mix(A[2] + sv * A[3] * .7, B[2] + sv * B[3] * .7, ws); vivo = (1 - V) * .9; Vp = _volta(k, mix(A[4], B[4], ws), U) if vivo < 1 else Vu; Vd = Vp + (Vu - Vp) * vivo; sg = -sv
                dist = np.maximum(0, (U - U[ic - 1]) / (1 - U[ic - 1])); dei = H + sv * .75 * (Vd - np.interp(U[ic - 1], U, Vd)) * (dist > 0) + sv * (.5 * dist + 1.5 * dist ** 2.4) + .12 * ondb * dist * (1 - V)
                h0 = R0.z - alt(R0.x, R0.y); desce = (h0 - raio[0]) * (1 - np.array([suave(u_ / .36) for u_ in np.cumsum(L_) / T])); Dv = (Fx - R0.x, Fy - R0.y); dd = math.hypot(*Dv); lim = .965 * ell
                if dd > lim: Dv = (Dv[0] * lim / dd, Dv[1] * lim / dd)
                # quanto o braço solta: no meio do passo, e de vez em quando por curiosidade
                G = math.sin(math.pi * w) ** 1.3 * mix(.30, .95, s01(dF / .22)) * (.85 if k not in v.cur else 1); cu = getattr(s, 'curioso', 1.) * (1 - V) * s01(2.2 * math.sin(tau * (tk / 11. + k * .381)) - 1.35) * (.85 if k in v.cur else .42); G = max(G, cu)
                ke, kl = _gesto('kraken', k, tk, U, True); tras = math.sin(rumo + math.pi - a) * V * .8; aL = a + .5 * ((H - a)) * .5 + tras * U + kl * 1.1 * sol + ondb + .35 * sv * (Vu - Vu[0]); eL = np.interp(U, (0, .12, .40, .75, 1), (.30, .62, .20, -.30, -.30)) + ke * .9 * sol + onda_ + .45 * (Vu - Vu[0]) + enr
                hl = L_[:ic].copy()
                for vez in range(2):
                    cima = _prumo(Dv, hl, a, sg, H); AZ = np.concatenate([cima, dei[ic:]]); az_ = AZ + (aL - AZ) * G * _ls(U / .25 + .3); el_ = eL * G; q_ = [R0.copy()]; ant = R0.z
                    for i in range(n):
                        l = L[i]; o = q_[-1]; ca, sa = math.cos(az_[i]), math.sin(az_[i]); ce, se = math.cos(el_[i]), math.sin(el_[i]); ch = alt(o.x + ca * l * ce, o.y + sa * l * ce); al_ = ch + raio[i] + desce[i]; dg = max(-.95 * l, min(.95 * l, al_ - o.z)); dz, h_ = mix(dg, se * l, G), mix(math.sqrt(l * l - dg * dg), ce * l, G); no_ = l / max(.3 * l, math.hypot(dz, h_)); dz = max(dz * no_, ch + raio[i] - o.z); h_ *= no_
                        if dz > 0 and math.hypot(dz, h_) > 1.02 * l: h_ *= math.sqrt(max(.04, 1 - min(.96, dz / l) ** 2)) * l / max(abs(h_), 1e-6) if abs(h_) > l * math.sqrt(max(.04, 1 - min(.96, dz / l) ** 2)) else 1; dz = min(dz, .97 * l)
                        q_.append(Vector((o.x + ca * h_, o.y + sa * h_, o.z + dz)))
                        if i < ic: hl[i] = math.sqrt(max(.05 * l * l, l * l - (al_ - ant) ** 2))
                        ant = al_
            else:   # na água: solto é o kraken com a ponta enrolando; jato é o abrir e fechar do rosa deitado para trás
                ke, kl = _gesto('kraken', k, tk, U, True); re, rl = _gesto('rosa', k, t * 2.0 + .05 * (k * 3 % 8), U); cai = -.30 - .55 * ((k * 3 % 8) / 7)
                eS = np.interp(U, (0, .15, .5, 1), (-.35, cai * .6, cai, cai + .25)) + ke * 1.0 * sol + onda_ + (.50 if k not in (2, 6) else -.30) * (Vu - Vu[0]) + .45 * enr; aS = a + kl * 1.1 * sol + ondb + .25 * sv * (Vu - Vu[0]); eR = -.45 + (-1.0 + (re + .7) * .42) * _ls(U / .30) + .8 * onda_ + .30 * enr; aR = a + rl + .8 * ondb; J_ = suave(J); el_ = eS + (eR - eS) * J_; az_ = aS + (aR - aS) * J_; q_ = [R0.copy()]
                for i in range(n): o = q_[-1]; p = o + QJ @ (Vector((math.cos(az_[i]) * math.cos(el_[i]), math.sin(az_[i]) * math.cos(el_[i]), math.sin(el_[i]))) * L[i]); p.z = max(p.z, alt(p.x, p.y) + float(raio[i])); q_.append(p)
        M1 = s.molduras(q_, d); Mp = PB[c[0]].parent.bone.matrix_local.copy()
        for i, nome in enumerate(c):
            gr = 1 + (gr_ - 1) * min(1, i / 3) * (1 - i / len(c)) ** .5; A = Matrix.Translation(q_[i]) @ (M1[i] @ M0[i].transposed() * gr).to_4x4() @ Matrix.Translation(-P0[i]); M = Wi @ A @ s.W0 @ bo[nome].matrix_local; r = bo[nome]; PB[nome].matrix_basis = (Mp @ r.parent.matrix_local.inverted() @ r.matrix_local).inverted() @ M; Mp = M
    k = .5 + .5 * math.sin(t * 2.3)
    for nome in ('Bone004_02', 'Bone005_03'): PB[nome].scale = (1 + .035 * k,) * 3
    # cabeça mole: atrasa na curva, fica para trás quando arranca, balança um tempo depois do corpo
    a, b, c_ = s.corpo(max(1, q - 16)), s.corpo(max(1, q - 8)), s.corpo(max(1, q)); ac = Vector((c_[0] - 2 * b[0] + a[0], c_[1] - 2 * b[1] + a[1], 0)) / (8 * e); ga = max(-.35, min(.35, (a[2] - c_[2]) * .5)); mo = Matrix.Rotation(ga, 3, 'Z') @ Matrix.Rotation(V * .10 * math.sin(tau * Ph - .9), 3, Vector((math.cos(g), math.sin(g), 0))) @ Matrix.Rotation(V * .07 * math.sin(tau * Ph * 2 - .4) + .05 * math.sin(t * 1.1), 3, Vector((-math.sin(g), math.cos(g), 0)))
    if ac.length > 1e-6: mo = Matrix.Rotation(-min(.25, ac.length * 22), 3, Vector((-ac.y, ac.x, 0)).normalized()) @ mo
    Mb = (W @ bo['Bone003_01'].matrix_local).to_3x3().normalized(); PB['Bone003_01'].rotation_quaternion = (Mb.inverted() @ mo @ Mb).to_quaternion(); bpy.context.view_layer.update()
if not hasattr(Octo, 'pose_dura'): Octo.pose_dura = Octo.pose
Octo.pose = pose_viva
