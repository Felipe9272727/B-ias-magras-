"""Completa as marcas feitas a mao com o BootsTAPIR (google-deepmind/tapnet, Apache 2.0), para a frente e para tras.

Cada parte do corpo tem a sua janela ampliada, que anda junto com ela. uso: rastreio.py <trecho>...
Saida: <trecho>.json (formato do combinado), <trecho>_conf.csv e o bruto em <trecho>_bruto.npz
"""
import json
import sys
import time

import cv2
import numpy as np
import torch

import comum as C
import marcas as K

torch.set_num_threads(4)
LADO = 384          # lado da janela depois de ampliada
PISO = 0.30         # abaixo disto o ponto sai: visivel 0, sem coordenada
INI = time.time()


def modelo():
    from tapnet.torch import tapir_model
    e = torch.load(f'{C.PH}/bootstapir.pt', map_location='cpu', weights_only=True)
    m = tapir_model.TAPIR(pyramid_level=1)
    m.load_state_dict(e, strict=True)
    return m.eval().requires_grad_(False)


def caminho(pts, T):
    """centro e tamanho da janela de uma parte em todos os quadros, pelas marcas"""
    ts = sorted({t for p in pts for t, v in p.items() if v})
    caixas = []
    for t in ts:
        xy = np.array([p[t][:2] for p in pts if p.get(t)])
        caixas.append((*xy.min(0), *xy.max(0)))
    cx = np.array(caixas)
    c = np.c_[(cx[:, 0] + cx[:, 2]) / 2, (cx[:, 1] + cx[:, 3]) / 2]
    c = np.stack([np.interp(T, ts, c[:, i]) for i in (0, 1)], 1)
    g = np.array([1, 2, 3, 2, 1.0])                         # janela anda sem tranco
    c = np.stack([np.convolve(np.pad(c[:, i], 2, 'edge'), g / g.sum(), 'valid') for i in (0, 1)], 1)
    lado = float(np.clip(max((cx[:, 2] - cx[:, 0]).max(), (cx[:, 3] - cx[:, 1]).max()) + 190, 340, 900))
    return c, lado


