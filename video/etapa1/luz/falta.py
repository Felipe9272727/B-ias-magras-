"""falta.py <pasta com os vídeos baixados> [partes...]: confere o que já chegou e escreve o SO= da próxima sessão.     python3 falta.py partes P1 P2 P3 P4"""
import os, re, sys
T = dict(P1=(1, 120), P2=(121, 222), P3=(223, 342), P4=(343, 586), D2=(593, 900), D1=(1, 150), a=(1, 180), b=(181, 300)); tem = {n: set() for n in T}
for f in os.listdir(sys.argv[1]):
    m = re.fullmatch(r'(\w+?)_(\d{5})-(\d{5})\.mp4', f)
    if m and m[1] in T and os.path.getsize(f'{sys.argv[1]}/{f}') > 1000: tem[m[1]] |= set(range(int(m[2]), int(m[3]) + 1))
so = []
for n in sys.argv[2:] or [n for n in T if n != 'D1']:
    F = []
    for q in range(T[n][0], T[n][1] + 1):
        if q in tem[n]: continue
        if F and q == F[-1][1] + 1: F[-1][1] = q
        else: F.append([q, q])
    print(n, 'prontos', len(tem[n]), 'de', T[n][1] - T[n][0] + 1, file=sys.stderr)
    if F: so.append(n if F == [list(T[n])] else n + ':' + ','.join('%d-%d' % tuple(x) for x in F))
print('SO="%s"' % ' '.join(so))
