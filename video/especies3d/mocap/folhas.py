"""folhas de conferência: marcas à mão sobre os quadros-chave e amostras do vídeo com as curvas por cima"""
import sys, ast, cv2, numpy as np
sys.path.insert(0, 'video/scripts')
fonte = open('video/scripts/esp_mocap_rastreio.py', encoding='utf-8').read(); corte = fonte.index('TRECHOS = {'); ini = fonte.index('def marca(')
G = {'np': np}; exec(fonte[ini:corte], G)
def quadros(a):
    c = cv2.VideoCapture(a); L = []
    while True:
        ok, im = c.read()
        if not ok: return L
        L.append(im)
def folha(nome, ims, col, larg):
    h = round(ims[0].shape[0] * larg / ims[0].shape[1]); ims = [cv2.resize(i, (larg, h), interpolation=cv2.INTER_AREA) for i in ims]
    while len(ims) % col: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(nome, np.vstack([np.hstack(ims[i:i + col]) for i in range(0, len(ims), col)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
COR = [(55, 225, 255), (230, 100, 255), (75, 255, 100), (255, 180, 40), (60, 80, 255), (250, 245, 40), (255, 100, 125), (255, 255, 255), (140, 230, 100)]
for nome, M in (('vidro', G['VIDRO']), ('jato', G['JATO'])):
    V = quadros(nome + '.mp4'); print(nome, len(V), V[0].shape); L = []; nomes = sorted({b for g in M.values() for b in g})
    for k, g in M.items():
        im = V[min(k, len(V) - 1)].copy()
        for b, (p, q) in g.items():
            c = COR[nomes.index(b) % len(COR)]; cv2.polylines(im, [np.int32(p)], False, c, 2, cv2.LINE_AA); cv2.circle(im, tuple(np.int32(p[0])), 6, c, -1); cv2.putText(im, b, tuple(int(v) for v in p[len(p) // 2]), 0, .6, (0, 0, 0), 4); cv2.putText(im, b, tuple(int(v) for v in p[len(p) // 2]), 0, .6, c, 2)
        cv2.putText(im, f'marca {k}', (10, 30), 0, .9, (255, 255, 255), 2); L.append(im)
    for i in range(0, len(L), 6): folha(f'saida/marcas_{nome}_{i // 6}.jpg', L[i:i + 6], 3, 620)
    for a, b, p in (((52, 204, 13),) if nome == 'vidro' else ((170, 245, 6),)): folha(f'saida/cru_{nome}.jpg', [V[i] for i in range(a, min(b, len(V)), p)], 4, 460)
    try: C = quadros(f'confere_{nome}.mp4')
    except Exception: C = []
    if C:
        ix = list(range(12, len(C), 20 if nome == 'vidro' else 13))
        for i in range(0, len(ix), 6): folha(f'saida/rastreio_{nome}_{i // 6}.jpg', [C[j] for j in ix[i:i + 6]], 3, 620)
