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
    perto = chao._Perto(P[:, 0], P[:, 1])
    for p in passos: i = perto(p[0], p[1], alcance); m[i[np.hypot(P[i, 0] - p[0], P[i, 1] - p[1]) < alcance]] = True
    return m


def _empurra(x, y, passos, t):
    """para onde o grão foi: a ponta abre espaço, mais para o lado do empurrão; quando ela sai, parte volta para dentro"""
    dx, dy = np.zeros_like(x), np.zeros_like(y); perto = chao._Perto(x, y)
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
    """grãos que saltam quando a ponta entra e grãos que escorrem da pata quando ela sobe; cada um cai e fica onde caiu"""
    P = []
    for k, (cx, cy, toca, solta, peso, ux, uy) in enumerate(passos):
        for tipo, n, hora in ((0, 9, toca), (1, 20, solta)):
            if not hora - .02 < t < 1e8 or hora > 1e8: continue
            i = np.arange(n); s = lambda q: acaso(i, 0 * i + q, 9000 + 2 * k + tipo); ang = np.arctan2(uy, ux) + (s(1) - .5) * (4.4 if tipo else 2.6)
            if tipo == 0: sai = hora + .015 + .03 * s(2); p0 = np.stack([cx + .0018 * np.cos(ang), cy + .0018 * np.sin(ang), chao.altura(cx + .0018 * np.cos(ang), cy + .0018 * np.sin(ang), 0.) + .0004], 1); vh, vz = .05 + .11 * s(3), .10 + .20 * s(4); v0 = np.stack([vh * np.cos(ang), vh * np.sin(ang), vz], 1)
            else:                                # a pata sobe uns 2 cm em 0,13 s e vai em frente; o grão larga dela no caminho
                larga = .19 * s(2) ** 1.5; sai = hora + .012 + larga; u = np.clip(larga / .13, 0, 1); p0 = np.stack([cx + ux * .030 * u ** 2 + .0016 * np.cos(ang), cy + uy * .030 * u ** 2 + .0016 * np.sin(ang), chao.altura(cx, cy, 0.) + .0006 + .020 * u * (2 - u) + .004 * s(5)], 1); v0 = np.stack([ux * .10 * u + .02 * np.cos(ang), uy * .10 * u + .02 * np.sin(ang), .06 * (1 - u)], 1)
            fim = np.full(n, .12)                # quando bate no chão (três voltas bastam: o chão é quase plano)
            for _ in range(3): q = p0[:, :2] + v0[:, :2] * fim[:, None]; h = p0[:, 2] - chao.altura(q[:, 0], q[:, 1], t); fim = (v0[:, 2] + np.sqrt(np.maximum(v0[:, 2] ** 2 + 2 * G * h, 0))) / G
            a, d = _solto(n, 2 * k + tipo, .35 * tipo); v = np.clip(t - sai, 0, fim); pos = p0 + v0 * v[:, None]; pos[:, 2] -= .5 * G * v * v; voa = (t > sai) & (t < sai + fim); pos[:, 2] = np.where(t >= sai + fim, chao.altura(pos[:, 0], pos[:, 1], t) + .3 * d, pos[:, 2]); vel = np.where(voa[:, None], v0 - np.array([0, 0, G]) * v[:, None], 0); ja = t > sai if tipo == 0 else t > sai - 1 / 60
            P.append({q: w[ja] for q, w in dict(a, pos=pos, vel=vel, rot=a['rot'] + 40 * v[:, None]).items()})
    P = [p for p in P if len(p['tom'])]; return graos.junta(P) if P else None


