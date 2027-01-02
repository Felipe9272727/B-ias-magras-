"""disputa.py log1.txt log2.txt ...: compara os quadros em que TODOS os processos estavam rendendo ao mesmo tempo.
entrega = Blender passando a cena ao Cycles; malha = preparar e copiar malhas; arvore = montar a árvore de raios no processador (na placa quem faz é a placa); areia = Python do quadro"""
import re, sys
def fases(arq):
    Q = {}; ant = None
    for l in open(arq, errors='ignore'):
        m = re.match(r'Fra:(-?\d+) .*?Time:(?:(\d+):)?(\d+):(\d+\.\d+) \|(.*)', l)
        if not m: continue
        f = int(m[1]); t = int(m[2] or 0) * 3600 + int(m[3]) * 60 + float(m[4]); s = m[5]
        k = 'amostra' if re.search(r'Sample \d|Path Tracing|Rendered \d|Denois|Finished', s) else 'arvore' if 'uilding' in s else 'malha' if 'Updating' in s or 'Copying' in s or 'Loading' in s or 'Waiting' in s else 'entrega'
        if ant and ant[0] == f and t >= ant[1] - .01: d = Q.setdefault(f + 1, {}); d[ant[2]] = d.get(ant[2], 0) + t - ant[1]
        ant = (f, t, k)
    return Q
R = []
for a in sys.argv[1:]:
    txt = open(a, errors='ignore').read(); L = [(float(t), int(q), float(s), float(ar)) for t, q, s, ar in re.findall(r'\[ *([\d.]+)\] QUADRO (\d+) \w+ ([\d.]+) s \(areia ([\d.]+)\)', txt)]; m = re.search(r'\[ *([\d.]+)\] CENA PRONTA: plano montado em ([\d.]+)', txt); R.append((a, L, fases(a), float(m[1]) if m else 0))
    if len(L) < 2: print('SEM QUADROS', a, txt[-400:])
R = [r for r in R if len(r[1]) > 1]
if R:
    ini = max(L[0][0] for _, L, _, _ in R); fim = min(L[-1][0] for _, L, _, _ in R); T = [(s, ar, F.get(q, {})) for _, L, F, _ in R for t, q, s, ar in L if t - s >= ini - .5 and t <= fim + .5]
    if not T: T = [(s, ar, F.get(q, {})) for _, L, F, _ in R for t, q, s, ar in L[1:]]; print('AVISO: pouca sobreposição, usei todos menos o primeiro')
    n = len(T); med = lambda f: sum(f(x) for x in T) / n
    print('RESULTADO processos %d | quadro %.2f s | areia %.2f | entrega %.2f | malha %.2f | arvore %.2f | janela %.2f | quadros contados %d | cena pronta em %s s' % (len(R), med(lambda x: x[0]), med(lambda x: x[1]), *(med(lambda x, k=k: x[2].get(k, 0)) for k in ('entrega', 'malha', 'arvore', 'amostra')), n, ' '.join('%.0f' % r[3] for r in R)))
