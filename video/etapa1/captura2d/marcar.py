"""Imagens para marcar a mao, com regua. uso: marcar.py <video> <receita>...
receita = folha:t0:t1:passo:cols:lins:larg   folhas de quadros pequenos
        | regua:t0:t1:passo:x,y,l,a:zoom     quadro (ou recorte) ampliado com os numeros dos pixels"""
import sys

import comum as C

nome = sys.argv[1]
fps, W, H = C.ficha(nome)
print(nome, W, H, round(fps, 3))
for r in sys.argv[2:]:
    c = r.split(':')
    t0, t1, passo = map(float, c[1:4])
    X, t = C.quadros(nome, t0, t1 + 0.5 / fps, int(c[6]) if c[0] == 'folha' else None)
    k = max(1, round(passo * fps))
    if c[0] == 'folha':
        C.folha([(t[i], X[i]) for i in range(0, len(X), k)], int(c[4]), int(c[5]), f'{C.SAIDA}/folha_{t0:06.2f}', int(c[6]))
    else:
        corte = tuple(map(int, c[4].split(','))) if c[4] != '-' else (0, 0, W, H)
        for i in range(0, len(X), k):
            C.regua(X[i], corte, float(c[5]), f'{t[i]:.2f} s').save(f'{C.SAIDA}/regua_{t[i]:06.2f}_{corte[0]}_{corte[1]}.jpg', quality=80)
    print(r, len(X), 'quadros')
