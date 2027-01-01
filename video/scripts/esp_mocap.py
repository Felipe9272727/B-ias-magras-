"""Captura de movimento nos braços do polvo: a curvatura medida em vídeo real (especies3d/mocap/curvas.json, feito por esp_mocap_rastreio.py na nuvem) dobra os braços do Octo. Carregado por exec depois do esp_base.
capta(z) num polvo já criado liga a captura; o resto do motor não muda. Parado: braços deitados com a curva real, ponta sempre no chão. nada > 0: braços soltos; andando rápido na água: o recolher do jato. Andando no chão: volta sozinho para o passo calculado, porque o pé tem que pisar.
capta(z, peso=1, gesto={0: lambda q: vai(q, 60, 120)}) ; peso e gesto aceitam número ou função do quadro (que pode ser fracionado)."""
import json
# de onde vem cada braço do Octo (0 a 7): (braço do vídeo, quadro inicial, final, sentido). Só trechos em que o rastreio foi conferido no olho
CAPTA = {   # combinação com menos braço cruzando braço (planta simulada com as próprias curvas)
 'solto': [('arco_d', 185, 368, 1), ('miolo_d', 100, 325, -1), ('arco_d', 50, 230, 1), ('arco_e', 190, 395, -1), ('miolo_e', 80, 300, -1), ('miolo_e', 185, 395, 1), ('miolo_d', 100, 325, 1), ('arco_e', 100, 395, -1)],
 'jato':  [('esquerda', 200, 223, 1), ('gancho', 200, 223, -1), ('longa', 200, 223, 1), ('fina', 200, 223, 1), ('fina', 200, 223, -1), ('longa', 200, 223, -1), ('gancho', 200, 223, 1), ('esquerda', 200, 223, -1)]}
FASE = (0, .37, .74, .12, .55, .91, .28, .66); _cur = {}
def _alisa(A, sg, roda=False):
    d = np.arange(-int(3 * sg), int(3 * sg) + 1); w = np.exp(-.5 * (d / sg) ** 2); w /= w.sum(); n = len(A); i = np.arange(n)[:, None] + d; return np.einsum('j,ijk->ik', w, A[i % n if roda else np.clip(i, 0, n - 1)])
def _laco(tipo, k):
    """tabela periódica (30 por segundo) do braço k: [ângulo da base, 16 voltas acumuladas]. vidro: o fim se funde no começo; jato: vai e volta (recolhe e solta). Onde a curva pula de um quadro para o outro, o tempo estica: a forma é a do vídeo, sem tranco"""
    if (tipo, k) in _cur: return _cur[tipo, k]
    if 'arq' not in _cur: _cur['arq'] = json.load(open(os.path.join(globals().get('AQUI') or os.path.dirname(os.path.abspath(__file__)), '..', 'especies3d', 'mocap', 'curvas.json')))['trechos']
    n, a, b, sg = CAPTA[tipo][k]; d = _cur['arq']['jato' if tipo == 'jato' else 'vidro']['bracos'][n]; A = _alisa(np.concatenate([np.array(d['base'])[a:b, None], np.cumsum(np.array(d['curva'])[a:b], 1)], 1), 2 if tipo == 'jato' else 3.5)
    if tipo == 'jato': i = (len(A) - 1) * (1 - (.5 + .5 * np.cos(np.arange(84) / 84 * 2 * np.pi)) ** 1.5); j = np.minimum(i.astype(int), len(A) - 2); f = (i - j)[:, None]; L = A[j] * (1 - f) + A[j + 1] * f
    else: m = min(60, len(A) // 3); n_ = len(A) - m; w = np.arange(m) / m; w = (w * w * (3 - 2 * w))[:, None]; L = A[:n_].copy(); L[:m] = A[n_:] * (1 - w) + A[:m] * w
    t = np.concatenate([[0], np.cumsum(np.maximum(1, np.abs(np.roll(L, -1, 0) - L).max(1) / .075))]); N = int(round(t[-1])); X = np.linspace(0, t[-1], N, endpoint=False); V = np.concatenate([L, L[:1]]); L = _alisa(np.stack([np.interp(X, t, c) for c in V.T], 1), 2.5, True)
    L[:, 0] = .5 * np.tanh((L[:, 0] - L[:, 0].mean()) / .5); _cur[tipo, k] = L * sg; print('CAPTURA', tipo, k, n, round(N / 30, 1), 's, emenda', round(float(np.abs(L[0] - L[-1]).max()), 3), 'maior passo', round(float(np.abs(np.roll(L, -1, 0) - L).max()), 3), flush=True); return _cur[tipo, k]
def _le(tipo, k, t, fase, solta=None):
    """(desvio da base, volta(u)) no tempo t em segundos; solta < 1 segura o começo do braço perto da pose média"""
    L = _laco(tipo, k); n = len(L); i = (t * 30 + (fase + FASE[k] * (1 if tipo != 'jato' else .12)) * n) % n; j = int(i); f = i - j; p0, p1, p2, p3 = (L[(j + m) % n] for m in (-1, 0, 1, 2)); v = p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))
    if solta is not None: u = (np.arange(16) + .5) / 16; x = np.clip(u / .55, 0, 1); g = solta + (1 - solta) * x * x * (3 - 2 * x); me = L[:, 1:].mean(0); v = np.concatenate([[v[0] * solta], me + (v[1:] - me) * g])
    X = (np.arange(16) + .5) / 16; return v[0], lambda u: float(np.interp(u, X, v[1:]))