@torch.inference_mode()
def rastreia(M, X, T, pts):
    """pts = lista de {tempo: marca}. Devolve, por ponto, lista de (quadro da marca, certeza, xy por quadro, visivel por quadro)"""
    c, lado = caminho(pts, T)
    z = LADO / lado
    V = np.empty((len(X), LADO, LADO, 3), np.uint8)
    for k in range(len(X)):
        A = np.float32([[z, 0, LADO / 2 - z * c[k, 0]], [0, z, LADO / 2 - z * c[k, 1]]])
        V[k] = cv2.warpAffine(X[k], A, (LADO, LADO), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    Q, dono = [], []
    for i, p in enumerate(pts):
        for t, v in sorted(p.items()):
            if v:
                k = int(round((t - T[0]) / (T[1] - T[0])))
                if 0 <= k < len(X):
                    Q.append((k, *((np.array(v[:2]) - c[k]) * z + LADO / 2)[::-1]))
                    dono.append((i, k, v[2]))
    v = torch.from_numpy(V).float().mul_(2 / 255).sub_(1)[None]
    s = M(v, torch.tensor(np.array(Q), dtype=torch.float32)[None], is_training=False, query_chunk_size=32)
    xy = s['tracks'][0].numpy().astype(np.float64)
    vis = (torch.sigmoid(-s['occlusion']) * torch.sigmoid(-s['expected_dist']))[0].numpy().astype(np.float64)
    xy = (xy - LADO / 2) / z + c[None]
    R = [[] for _ in pts]
    for j, (i, k, q) in enumerate(dono):
        R[i].append((k, q, xy[j], vis[j]))
    return R, lado


def consenso(idas, n, L, tau=7.0):
    """Cada marca da um palpite para todos os quadros; vale a media dos palpites que concordam, com mais peso para a marca mais perto.
    O erro da mao se divide entre as marcas vizinhas, e a ida que escorregou para outra pata fica de fora."""
    k = np.array([i[0] for i in idas])
    q = np.array([i[1] for i in idas])
    X = np.stack([i[2] for i in idas])                      # marcas x quadros x 2
    V = np.stack([i[3] for i in idas])
    V[np.arange(len(k)), k] = 1.0
    perto = q[:, None] * np.exp(-np.abs(np.arange(n)[None] - k[:, None]) / tau)
    W = perto * (V + 0.03)

    def junta(W):
        P = np.take_along_axis(X, W.argmax(0)[None, :, None], 0)[0]
        for volta in range(25):
            r = np.linalg.norm(X - P[None], axis=2)
            s = L * max(0.022, 0.09 * 0.8 ** volta)
            w = W / (1 + (r / s) ** 2) ** 2
            P = (w[..., None] * X).sum(0) / (w.sum(0)[:, None] + 1e-12)
        return P, 1 / (1 + (r / (0.035 * L)) ** 2)
    P, R = junta(W)
    c = (perto * V * R).sum(0) / (perto.sum(0) + 1e-12)
    d = np.abs(np.arange(n)[None] - k[:, None]).min(0)
    c = np.clip(c, 0, 1) * np.exp(-np.maximum(0, d - 6) / 12)
    # cada marca contra as outras: erro de mao ou pata trocada
    erro = []
    for j in range(len(k)):
        if len(k) > 2:
            W2 = W.copy()
            W2[j] = 0
            erro.append(float(np.linalg.norm(junta(W2)[0][k[j]] - X[j, k[j]])))
        else:
            erro.append(0.0)
    return P, c, erro


def fundo(X, T, dentro, quantos=40):
    """pontos parados no chao, seguidos por fluxo optico, e a homografia de cada quadro para o primeiro"""
    G = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in X]
    n, (H, W) = len(G), G[0].shape
    lk = dict(winSize=(25, 25), maxLevel=4, criteria=(3, 40, 0.005))
    M = [np.eye(3)]
    for k in range(1, n):
        m = np.where(dentro[k - 1], 0, 255).astype(np.uint8)
        P = cv2.goodFeaturesToTrack(G[k - 1], 1200, 0.005, 12, mask=m)
        P1, a, _ = cv2.calcOpticalFlowPyrLK(G[k - 1], G[k], P, None, **lk)
        P0, b, _ = cv2.calcOpticalFlowPyrLK(G[k], G[k - 1], P1, None, **lk)
        ok = (a[:, 0] & b[:, 0]).astype(bool) & (np.linalg.norm(P - P0, axis=2)[:, 0] < 0.5)
        A, inl = cv2.findHomography(P1[ok], P[ok], cv2.USAC_MAGSAC, 1.0, maxIters=5000)
        M.append(M[-1] @ (A / A[2, 2]))
    M = np.array([m / m[2, 2] for m in M])                  # quadro k -> primeiro quadro
    sai = []
    for s in np.linspace(0, n - 1, 6).round().astype(int):
        m = np.where(dentro[s], 0, 255).astype(np.uint8)
        P = cv2.goodFeaturesToTrack(G[s], 60, 0.02, 90, mask=m)
        if P is None:
            continue
        for p in P[:, 0]:
            tr = np.full((n, 2), np.nan)
            tr[s] = p
            for lado in (1, -1):
                q = p.reshape(1, 1, 2)
                k = s
                while 0 <= k + lado < n:
                    q1, a, _ = cv2.calcOpticalFlowPyrLK(G[k], G[k + lado], q, None, **lk)
                    k += lado
                    x, y = q1[0, 0]
                    if not a[0, 0] or not (8 < x < W - 8 and 8 < y < H - 8) or dentro[k][int(y), int(x)]:
                        break
                    previsto = cv2.perspectiveTransform(p.reshape(1, 1, 2).astype(np.float64), np.linalg.inv(M[k]) @ M[s])[0, 0]
                    if np.linalg.norm(previsto - q1[0, 0]) > 14:
                        break
                    tr[k] = q1[0, 0]
                    q = q1
            v = np.isfinite(tr[:, 0])
            if v.sum() >= min(12, n // 2):
                sai.append((int(v.sum()), tr))
    sai.sort(key=lambda a: -a[0])
    fica = []
    for c, tr in sai:                                       # espalhados pela tela e longos
        if all(np.nanmin(np.r_[np.linalg.norm(tr - o, axis=1), 1e9]) > 45 for o in fica):
            fica.append(tr)
        if len(fica) == quantos:
            break
    return fica, M


def apoio(P, c, M, fps, L):
    """'#' pata firme no chao, '.' no ar, '?' ponta fora da imagem ou duvidosa"""
    v = np.isfinite(P[:, 0]) & (c > 0.12)
    g = np.full_like(P, np.nan)
    for k in np.flatnonzero(v):
        g[k] = cv2.perspectiveTransform(P[k].reshape(1, 1, 2), M[k])[0, 0]
    n = len(P)
    vel = np.full(n, np.nan)
    for k in range(n):
        a, b = max(0, k - 1), min(n - 1, k + 1)
        if v[a] and v[b]:
            vel[k] = np.linalg.norm(g[b] - g[a]) * fps / (b - a) / L
    s = np.where(np.isnan(vel), '?', np.where(vel < 0.55, '#', '.'))
    for a, b in (('.', '#'), ('#', '.')):                   # um quadro solto nao conta
        for k in range(1, n - 1):
            if s[k] == a and s[k - 1] == b and s[k + 1] == b:
                s[k] = b
    return ''.join(s), vel


def um(trecho, MOD):
    cab, MK = K.le(trecho)
    nome, t0, t1 = cab['video'], float(cab['t0']), float(cab['t1'])
    fps = C.ficha(nome)[0]
    X, T = C.quadros(nome, t0, t1)
    n, H, W = len(X), *X.shape[1:3]
    idx = lambda t: int(round((t - T[0]) * fps))
    fe, fd = MK['casco_fe'], MK['casco_fd']
    par = [t for t in fe if fe[t] and fd.get(t)]
    L = float(cab['escala']) if not par else float(np.median([np.hypot(fe[t][0] - fd[t][0], fe[t][1] - fd[t][1]) for t in par]))
    print(f'{trecho}: {n} quadros {W}x{H} a {fps:.2f}, casco com {L:.0f} pixels de largura na imagem', flush=True)
    pontos, bruto, erros = {}, {}, []
    grupos = {'cabeca': K.PARTES['casco'] + K.PARTES['olho_E'] + K.PARTES['olho_D'], **{p: v for p, v in K.PARTES.items() if p[:5] in ('pata_', 'pinca')}}
    for g, nomes in grupos.items():
        com = [q for q in nomes if any(MK[q].values())]
        if com:
            a = time.time()
            R, lado = rastreia(MOD, X, T, [MK[q] for q in com])
            print(f'  {g:9s} janela {lado:.0f} px, {sum(len(r) for r in R)} consultas, {time.time() - a:.0f} s', flush=True)
        for q in nomes:
            if q not in com:
                pontos[q] = (np.full((n, 2), np.nan), np.zeros(n))
                continue
            r = R[com.index(q)]
            P, c, erro = consenso(r, n, L)
            # some da imagem: a confianca cai da ultima marca vista ate a marca em que sumiu, e e zero entre dois sumicos
            ch = sorted((idx(t), v is not None) for t, v in MK[q].items() if 0 <= idx(t) < n)
            for (a, va), (b, vb) in zip(ch[:-1], ch[1:]):
                f = np.arange(a, b + 1)
                if va and not vb:
                    c[f] *= np.clip((b - f) / max(1, b - a), 0, 1)
                elif vb and not va:
                    c[f] *= np.clip((f - a) / max(1, b - a), 0, 1)
                elif not va and not vb:
                    c[f] = 0
            for (a, va), fim in ((ch[0], range(0, ch[0][0] + 1)), (ch[-1], range(ch[-1][0], n))):
                if not va:
                    c[list(fim)] = 0
            fora = (P[:, 0] < 1) | (P[:, 0] > W - 2) | (P[:, 1] < 1) | (P[:, 1] > H - 2)
            c[fora] = 0
            P[c < PISO] = np.nan
            c[c < PISO] = 0
            pontos[q] = (P, c)
            bruto[q] = np.concatenate([np.stack([x[2] for x in r]), np.stack([x[3] for x in r])[..., None]], 2)
            erros += [(e, q, T[x[0]]) for e, x in zip(erro, r)]
    dentro = []
    for k in range(n):                                      # mancha do bicho, para nao pegar ponto nele
        v = np.array([p[k] for p, c in pontos.values() if np.isfinite(p[k, 0])], np.float32)
        m = np.zeros((H, W), np.uint8)
        if len(v) > 2:
            cv2.fillConvexPoly(m, cv2.convexHull(v).astype(np.int32), 255)
            m = cv2.dilate(m, np.ones((91, 91), np.uint8))
        dentro.append(m > 0)
    erros.sort(reverse=True)
    print(f'  marca contra as vizinhas: metade erra menos de {np.median([e[0] for e in erros]):.1f} px; conferir estas:')
    for e, q, t in erros[:45]:
        if e > 0.045 * L:
            print(f'    {q:24s} {t:.2f}  {e:.0f} px')
    F, M = fundo(X, T, dentro)
    print(f'  fundo: {len(F)} pontos, quadros por ponto de {min(int(np.isfinite(f[:, 0]).sum()) for f in F)} a {max(int(np.isfinite(f[:, 0]).sum()) for f in F)}')
    ap, velo = {}, {}
    for p in K.PATAS:
        ap[p], velo[p] = apoio(*pontos[f'{p}_ponta'], M, fps, L)
        print(f'  {p} {ap[p]}')
    nn = lambda v, d: None if not np.isfinite(v) else round(float(v), d)
    J = {'video': nome, 'autor': C.FONTES[nome].get('autor'), 'licenca': C.FONTES[nome].get('licenca'), 'pagina': C.FONTES[nome].get('pagina'), 'trecho': trecho,
         't0': round(float(T[0]), 4), 't1': round(float(T[-1]), 4), 'fps': round(fps, 4), 'largura': W, 'altura': H, 'frente': cab.get('frente'), 'nota': cab.get('nota'),
         'largura_casco_px': round(L, 1),
         'pontos': {q: [[nn(x, 1), nn(y, 1), int(cc >= PISO), round(float(cc), 2)] for (x, y), cc in zip(*pontos[q])] for q in K.NOMES},
         'fundo': [[[nn(x, 1), nn(y, 1)] if np.isfinite(x) else None for x, y in f] for f in F],
         'homografia': [[[float(f'{v:.9g}') for v in l] for l in m] for m in M],
         'apoio': ap}
    for fim in ('_cru.json', '.json'):
        json.dump(J, open(f'{C.SAIDA}/{trecho}{fim}', 'w'), separators=(',', ':'), ensure_ascii=False)
    import depois
    depois.um(trecho, f'{C.SAIDA}/{trecho}.json')        # marcas da mao, pontos impossiveis, apoio
    J = json.load(open(f'{C.SAIDA}/{trecho}.json'))        # o video mostra o json final, o mesmo que vai para o 3D
    np.savez_compressed(f'{C.SAIDA}/{trecho}_bruto.npz', T=T, **bruto)
    with open(f'{C.SAIDA}/{trecho}_conf.csv', 'w') as a:
        a.write('ponto,conf_media,conf_minima,quadros_sem_ponto\n')
        for q in K.NOMES:
            c = pontos[q][1]
            a.write(f'{q},{c.mean():.2f},{c.min():.2f},{int((c < PISO).sum())}\n')
    import confere
    confere.video(J, X)
    print(f'  pronto em {(time.time() - INI) / 60:.1f} min', flush=True)


if __name__ == '__main__':
    MOD = modelo()
    for a in sys.argv[1:]:
        um(a, MOD)
