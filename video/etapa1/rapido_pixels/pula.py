# pula.py <contornos.npz> [salto=24] [erro=1.0] [maior=4]      diz quais quadros precisam ser renderizados e quais a rede pode inventar sem o bicho saltar: um quadro só é pulado se nenhuma peça anda mais que `salto` pixels entre os dois renderizados e se o caminho entre eles é reto (erro em pixels)
# parado=16: onde nenhuma peça anda mais que `quieto` pixels por quadro (descontada a câmera), basta um inteiro a cada 16 e o paisagem.py faz o resto pela profundidade
# sai uma linha quadros=... por plano, pronta para o render.py. A cena continua em 30 por segundo com 180 graus: o obturador do quadro renderizado NÃO muda
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mascara as M
o = dict(salto='24', erro='1.0', maior='4', parado='16', quieto='.15'); o.update(a.split('=', 1) for a in sys.argv[2:]); T, E, G = float(o['salto']), float(o['erro']), int(o['maior']); B = M.Bicho(sys.argv[1]); R = {}
fixos = []                                                   # alguns pontos do chão: a câmera também conta
def compacta(L):
    s, i = [], 0
    while i < len(L):
        j = i
        while j + 1 < len(L) and L[j + 1] == L[j] + 1: j += 1
        s.append(str(L[i]) if i == j else f'{L[i]}-{L[j]}'); i = j + 1
    return ','.join(s)
for pl in dict.fromkeys(B.plano):
    Q = [k for k, p in zip(sorted(B.q), B.plano) if p == pl]; S = []; meio = B.camera(Q[len(Q) // 2]); X, Y = np.meshgrid(np.linspace(0, 1920, 9), np.linspace(360, 1080, 5)); chao = meio.chao(X, Y).reshape(-1, 3)
    for k in Q: P = np.concatenate([v[::5] for v in B.pontos(k)] + [chao]); x, y, _ = B.camera(k).tela(P); S.append(np.stack([x, y], 1))
    mexe = [0.]                                              # quanto as peças andam de um quadro para o outro com a câmera do mesmo quadro
    for k, n in zip(Q, Q[1:]): c = B.camera(n); u, v, _ = c.tela(np.concatenate([w[::5] for w in B.pontos(k)])); x, y, _ = c.tela(np.concatenate([w[::5] for w in B.pontos(n)])); mexe.append(float(np.hypot(x - u, y - v).max()))
    mexe = np.array(mexe); S = np.array(S); fora = (S[..., 0] < -60) | (S[..., 0] > 1980) | (S[..., 1] < -60) | (S[..., 1] > 1140); L, i, fundo = [0], 0, 0
    while i < len(Q) - 1:
        q = 0
        while i + q < len(Q) - 1 and q < int(o['parado']) and mexe[i + q + 1] < float(o['quieto']): q += 1
        if q > G: fundo += q - 1; i += q; L.append(i); continue
        for s in range(min(G, len(Q) - 1 - i), 0, -1):
            if s == 1: break
            v = ~(fora[i] & fora[i + s]); salto = np.hypot(*(S[i + s] - S[i])[v].T).max(); reta = max(np.hypot(*(S[i + j] - S[i] * (1 - j / s) - S[i + s] * j / s)[v].T).max() for j in range(1, s))
            if salto < T and reta < E: break
        i += s; L.append(i)
    R[pl] = [Q[i] for i in L]; print(f'{pl}: renderizar {len(L)} de {len(Q)} ({100 * len(L) / len(Q):.0f}%), {len(Q) - len(L) - fundo} pela rede e {fundo} pela profundidade   quadros={compacta(R[pl])}')
json.dump(R, open(os.path.join(os.environ.get('SAIDA', '.'), 'pula.json'), 'w'))
