# boneco.py: bicho de peças simples com um andar de mentira, só para provar câmera, luz, desfoque e fluidez
# enquanto o bloco ANDAR não publica o de verdade. Sai no formato do contrato (seção 4). Sem bpy: só numpy.
# uso: python3 boneco.py saida.npz [qps]      (o render.py também chama gera() direto)
import sys
import numpy as np

PATAS = ['E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4']
LINHA_Y, FIM = .058, 20.0
QUADRIL = {1: (.030, -.014), 2: (.032, -.003), 3: (.031, .009), 4: (.027, .020)}
CASA = {1: (.088, -.040), 2: (.108, -.010), 3: (.106, .022), 4: (.086, .052)}          # onde o pé fica, contando do centro do casco
FASE = dict(E1=0, E2=.5, E3=.1, E4=.6, D1=.5, D2=0, D3=.6, D4=.1)
PASSO, FIRME = .048, .58                                                              # passada em metros; parte do ciclo com o pé no chão
L1, L2, L3 = .046, .044, .026                                                         # mero, propodo (com carpo), dáctilo


def s5(u):
    u = np.clip(u, 0, 1); return u * u * u * (10 + u * (6 * u - 15))


# ---------- chão de teste: areia fofa com um buraco raso na origem; t cobre o buraco ----------
def altura(x, y, t=0.0):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = .0016 * np.sin(31 * x + 12 * y + 1) * np.cos(27 * y - 9 * x) + .0009 * np.sin(83 * x - 41 * y) * np.sin(67 * y + 23 * x + 2) + .004 * np.sin(6.1 * x + 1.2) * np.cos(5.3 * y + .4)
    r = np.hypot(x, y); falta = 1 - s5((t - 15.4) / 2.5)
    buraco = -.026 * (1 - s5(r / .048))
    monte = .012 * np.exp(-((x + .040) ** 2 + (y - .062) ** 2) / (2 * .017 ** 2))            # areia cavada: atrás, fora do caminho do sol
    plano = s5(r / .11)
    return z * (.35 + .65 * plano) + falta * (buraco + monte) + (1 - falta) * .0012 * np.exp(-(r / .05) ** 4)


def andar(qps):
    """posição do centro do casco: 7,2 cm/s, freia, para em cima do buraco aos 7,6 s"""
    f = np.arange(0, FIM + 1e-9, 1 / 1200); v = .072 - .036 * s5((f - 3.6) / .8) - .036 * s5((f - 6.5) / 1.1)
    d = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2400)]); t = np.arange(int(round(FIM * qps))) / qps
    return t, np.interp(t, f, d), np.interp(t, f, v), d[-1]


def eixos(a, b, n):
    """matriz da peça que vai de a até b: +X ao longo dela, origem na junta"""
    x = (b - a); x /= np.linalg.norm(x, axis=-1, keepdims=True); y = n - (n * x).sum(-1, keepdims=True) * x; y /= np.linalg.norm(y, axis=-1, keepdims=True)
    M = np.zeros(a.shape[:-1] + (4, 4)); M[..., :3, 0], M[..., :3, 1], M[..., :3, 2], M[..., :3, 3], M[..., 3, 3] = x, y, np.cross(x, y), a, 1
    return M


def dobra(H, J, l1, l2, cima):
    """joelho de duas peças entre H e J, para o lado de `cima`"""
    d = J - H; D = np.linalg.norm(d, axis=-1, keepdims=True); D = np.clip(D, 1e-6, (l1 + l2) * .9995); d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    a = (l1 ** 2 - l2 ** 2 + D ** 2) / (2 * D); h = np.sqrt(np.clip(l1 ** 2 - a ** 2, 0, None)); p = cima - (cima * d).sum(-1, keepdims=True) * d; p = p / np.linalg.norm(p, axis=-1, keepdims=True)
    return H + d * a + p * h


