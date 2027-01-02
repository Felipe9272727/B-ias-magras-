"""Desenha os ossos por cima do video real. uso: confere.py <arquivo.json>...   (folhas ampliadas: confere.py zoom:<parte>:<t0>:<t1>:<cada> arquivo.json)"""
import json
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

import comum as C
import marcas as K

COR = {'E1': (255, 70, 60), 'E2': (255, 150, 30), 'E3': (255, 225, 40), 'E4': (255, 120, 190), 'D1': (40, 120, 255), 'D2': (30, 210, 255), 'D3': (60, 255, 170), 'D4': (170, 110, 255)}


def cor(n):
    if n.startswith('pata_'):
        return COR[n[5:7]]
    if n.startswith('pinca_E'):
        return (255, 255, 255)
    if n.startswith('pinca_D'):
        return (190, 255, 90)
    return (255, 0, 255)


def desenha(im, J, k, z=1.0, dx=0.0, dy=0.0, nomes=None, grosso=3, fundo=True, rotulo=True):
    P = J['pontos']

    def pt(n):
        x, y, v, c = P[n][k]
        return None if x is None else ((int(round((x - dx) * z)), int(round((y - dy) * z))), c)
    if fundo:
        for f in J['fundo']:
            if f[k]:
                x, y = int((f[k][0] - dx) * z), int((f[k][1] - dy) * z)
                cv2.drawMarker(im, (x, y), (0, 255, 0), cv2.MARKER_TILTED_CROSS, 10, 1, cv2.LINE_AA)
    for a, b in K.OSSOS:
        if nomes and a not in nomes:
            continue
        pa, pb = pt(a), pt(b)
        if pa and pb:
            c = min(pa[1], pb[1])
            co = tuple(int(v * (0.45 + 0.55 * min(1, c * 1.4))) for v in cor(a))
            if grosso > 1:
                cv2.line(im, pa[0], pb[0], (0, 0, 0), grosso + 2, cv2.LINE_AA)
            cv2.line(im, pa[0], pb[0], co, grosso if c > 0.35 else max(1, grosso - 2), cv2.LINE_AA)
    for n in nomes or K.NOMES:
        p = pt(n)
        if p:
            cv2.circle(im, p[0], grosso + 1, (0, 0, 0), -1, cv2.LINE_AA)
            cv2.circle(im, p[0], grosso, cor(n) if p[1] > 0.35 else (150, 150, 150), -1, cv2.LINE_AA)
            if rotulo and n.endswith('_ponta') and n.startswith('pata'):
                cv2.putText(im, n[5:7], (p[0][0] + 6, p[0][1] + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
                cv2.putText(im, n[5:7], (p[0][0] + 6, p[0][1] + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, cor(n), 1, cv2.LINE_AA)
    return im


def escreve(im, s, x, y, t=0.6):
    cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, t, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, t, (255, 230, 60), 1, cv2.LINE_AA)


def video(J, X):
    """tempo real e depois quatro vezes mais devagar; e folhas com todos os quadros"""
    W, H, fps, n = 1280, 720, J['fps'], len(X)
    z = W / J['largura']
    H = int(round(J['altura'] * z / 2)) * 2
    Q = []
    for k in range(n):
        im = cv2.resize(X[k], (W, H), interpolation=cv2.INTER_AREA)
        desenha(im, J, k, z)
        escreve(im, f"{J['trecho']}  {J['t0'] + k / fps:.2f} s", 12, 26)
        l = '  '.join(p[5:] + ' ' + J['apoio'][p][k] for p in K.PATAS)
        escreve(im, l, 12, H - 14, 0.55)
        Q.append(im)
    cano = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}', '-i', '-', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                             f"{C.SAIDA}/ossos_{J['trecho']}.mp4"], stdin=subprocess.PIPE)
    for im in Q:
        cano.stdin.write(im.tobytes())
    for im in Q:
        for _ in range(4):
            cano.stdin.write(im.tobytes())
    cano.stdin.close()
    cano.wait()
    C.folha([(J['t0'] + k / fps, Q[k]) for k in range(n)], 3, 4, f"{C.SAIDA}/ossos_{J['trecho']}", 640)
    chao(J, X)


def chao(J, X):
    """o chao parado visto inteiro, com o caminho de cada ponta: pata firme tem de virar um montinho de pontos no mesmo grao de areia"""
    M = np.array(J['homografia'])
    n = len(X)
    W, H = J['largura'], J['altura']
    meio = np.linalg.inv(M[n // 2])
    M = np.array([meio @ m for m in M])
    q = np.concatenate([cv2.perspectiveTransform(np.float64([[[0, 0], [W, 0], [W, H], [0, H]]]), m)[0] for m in M])
    x0, y0 = np.clip(q.min(0), -1.3 * W, 0)[0], np.clip(q.min(0), -1.0 * H, 0)[1]
    x1, y1 = np.clip(q.max(0), W, 2.3 * W)[0], np.clip(q.max(0), H, 2.0 * H)[1]
    z = min(1940 / (x1 - x0), 1500 / (y1 - y0))
    A = np.array([[z, 0, -z * x0], [0, z, -z * y0], [0, 0, 1.0]])
    w, h = int((x1 - x0) * z), int((y1 - y0) * z)
    V = []
    for k in np.linspace(0, n - 1, min(n, 15)).round().astype(int):
        a = cv2.warpPerspective(X[k], A @ M[k], (w, h), flags=cv2.INTER_AREA).astype(np.float32)
        m = cv2.warpPerspective(np.full((H, W), 255, np.uint8), A @ M[k], (w, h))
        a[m < 250] = np.nan
        V.append(a)
    import warnings
    warnings.simplefilter('ignore')
    im = np.nan_to_num(np.nanmedian(np.stack(V), 0), nan=40).astype(np.uint8).copy()
    for p in K.PATAS:
        ant = None
        for k in range(n):
            x, y, v, c = J['pontos'][f'{p}_ponta'][k]
            if x is None:
                ant = None
                continue
            u = cv2.perspectiveTransform(np.float64([[[x, y]]]), A @ M[k])[0, 0]
            u = (int(u[0]), int(u[1]))
            if ant:
                cv2.line(im, ant, u, cor('pata_' + p[5:]), 1, cv2.LINE_AA)
            if J['apoio'][p][k] == '#':
                cv2.circle(im, u, 3, cor('pata_' + p[5:]), -1, cv2.LINE_AA)
            ant = u
        if ant:
            escreve(im, p[5:], ant[0] + 5, ant[1] + 5, 0.5)
    Image.fromarray(im).save(f"{C.SAIDA}/chao_{J['trecho']}.jpg", quality=86)


def perto(J, X, parte, ts, arq, lado=None, cols=4, tam=480):
    """recorte ampliado de uma parte, com os ossos finos, para achar ponto que escorregou"""
    nomes = K.PARTES[parte]
    fps = J['fps']
    ks = [int(round((t - J['t0']) * fps)) for t in ts]
    V = [[J['pontos'][n][k][:2] for n in nomes if J['pontos'][n][k][0] is not None] for k in ks]
    lado = lado or max([300] + [max(np.ptp(np.array(v), axis=0)) + 120 for v in V if v])
    ult = None
    Q = []
    for k, v in zip(ks, V):
        if v:
            v = np.array(v)
            ult = (v.min(0) + v.max(0)) / 2
        if ult is None:
            continue
        z = tam / lado
        A = np.float32([[z, 0, tam / 2 - z * ult[0]], [0, z, tam / 2 - z * ult[1]]])
        im = cv2.warpAffine(X[k], A, (tam, tam), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC)
        desenha(im, J, k, z, ult[0] - tam / 2 / z, ult[1] - tam / 2 / z, nomes, 1, False, False)
        Q.append((J['t0'] + k / fps, im))
    if Q:
        C.folha(Q, cols, cols, arq, tam)


if __name__ == '__main__':
    pede = [a for a in sys.argv[1:] if a.startswith('zoom:')]
    for arq in [a for a in sys.argv[1:] if not a.startswith('zoom:')]:
        J = json.load(open(f'{C.AQUI}/json/{arq}'))
        X, T = C.quadros(J['video'], J['t0'], J['t1'] + 0.5 / J['fps'])
        for p in pede:
            _, parte, a, b, cada = p.split(':')
            perto(J, X, parte, np.arange(float(a), float(b) + 1e-6, float(cada) / J['fps']), f"{C.SAIDA}/{J['trecho']}_{parte}_{float(a):.2f}")
        if not pede:
            video(J, X)
