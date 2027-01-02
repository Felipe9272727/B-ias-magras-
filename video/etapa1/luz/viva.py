"""viva.py: a areia que anda sem espera entre um quadro e outro. Mesma conta do CHÃO (vivo.py); muda só a ordem do trabalho.
1. pingos: os grãos que pulam e escorrem das patas. O original pergunta a altura da areia de punhado em punhado, umas 800 vezes por quadro: eram 13,3 dos 13,6 s de espera em P3. Aqui todos os punhados perguntam juntos, 5 vezes.
2. Reacao.em: a posição num instante precisa de dois momentos vizinhos da simulação, e o original volta ao começo para achar o primeiro. Aqui cada momento tem o próprio marcador.
3. nada é reenviado ao Blender quando a areia está igual à do quadro anterior e nenhum grão tem velocidade (com velocidade sempre reenvia, por causa do desfoque)."""
import numpy as np


def _ate(s, nome, q):
    c = s.__dict__.setdefault('_marcas', {}); k = c.get(nome)
    if k is None or k[3] is not s.inicio: s.volta()
    else: s.q, s.P, s.rola = k[:3]
    s.ate(q); c[nome] = (s.q, s.P, s.rola, s.inicio); return s.P, s.rola


def em(s, t):
    g = s.__dict__.get('_agora')
    if g is None or g[0] != t or g[1] is not s.inicio:
        f = max((t - s.t0) * s.qps, 0.)
        if f <= 0 or f >= len(s.conta) - 1: P, R = _ate(s, 'um', 0 if f <= 0 else len(s.conta) - 1); r = P.copy(), np.zeros_like(P), R.copy()
        else: q = int(np.floor(f + 1e-6)); P, R = (v.copy() for v in _ate(s, 'um', q)); D, _ = _ate(s, 'dois', q + 1); w = f - q; vel = (D - P) * s.qps; vel[np.linalg.norm(vel, axis=1) < .004] = 0; r = P + (D - P) * max(w, 0), vel, R
        g = s._agora = (t, s.inicio, r)
    return tuple(v.copy() for v in g[2])


def pingos(passos, t):
    """a mesma função de vivo.py, com os punhados emendados antes de perguntar a altura da areia"""
    import chao, graos, vivo
    acaso, G = chao.acaso, vivo.G; X = []
    for k, (cx, cy, toca, solta, peso, ux, uy) in enumerate(passos):
        for tipo, n, hora in ((0, 9, toca), (1, 20, solta)):
            if not hora - .02 < t < 1e8 or hora > 1e8: continue
            i = np.arange(n); s = lambda q: acaso(i, 0 * i + q, 9000 + 2 * k + tipo); ang = np.arctan2(uy, ux) + (s(1) - .5) * (4.4 if tipo else 2.6)
            if tipo == 0: sai = hora + .015 + .03 * s(2); px, py = cx + .0018 * np.cos(ang), cy + .0018 * np.sin(ang); ax, ay, soma = px, py, (np.full(n, .0004),); vh, vz = .05 + .11 * s(3), .10 + .20 * s(4); v0 = np.stack([vh * np.cos(ang), vh * np.sin(ang), vz], 1)
            else: larga = .19 * s(2) ** 1.5; sai = hora + .012 + larga; u = np.clip(larga / .13, 0, 1); px, py = cx + ux * .030 * u ** 2 + .0016 * np.cos(ang), cy + uy * .030 * u ** 2 + .0016 * np.sin(ang); ax, ay, soma = np.full(n, cx), np.full(n, cy), (np.full(n, .0006), .020 * u * (2 - u), .004 * s(5)); v0 = np.stack([ux * .10 * u + .02 * np.cos(ang), uy * .10 * u + .02 * np.sin(ang), .06 * (1 - u)], 1)
            a, d = vivo._solto(n, 2 * k + tipo, .35 * tipo); X.append((px, py, ax, ay, soma, v0, sai, a, d, np.full(n, tipo)))
    if not X: return None
    junta = lambda j: np.concatenate([x[j] for x in X]); px, py, ax, ay, v0, sai, d, tipo = (junta(j) for j in (0, 1, 2, 3, 5, 6, 8, 9)); z = chao.altura(ax, ay, 0.); k = 0; Z = []
    for x in X:
        m = len(x[0]); w = z[k:k + m]; k += m
        for p in x[4]: w = w + p
        Z.append(w)
    p0 = np.stack([px, py, np.concatenate(Z)], 1); fim = np.full(len(px), .12)
    for _ in range(3): q = p0[:, :2] + v0[:, :2] * fim[:, None]; h = p0[:, 2] - chao.altura(q[:, 0], q[:, 1], t); fim = (v0[:, 2] + np.sqrt(np.maximum(v0[:, 2] ** 2 + 2 * G * h, 0))) / G
    v = np.clip(t - sai, 0, fim); pos = p0 + v0 * v[:, None]; pos[:, 2] -= .5 * G * v * v; voa = (t > sai) & (t < sai + fim); pos[:, 2] = np.where(t >= sai + fim, chao.altura(pos[:, 0], pos[:, 1], t) + .3 * d, pos[:, 2]); vel = np.where(voa[:, None], v0 - np.array([0, 0, G]) * v[:, None], 0); ja = np.where(tipo == 0, t > sai, t > sai - 1 / 60)
    if not ja.any(): return None
    a = graos.junta([x[7] for x in X]); return {q: w[ja] for q, w in dict(a, pos=pos, vel=vel, rot=a['rot'] + 40 * v[:, None]).items()}


def liga():
    import vivo, areia
    if getattr(vivo, '_sem_espera', False): return
    vivo._sem_espera = True; vivo.Reacao.em = em; vivo.pingos = pingos; planta, ultimo = areia.planta, {}
    def so_se_mudou(nome, g, arvore):
        import bpy
        o = bpy.data.objects.get(nome); u = ultimo.get(nome)
        if o and u and u[0] == o.data.name and not np.any(g.get('vel', 0)) and u[1].keys() == g.keys() and all(np.array_equal(u[1][k], g[k]) for k in g): return o
        o = planta(nome, g, arvore); ultimo[nome] = (o.data.name, {k: np.array(v) for k, v in g.items()}) if nome in ('graos_vivos', 'torroes_vivos') else None; return o
    areia.planta = so_se_mudou