def gera(qps=120):
    t, dist, vel, total = andar(qps); N = len(t); X = total - dist; nomes, mundo = [], []
    def poe(nome, M): nomes.append(nome); mundo.append(np.broadcast_to(M, (N, 4, 4)).astype(np.float32))
    c0 = dist / PASSO; solto = np.clip(vel / .02, 0, 1)
    desce = s5((t - 9.2) / 1.6)
    C = np.stack([X, np.full(N, LINHA_Y), .045 + .0010 * np.sin(4 * np.pi * c0) * solto - .004 * desce + altura(X, LINHA_Y) * .5], -1)
    rol = .018 * np.sin(2 * np.pi * c0) * solto; inc = np.radians(-4) + np.radians(7) * desce                       # inclina para a frente quando deposita
    R = np.zeros((N, 4, 4)); cr, sr, ci, si = np.cos(rol), np.sin(rol), np.cos(inc), np.sin(inc)
    Ry = np.zeros((N, 3, 3)); Ry[:, 0, 0] = cr; Ry[:, 0, 2] = sr; Ry[:, 1, 1] = 1; Ry[:, 2, 0] = -sr; Ry[:, 2, 2] = cr
    Rx = np.zeros((N, 3, 3)); Rx[:, 0, 0] = 1; Rx[:, 1, 1] = ci; Rx[:, 1, 2] = -si; Rx[:, 2, 1] = si; Rx[:, 2, 2] = ci
    R[:, :3, :3] = Ry @ Rx; R[:, :3, 3] = C; R[:, 3, 3] = 1; poe('corpo', R)
    no = lambda p: (R[:, :3, :3] @ np.asarray(p, float)) + C                                                       # ponto do corpo no mundo
    def presa(nome, p): M = R.copy(); M[:, :3, 3] = no(p); poe(nome, M)
    presa('olho_E', (.021, -.027, .018)); presa('olho_D', (-.021, -.027, .018))
    ponta, apoio = np.zeros((N, 8, 3)), np.zeros((N, 8), bool); cima = np.array([0, 0, 1.])
    for k, nome in enumerate(PATAS):
        lado, i = (1 if nome[0] == 'E' else -1), int(nome[1]); hx, hy = CASA[i]; c = c0 + FASE[nome]; n = np.floor(c); u = (c - n) / (1 - FIRME)
        pousa = lambda q: lado * hx + total - (q + 1 - FIRME - FASE[nome]) * PASSO - FIRME * PASSO / 2
        voo = u < 1; fx = np.where(voo, pousa(n - 1) + (pousa(n) - pousa(n - 1)) * s5(u), pousa(n)); fy = np.full(N, LINHA_Y + hy)
        sobe = np.where(voo, .013 * np.sin(np.pi * np.clip(u, 0, 1)) ** 1.3, 0) * solto; firme = ~voo | (solto < 1e-3)
        if i == 1:                                                                                                  # cena P4: as patas da frente puxam areia; a direita assenta
            casa, a = (float(fx[-1]), float(fy[-1])), 15.3 + (.4 if lado > 0 else 0); chave = [(a, *casa)]
            for k3 in range(3): chave += [(a + .8 * k3 + .34, lado * .062, 0), (a + .8 * k3 + .80, lado * .026, -.006)]      # vai pelo ar, volta arrastando
            fim = chave[-1][0]; chave += ([(fim + .30, 0, 0), (fim + .75, 0, 0)] if lado < 0 else []) ; chave += [(chave[-1][0] + .45, *casa)]
            for m, ((ta, xa, ya), (tb, xb, yb)) in enumerate(zip(chave, chave[1:])):
                on = (t >= ta) & (t < tb); g = s5((t - ta) / (tb - ta)); ar = not (m % 2 == 1 and m < 6) and (xa, ya) != (xb, yb)
                fx = np.where(on, xa + (xb - xa) * g, fx); fy = np.where(on, ya + (yb - ya) * g, fy); sobe = np.where(on, .015 * np.sin(np.pi * g) * ar, sobe); firme = firme & ~on
        P = np.stack([fx, fy, altura(fx, fy, 0) + sobe], -1)
        if i == 1: P[:, 2] = np.array([altura(a, b, c_) for a, b, c_ in zip(fx, fy, t)]) + sobe
        H = no((lado * QUADRIL[i][0], QUADRIL[i][1], -.010)); h = P - H; h[:, 2] = 0; h /= np.linalg.norm(h, axis=-1, keepdims=True)
        J = P + L3 * (np.cos(np.radians(16)) * cima - np.sin(np.radians(16)) * h); K = dobra(H, J, L1, L2, cima + .15 * h); J = K + (J - K) / np.linalg.norm(J - K, axis=-1, keepdims=True) * L2
        nrm = np.cross(h, cima); q = 'pata_' + nome + '_'; B = R.copy(); B[:, :3, 3] = H; poe(q + 'coxa', B)
        poe(q + 'mero', eixos(H, K, nrm)); B = R.copy(); B[:, :3, 3] = K; poe(q + 'carpo', B); poe(q + 'propodo', eixos(K, J, nrm)); poe(q + 'dactilo', eixos(J, P, nrm)); ponta[:, k] = P; apoio[:, k] = firme
    # pinças: a esquerda (E, à direita na imagem) leva a trouxa e deposita no buraco
    fundo = np.array([.006, .002, float(altura(.006, .002)) + .013]); leva = s5((t - 9.5) / 2.3) * (1 - s5((t - 12.7) / 1.3))
    for lado, nome in ((1, 'E'), (-1, 'D')):
        S = no((lado * .034, -.020, -.006)); alvo = no((.020, -.050, -.024) if lado > 0 else (-.027, -.049, -.029))
        if lado > 0: alvo = alvo * (1 - leva[:, None]) + fundo * leva[:, None] + np.stack([0 * t, -.012 * np.sin(np.pi * leva), .010 * np.sin(np.pi * leva)], -1)
        K = dobra(S, alvo, .032, .050, np.array([lado * 1., -.35, .55])); d = alvo - K; d /= np.linalg.norm(d, axis=-1, keepdims=True); T = K + d * .050; nrm = np.cross(d, np.array([0, -1., .2]))
        poe('pinca_%s_mero' % nome, eixos(S, K, nrm)); Pm = eixos(K, T, nrm); poe('pinca_%s_palma' % nome, Pm)
        abre = np.radians(9 + (26 * s5((t - 12.05) / .45) * (1 - s5((t - 13.6) / .8)) if lado > 0 else 0 * t)); D = np.zeros((N, 4, 4)); D[:, 0, 0] = D[:, 2, 2] = np.cos(abre); D[:, 0, 2] = np.sin(abre); D[:, 2, 0] = -np.sin(abre); D[:, 1, 1] = D[:, 3, 3] = 1; D[:, 0, 3], D[:, 2, 3] = .027, .006
        poe('pinca_%s_dedo' % nome, Pm @ D)
        if lado > 0:
            solta = int(np.searchsorted(t, 12.05)); M = Pm.copy(); M[:, :3, 3] = T + d * .004; M[solta:] = M[solta]; poe('provisao', M)
    return dict(qps=np.float64(qps), pecas=np.array(nomes), mundo=np.stack(mundo, 1), ponta=ponta.astype(np.float32), apoio=apoio)


if __name__ == '__main__':
    d = gera(float(sys.argv[2]) if len(sys.argv) > 2 else 120); np.savez_compressed(sys.argv[1], **d)
    v = np.linalg.norm(np.diff(d['ponta'], axis=0), axis=-1) * d['qps']; q = int(8 * d['qps'])
    print('quadros', len(d['mundo']), 'pecas', len(d['pecas']), 'ponta mais rapida no andar %.0f cm/s' % (v[:q].max() * 100), 'pata firme desliza no maximo %.3f mm' % (np.where(d['apoio'][1:q] & d['apoio'][:q - 1], v[:q - 1], 0).max() / d['qps'] * 1000))