def _cima(k): v = _laco('solto', k)[:, 16].mean(); return (1 if v >= 0 else -1) * (-.55 if k in (2, 6) else 1)   # solto na água: a ponta enrola para cima, menos em dois braços
def _esf(az, th): return Vector((math.cos(az) * math.cos(th), math.sin(az) * math.cos(th), math.sin(th)))
def _dobras(D, h):
    """direções -> 1ª direção e dobra de cada junta num quadro que acompanha o braço: assim duas poses se misturam sem virar do avesso"""
    t = D[0]; b = Vector((0, 0, 1)).cross(h); b = (b - t * b.dot(t)).normalized(); n = b.cross(t); K = []
    for d in D[1:]:
        r = t.rotation_difference(d); a = r.angle; v = r.axis * a if a > 1e-6 else Vector(); K.append((v.dot(b), v.dot(n))); b = r @ b; t = d; b = (b - t * b.dot(t)).normalized(); n = b.cross(t)
    return D[0], K
def _desdobra(t, K, h):
    b = Vector((0, 0, 1)).cross(h); b = (b - t * b.dot(t)).normalized(); n = b.cross(t); D = [t]
    for x, y in K:
        v = b * x + n * y; a = v.length
        if a > 1e-6: r = Matrix.Rotation(a, 3, v / a); t = (r @ t).normalized(); b = r @ b; b = (b - t * b.dot(t)).normalized(); n = b.cross(t)
        D.append(t)
    return D
def _entre(A, B, w, h):
    if w <= 0: return A
    if w >= 1: return B
    a, Ka = _dobras(A, h); b, Kb = _dobras(B, h); return _desdobra(a.slerp(b, w), [(mix(x[0], y[0], w), mix(x[1], y[1], w)) for x, y in zip(Ka, Kb)], h)
def _ritmo(z, q):
    """0 parado .. 1 andando (macio, olhando em volta do quadro); e a força do jato, igual à conta do esp_base"""
    v = 0
    for d in range(-24, 25, 6): a, b = z.corpo(max(1, q + d)), z.corpo(max(1, q + d) + 3); v += suave((math.hypot(b[0] - a[0], b[1] - a[1]) / 3 / z.esc + abs(b[2] - a[2]) / 3 * .35) / .0022)
    a, b = z.corpo(max(1, q - 14)), z.corpo(q + 6); m = Vector((b[0] - a[0], b[1] - a[1])) / 20; return v / 9, s01((m.length / z.esc - .0035) / .009), m
