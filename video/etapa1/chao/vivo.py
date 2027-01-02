"""O que se mexe na areia, como função do tempo: grão empurrado pela pegada, grão que pinga da pata, areia simulada. Só numpy."""
import os, time
import numpy as np
import chao, graos
from chao import acaso, ruido, suave

G = 9.81


def perto_de_pisada(P, passos, alcance=.016):
    """quem está perto o bastante de alguma pisada para sair do lugar"""
    P = np.asarray(P, float); m = np.zeros(len(P), bool)
    if not passos: return m
    perto = chao._Perto(P[:, 0], P[:, 1], onde=[p[:2] for p in passos], alcance=alcance + .02)
    for p in passos: i = perto(p[0], p[1], alcance); m[i[np.hypot(P[i, 0] - p[0], P[i, 1] - p[1]) < alcance]] = True
    return m


def _empurra(x, y, passos, t):
    """para onde o grão foi: a ponta abre espaço, mais para o lado do empurrão; quando ela sai, parte volta para dentro"""
    dx, dy = np.zeros_like(x), np.zeros_like(y); perto = chao._Perto(x, y, onde=[p[:2] for p in passos])
    for cx, cy, toca, solta, peso, ux, uy in passos:
        if t < toca - .03: continue
        a = (.0011 + .22 * chao.afunda(peso)) * suave(t, toca - .02, toca + .07) * (1 - .55 * suave(t, solta, solta + .16)); i = perto(cx, cy, 5 * a)
        if not len(i): continue
        rx, ry = x[i] - cx, y[i] - cy; r = np.hypot(rx, ry) + 1e-7; fora = np.sqrt(r * r + a * a * np.exp(-(r / (2.2 * a)) ** 2)) - r; f = fora * (1 + .5 * (rx * ux + ry * uy) / r); np.add.at(dx, i, f * rx / r); np.add.at(dy, i, f * ry / r)
    return x + dx, y + dy


def pisa(g, passos, t, dt=1 / 240):
    """os mesmos grãos do sorteio, no lugar em que a pegada os deixou no instante t"""
    x, y = g['pos'][:, 0], g['pos'][:, 1]; Q = []
    for s in (t, t + dt): u, v = _empurra(x, y, passos, s); Q.append(np.stack([u, v, graos.superficie(u, v, s) + g['alto']], 1))
    vel = (Q[1] - Q[0]) / dt; vel[np.linalg.norm(vel, axis=1) < .002] = 0; rola = (Q[0][:, :2] - g['pos'][:, :2]) / g['esc'][:, :1]
    return dict(g, pos=Q[0], vel=vel, rot=g['rot'] + np.stack([rola[:, 1], -rola[:, 0], 0 * rola[:, 0]], 1))


def _solto(n, k, s):
    """aparência de n grãos avulsos, sorteada por número"""
    i = np.arange(n); u = lambda q: acaso(i, 0 * i + q, 7000 + k); d = np.clip(.00042 * np.exp(.3 * graos._gauss(u(1), u(2))), .00020, .00095); q = graos.mineral(u(3))
    return dict(rot=np.stack([u(4), u(5), u(6)], 1) * 6.283, esc=np.repeat(d[:, None], 3, 1), qual=q * graos.FORMAS + (u(7) * graos.FORMAS).astype(int), tom=u(8), umido=s * np.ones(n)), d