class Reacao:
    """areia simulada em volta do buraco (arquivo de buraco.py): onde está cada grão no instante t"""
    def __init__(self, arq):
        d = np.load(arq); self.caixa = d['caixa']; self.t0, self.qps, self.marca = float(d['t0']), float(d['qps']), str(d['marca']); self.raio, self.inicio = d['raio'], d['inicio'].astype(float); self.umido = d['umido']; self.base, self.passo = np.array(self.caixa[:3]), float(d['passo']); chao.usa_mapa(d)
        self.conta = np.concatenate([[0], np.cumsum(d['conta'])]); self.quem, self.onde = d['quem'], d['onde']; n = len(self.raio); i = np.arange(n); s = lambda q: acaso(i, 0 * i + q, 6000); self.volta()
        c = graos.claro(self.inicio[:, 0], self.inicio[:, 1]) * .6; q = graos.mineral(s(1), c); self.fixo = dict(esc=(2 * self.raio)[:, None] * np.stack([.92 + .24 * s(2), .92 + .24 * s(3), .92 + .24 * s(4)], 1), qual=q * graos.FORMAS + (s(5) * graos.FORMAS).astype(int), tom=s(6), umido=self.umido)
        self.giro0 = np.stack([s(7), s(8), s(9)], 1) * 6.283; g = np.flatnonzero(s(10) < .75); self.leva = g; a, z = 6.283 * s(11)[g], .15 + .8 * s(12)[g]; h = np.sqrt(1 - z * z); d1 = np.clip(.00027 * np.exp(.26 * graos._gauss(s(13)[g], s(14)[g])), .00016, .00044)        # pó que viaja em cima do grão
        self.carona = np.stack([h * np.cos(a), h * np.sin(a), z], 1) * (self.raio[g] + .30 * d1)[:, None]; q = graos.mineral(s(15)[g]); self.fino = dict(esc=np.repeat(d1[:, None], 3, 1), qual=q * graos.FORMAS + (s(16)[g] * graos.FORMAS).astype(int), tom=s(17)[g], umido=self.umido[g])

    def assento(self, x, y):
        """quanto a areia simulada assentou abaixo do chão desenhado (sempre <= 0). Sem isto a malha de baixo fura os grãos no monte"""
        if not hasattr(self, '_ass'):
            cel, c = .002, self.caixa; nx, ny = int((c[3] - c[0]) / cel), int((c[4] - c[1]) / cel); i = np.clip(((self.inicio[:, 0] - c[0]) / cel).astype(int), 0, nx - 1); j = np.clip(((self.inicio[:, 1] - c[1]) / cel).astype(int), 0, ny - 1)
            H = np.full((ny, nx), -1.); np.maximum.at(H, (j, i), self.inicio[:, 2] + .5 * self.raio); X, Y = np.meshgrid(c[0] + (np.arange(nx) + .5) * cel, c[1] + (np.arange(ny) + .5) * cel); D = np.where(H < -.5, 0, H - chao.altura(X, Y, 0., parada=True) - .0004)
            viz = lambda A: np.stack([np.pad(A, 1, 'edge')[1 + a:1 + a + ny, 1 + b:1 + b + nx] for a in (-1, 0, 1) for b in (-1, 0, 1)]); D = viz(viz(np.minimum(D, 0)).min(0)).mean(0); self._ass = (D, cel)
        D, cel = self._ass; u = np.clip((x - self.caixa[0]) / cel - .5, 0, D.shape[1] - 1.001); w = np.clip((y - self.caixa[1]) / cel - .5, 0, D.shape[0] - 1.001); i, j = u.astype(int), w.astype(int); a, b = u - i, w - j
        return (D[j, i] * (1 - a) + D[j, i + 1] * a) * (1 - b) + (D[j + 1, i] * (1 - a) + D[j + 1, i + 1] * a) * b

    def volta(self): self.q, self.P, self.rola = 0, self.inicio.copy(), np.zeros((len(self.inicio), 2))

    def ate(self, q):
        """avança quadro a quadro desde o começo: o resultado não depende de quais quadros foram pedidos antes"""
        if q < self.q: self.volta()
        while self.q < min(q, len(self.conta) - 1): a, b = self.conta[self.q], self.conta[self.q + 1]; i = self.quem[a:b]; p = self.base + self.onde[a:b] * self.passo; self.rola[i] += (p - self.P[i])[:, :2] / self.raio[i][:, None]; self.P[i] = p; self.q += 1
        return self.P, self.rola

    def em(self, t):
        f = max((t - self.t0) * self.qps, 0.)
        if f <= 0 or f >= len(self.conta) - 1: P, R = self.ate(0 if f <= 0 else len(self.conta) - 1); return P.copy(), np.zeros_like(P), R.copy()          # antes de começar e depois do fim ninguém anda
        q = int(np.floor(f + 1e-6)); P, R = (v.copy() for v in self.ate(q)); D, _ = self.ate(q + 1); w = f - q; vel = (D - P) * self.qps; vel[np.linalg.norm(vel, axis=1) < .004] = 0; return P + (D - P) * max(w, 0), vel, R

    def graos(self, t):
        P, vel, R = self.em(t); g = self.leva; giro = self.giro0 + np.stack([R[:, 1], -R[:, 0], 0 * R[:, 0]], 1) * .6
        return [dict(self.fixo, pos=P, vel=vel, rot=giro), dict(self.fino, pos=P[g] + self.carona, vel=vel[g], rot=giro[g] + 1.)]


    def torroes(self, t, quantos=30):
        """pelotas de areia úmida no monte: cada uma vai de carona num grão simulado da superfície e rola com ele"""
        if not hasattr(self, '_guia'):
            P = self.inicio; n = len(P); m = np.flatnonzero((chao.monte(P[:, 0], P[:, 1]) > .0025) & (P[:, 2] + .5 * self.raio > chao.altura(P[:, 0], P[:, 1], 0., parada=True) + self.assento(P[:, 0], P[:, 1]) - .0002)); s = lambda q: acaso(m, 0 * m + q, 6100); guia = []
            for i in m[np.argsort(s(1), kind='stable')]:
                if all(np.hypot(*(P[i, :2] - P[j, :2])) > .0052 for j in guia): guia.append(i)
                if len(guia) == quantos: break
            g = np.array(guia, int); u = lambda q: acaso(g, 0 * g + q, 6200); self._guia = g, .22 + .62 * u(1) ** 2., np.stack([u(2), u(3), u(4)], 1) * 6.283, u(5)
        g, e, giro, tom = self._guia
        if not len(g): return None
        P, vel, R = self.em(t); raio = .0030 * e; r = R[g] * (self.raio[g] / raio)[:, None] * .8; pos = P[g].copy(); pos[:, 2] += .55 * raio - .5 * self.raio[g]
        return dict(pos=pos, vel=vel[g], rot=giro + np.stack([r[:, 1], -r[:, 0], 0 * r[:, 0]], 1), esc=np.repeat(e[:, None], 3, 1), qual=np.arange(len(g)) % 5, tom=tom, umido=.35 + .4 * tom)


INSUMO = 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/'
ENSAIO = 'v3'               # qual areia simulada vale; CHAO_REACAO=<nome> troca, CHAO_ESPERA=<segundos> aguarda o arquivo aparecer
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