def _captado(z, k, Q_, h, c):
    """Q_ = pontos calculados do braço k; devolve os pontos com a captura"""
    q, alt, e = c['q'], c['alt'], z.esc; L = z.rep[k][2]; n = len(L); T = sum(L); ac = 0; U = []
    for l in L: U.append((ac + l / 2) / T); ac += l
    gz = c['gesto'].get(k, 0); gz = s01(gz(q) if callable(gz) else gz); p = c['peso']; p = s01(p(q) if callable(p) else p); anda, J, mv = c['ritmo']
    if k in z.extra: return Q_   # braço comandado por braco(): fica como está
    if not z.nada: p *= max(1 - anda, gz)
    if p < .001: return Q_
    t = q / FPS * c['vel']; a = math.atan2(h.y, h.x); R0 = Q_[0]; gr_ = z.grosso.get(k, 1) if isinstance(z.grosso, dict) else 1; raio = lambda u: e * (.040 * (1 - u) ** .8 + .003) * mix(gr_, 1, min(1, u * 1.3)); C = []; lc = []
    for i in range(n): v = Q_[i + 1] - Q_[i]; lc.append(mix(v.length, L[i], p)); C.append(v.normalized() if v.length > 1e-7 else C[-1])
    chao = not z.nada
    if z.nada or gz > 0:   # solto: abre, desce e a ponta enrola como no vídeo; outro braço do vídeo, mais fraco, dá o movimento de lado
        ba, V = _le('solto', k, t, c['fase']); bl, W = _le('solto', (k + 3) % 8, t, c['fase']); cai = -.18 - .30 * ((k * 3 % 8) / 7); lev = .75 * gz if chao else 0; up = _cima(k) if not chao else (1 if _laco('solto', k)[:, 16].mean() >= 0 else -1)
        D = [_esf(a + .5 * bl + .30 * W(u), mix(-.90 * (1 - gz * chao), cai + lev, suave(u / .22)) + .7 * ba + V(u) * .95 * up) for u in U]
        if J > 0 and not chao:   # jato: todos escorrem para trás, com o recolher do vídeo por cima
            ba, V = _le('jato', k, t, c['fase']); bl, W = _le('jato', (k + 3) % 8, t, c['fase']); re = math.atan2(-mv.y, -mv.x); df = (re + .32 * (k - 3.5) / 3.5 - a + math.pi) % (2 * math.pi) - math.pi
            A = [_esf(a + df * suave((u - .05) / .40) + .35 * (bl + W(u) * .6) * s01(u / .3), mix(-.90, -.06, s01(u / .24)) + .4 * ba + .40 * V(u)) for u in U]; D = _entre(D, A, suave(J), h)
    if chao:   # deitado: a curva do vídeo vista de cima, colada no terreno
        ba, V = _le('solto', k, t, c['fase'], .45); F = [_esf(a + ba + V(u) * c['aberto'], 0) for u in U]; D = _entre(F, D, gz, h) if gz > 0 else F
        deita = [Vector((v.x, v.y, 0)).normalized() if math.hypot(v.x, v.y) > 1e-4 else v for v in C]; D = _entre([w.lerp(v, gz).normalized() for w, v in zip(deita, C)], D, p, h)
    else: D = _entre(C, D, p, h)
    P_ = [R0.copy()]; h0 = R0.z - alt(R0.x, R0.y); ac = 0
    for i in range(n):
        ac += L[i]; u = ac / T; l = lc[i]; d = D[i]; o = P_[-1]; x = o + d * l; ch = alt(x.x, x.y)
        if chao:   # altura mandada pelo chão; o gesto solta
            meu = raio(u) + (h0 - raio(0)) * (1 - suave(u / .30)); dele = Q_[i + 1].z - alt(Q_[i + 1].x, Q_[i + 1].y); dz = mix(ch + mix(dele, meu, p) - o.z, d.z * l, gz)
        else: dz = d.z * l
        dz = max(dz, ch + mix(min(raio(u), .9 * max(0, Q_[i + 1].z - alt(Q_[i + 1].x, Q_[i + 1].y))), raio(u), p) - o.z); dz = max(-.96 * l, min(.96 * l, dz)) if chao or dz > d.z * l + 1e-9 else dz
        hz = Vector((d.x, d.y, 0)); hl = hz.length; P_.append(o + (hz / hl * math.sqrt(max(0, l * l - dz * dz)) if hl > 1e-5 else Vector()) + Vector((0, 0, dz)))
    return P_
def capta(z, peso=1., gesto=None, vel=1., fase=0., aberto=.8):
    """liga a captura no polvo z. peso 0..1 (0 = só calculado); gesto = {braço: 0..1} levanta braços do chão com a curva do vídeo; vel = velocidade do vídeo; fase 0..1 para dois polvos não se mexerem iguais; aberto = quanto da curva vai para o chão"""
    c = dict(peso=peso, gesto=gesto or {}, vel=vel, fase=fase, aberto=aberto, k=0); z.mocap = c; velha = z.pose
    def pose(q, alt): c.update(q=q, alt=alt, k=0, ritmo=_ritmo(z, q)); velha(q, alt); assert c['k'] == 8, 'o Octo mudou: molduras tem que ser chamada uma vez por braço'
    def molduras(p, h): k = c['k']; c['k'] += 1; p[:] = _captado(z, k, p, h, c); return Octo.molduras(p, h)
    z.pose, z.molduras = pose, molduras; return z