def pingos(passos, t):
    """grãos que saltam quando a ponta entra e grãos que escorrem da pata quando ela sobe; cada um cai e fica onde caiu. Os punhados perguntam a altura da areia todos juntos, 5 vezes por quadro (conta do bloco LUZ, luz/viva.py)"""
    X = []
    for k, (cx, cy, toca, solta, peso, ux, uy) in enumerate(passos):
        for tipo, n, hora in ((0, 9, toca), (1, 20, solta)):
            if not hora - .02 < t < 1e8 or hora > 1e8: continue
            i = np.arange(n); s = lambda q: acaso(i, 0 * i + q, 9000 + 2 * k + tipo); ang = np.arctan2(uy, ux) + (s(1) - .5) * (4.4 if tipo else 2.6)
            if tipo == 0: sai = hora + .015 + .03 * s(2); px, py = cx + .0018 * np.cos(ang), cy + .0018 * np.sin(ang); ax, ay, soma = px, py, (np.full(n, .0004),); vh, vz = .05 + .11 * s(3), .10 + .20 * s(4); v0 = np.stack([vh * np.cos(ang), vh * np.sin(ang), vz], 1)
            else: larga = .19 * s(2) ** 1.5; sai = hora + .012 + larga; u = np.clip(larga / .13, 0, 1); px, py = cx + ux * .030 * u ** 2 + .0016 * np.cos(ang), cy + uy * .030 * u ** 2 + .0016 * np.sin(ang); ax, ay, soma = np.full(n, cx), np.full(n, cy), (np.full(n, .0006), .020 * u * (2 - u), .004 * s(5)); v0 = np.stack([ux * .10 * u + .02 * np.cos(ang), uy * .10 * u + .02 * np.sin(ang), .06 * (1 - u)], 1)
            a, d = _solto(n, 2 * k + tipo, .35 * tipo); X.append((px, py, ax, ay, soma, v0, sai, a, d, np.full(n, tipo)))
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


class Reacao:
    """areia simulada em volta do buraco (arquivo de buraco.py): onde está cada grão no instante t"""
    def __init__(self, arq):
        d = np.load(arq); self.caixa = d['caixa']; self.t0, self.qps, self.marca = float(d['t0']), float(d['qps']), str(d['marca']); self.raio, self.inicio = d['raio'], d['inicio'].astype(float); self.umido = d['umido']
        if os.environ.get('CHAO_MOLHA') != 'antes': x, y = self.inicio[:, 0], self.inicio[:, 1]; self.umido = np.maximum(chao.umido(x, y), self.umido * (.25 + .75 * suave(.080 - np.hypot(x, y), 0, .022))).astype(np.float32)          # longe da cova o fundo revirado fica seco: pegada de dentro da caixa não pode sair mais escura que a de fora
        self.base, self.passo = np.array(self.caixa[:3]), float(d['passo']); chao.usa_mapa(d)
        self.conta = np.concatenate([[0], np.cumsum(d['conta'])]); self.quem, self.onde = d['quem'], d['onde']; n = len(self.raio); i = self.sorte = d['sorte'].astype(int) if 'sorte' in d.files else np.arange(n); s = lambda q: acaso(i, 0 * i + q, 6000); self.volta()
        c = graos.claro(self.inicio[:, 0], self.inicio[:, 1]); q = graos.mineral(s(1), c); porte = np.clip(.66 * np.exp(.42 * graos._gauss(s(18), s(19))), .34, 1.80); self.fixo = dict(esc=(2 * self.raio * porte)[:, None] * np.stack([.92 + .24 * s(2), .92 + .24 * s(3), .92 + .24 * s(4)], 1), qual=q * graos.FORMAS + (s(5) * graos.FORMAS).astype(int), tom=s(6), umido=self.umido)
        self.giro0 = np.stack([s(7), s(8), s(9)], 1) * 6.283; g = np.flatnonzero(s(10) < .75); self.leva = g; a, z = 6.283 * s(11)[g], .15 + .8 * s(12)[g]; h = np.sqrt(1 - z * z); d1 = np.clip(.00027 * np.exp(.26 * graos._gauss(s(13)[g], s(14)[g])), .00016, .00044)        # pó que viaja em cima do grão
        self.carona = np.stack([h * np.cos(a), h * np.sin(a), z], 1) * (self.raio[g] + .30 * d1)[:, None]; q = graos.mineral(s(15)[g]); self.fino = dict(esc=np.repeat(d1[:, None], 3, 1), qual=q * graos.FORMAS + (s(16)[g] * graos.FORMAS).astype(int), tom=s(17)[g], umido=self.umido[g])

    def vale(self, x, y):
        """0 a 1: quanto deste lugar é da areia simulada. Perto da beira da caixa as duas areias se misturam em uns 4 cm, com contorno torto; onde a simulação mexeu, só ela"""
        if not hasattr(self, '_mexeu'):
            r = chao._reacao(); M = np.zeros(r['muda'].shape[1:])
            for q in r['muda']: M = np.maximum(M, np.abs(q))
            for _ in range(3): v = np.pad(M, 1, 'edge'); M = np.max([v[:-2, 1:-1], v[2:, 1:-1], v[1:-1, :-2], v[1:-1, 2:], M], 0)
            self._mexeu = suave(M, .0002, .0005), float(r['cel'])
        M, cel = self._mexeu; c = self.caixa; x, y = np.asarray(x, float), np.asarray(y, float); b = np.min([x - c[0], c[3] - x, y - c[1], c[4] - y], 0); i = np.clip(((x - c[0]) / cel).astype(int), 0, M.shape[1] - 1); j = np.clip(((y - c[1]) / cel).astype(int), 0, M.shape[0] - 1)
        torta = suave(b + .010 * ruido(x, y, .024, 95) + .004 * ruido(x, y, .007, 96), .004, .034); return np.maximum(np.maximum(torta, suave(chao.monte(x, y), .0002, .0015)), M[j, i]) * suave(b, .0008, .0030)

    def escolhe(self, olho, px):
        """quais grãos simulados aparecem: os mesmos sorteios de tamanho na tela e de beira que valem para o resto da areia"""
        P = self.inicio; n = len(P); i = self.sorte; _, mpp = olho.ve(*P.T, folga=.05); vale = self.vale(P[:, 0], P[:, 1]); self.mostra = np.flatnonzero(acaso(i, 0 * i + 20, 6000) < vale * suave(.00042 / mpp, *px)); g = self.leva; self.mostra_po = np.flatnonzero(acaso(i[g], 0 * g + 21, 6000) < vale[g] * suave(.00024 / mpp[g], *px)); print('SIMULADOS', len(self.mostra), 'de', n, 'e', len(self.mostra_po), 'de pó', flush=True)

    def piso(self, x, y, t):
        """altura da areia fina que enche os vãos entre os grãos simulados no instante t: passa por baixo dos grãos de cima, nunca por cima deles"""
        cel, c = .001, self.caixa; P = self.em(t)[0]; nx, ny = int(round((c[3] - c[0]) / cel)), int(round((c[4] - c[1]) / cel)); i = np.clip(((P[:, 0] - c[0]) / cel).astype(int), 0, nx - 1); j = np.clip(((P[:, 1] - c[1]) / cel).astype(int), 0, ny - 1)
        H = np.full((ny, nx), -1.); np.maximum.at(H, (j, i), P[:, 2] + .5 * self.raio); viz = lambda A: np.stack([np.pad(A, 1, 'edge')[1 + a:1 + a + ny, 1 + b:1 + b + nx] for a in (-1, 0, 1) for b in (-1, 0, 1)])
        for _ in range(4): H = np.where(H < -.5, viz(H).max(0), H)          # casa sem grão
        H = viz(viz(H).min(0)).mean(0); u = np.clip((x - c[0]) / cel - .5, 0, nx - 1.001); w = np.clip((y - c[1]) / cel - .5, 0, ny - 1.001); i, j = u.astype(int), w.astype(int); a, b = u - i, w - j
        return (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b

    def volta(self): self.q, self.P, self.rola = 0, self.inicio.copy(), np.zeros((len(self.inicio), 2))

    def ate(self, q):
        """avança quadro a quadro desde o começo: o resultado não depende de quais quadros foram pedidos antes"""
        if q < self.q: self.volta()
        while self.q < min(q, len(self.conta) - 1): a, b = self.conta[self.q], self.conta[self.q + 1]; i = self.quem[a:b]; p = self.base + self.onde[a:b] * self.passo; self.rola[i] += (p - self.P[i])[:, :2] / self.raio[i][:, None]; self.P[i] = p; self.q += 1
        return self.P, self.rola

    def _ate(self, nome, q):
        """como `ate`, com um marcador por nome: ir e voltar entre dois momentos vizinhos não recomeça do zero"""
        m = self.__dict__.setdefault('_marcas', {}); k = m.get(nome)
        if k is None or k[3] is not self.inicio: self.volta()
        else: self.q, self.P, self.rola = k[:3]
        self.ate(q); m[nome] = (self.q, self.P, self.rola, self.inicio); return self.P, self.rola

    def em(self, t):
        g = self.__dict__.get('_agora')
        if g is None or g[0] != t or g[1] is not self.inicio:
            f = max((t - self.t0) * self.qps, 0.)
            if f <= 0 or f >= len(self.conta) - 1: P, R = self._ate('um', 0 if f <= 0 else len(self.conta) - 1); r = P.copy(), np.zeros_like(P), R.copy()          # antes de começar e depois do fim ninguém anda
            else: q = int(np.floor(f + 1e-6)); P, R = (v.copy() for v in self._ate('um', q)); D, _ = self._ate('dois', q + 1); w = f - q; vel = (D - P) * self.qps; vel[np.linalg.norm(vel, axis=1) < .004] = 0; r = P + (D - P) * max(w, 0), vel, R
            g = self._agora = (t, self.inicio, r)
        return tuple(v.copy() for v in g[2])

    def graos(self, t):
        P, vel, R = self.em(t); g = self.leva; giro = self.giro0 + np.stack([R[:, 1], -R[:, 0], 0 * R[:, 0]], 1) * .6
        a, b = self.mostra, self.mostra_po; h = g[b]
        return [dict({k: q[a] for k, q in self.fixo.items()}, pos=P[a], vel=vel[a], rot=giro[a]), dict({k: q[b] for k, q in self.fino.items()}, pos=P[h] + self.carona[b], vel=vel[h], rot=giro[h] + 1.)]


    def torroes(self, t, quantos=30 if os.environ.get('CHAO_MOLHA') == 'antes' else 55):
        """pelotas de areia úmida no monte: cada uma vai de carona num grão simulado da superfície e rola com ele"""
        if not hasattr(self, '_guia'):
            P = self.inicio; n = len(P); m = np.flatnonzero((chao.monte(P[:, 0], P[:, 1]) > .0025) & (P[:, 2] + .5 * self.raio > self.piso(P[:, 0], P[:, 1], 0.))); s = lambda q: acaso(self.sorte[m], 0 * m + q, 6100); guia = []
            for i in m[np.argsort(s(1), kind='stable')]:
                if all(np.hypot(*(P[i, :2] - P[j, :2])) > .0052 for j in guia): guia.append(i)
                if len(guia) == quantos: break
            g = np.array(guia, int); u = lambda q: acaso(self.sorte[g], 0 * g + q, 6200); self._guia = g, .22 + .62 * u(1) ** 2., np.stack([u(2), u(3), u(4)], 1) * 6.283, u(5)
        g, e, giro, tom = self._guia
        if not len(g): return None
        P, vel, R = self.em(t); raio = .0030 * e; r = R[g] * (self.raio[g] / raio)[:, None] * .8; pos = P[g].copy(); pos[:, 2] += .55 * raio - .5 * self.raio[g]
        return dict(pos=pos, vel=vel[g], rot=giro + np.stack([r[:, 1], -r[:, 0], 0 * r[:, 0]], 1), esc=np.repeat(e[:, None], 3, 1), qual=np.arange(len(g)) % 5, tom=tom, umido=.35 + .4 * tom if os.environ.get('CHAO_MOLHA') == 'antes' else .70 + .3 * tom)


INSUMO = 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/'
ENSAIO = 'o5d'               # qual areia simulada vale; CHAO_REACAO=<nome> troca, CHAO_ESPERA=<segundos> aguarda o arquivo aparecer
_reacao = None


def reacao():
    """carrega a areia simulada (de $PH ou do release); CHAO_SEM_REACAO=1 deixa de fora"""
    global _reacao
    if _reacao is None and not os.environ.get('CHAO_SEM_REACAO'):
        nome = f"chao_reacao_{os.environ.get('CHAO_REACAO', ENSAIO)}.npz"; arq = os.path.join(os.environ.get('PH', '.'), nome); ate = time.time() + float(os.environ.get('CHAO_ESPERA', 0))
        while not os.path.exists(arq):
            import urllib.request
            try: urllib.request.urlretrieve(INSUMO + nome, arq + '.parte'); os.replace(arq + '.parte', arq)
            except Exception as e:
                if time.time() > ate: print('SEM REACAO', nome, e, flush=True); return None
                time.sleep(20)
        _reacao = Reacao(arq); print('REACAO', nome, len(_reacao.raio), 'grãos', _reacao.marca, flush=True)
    return _reacao
