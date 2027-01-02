"""etapas.py: lê o registro do Blender e diz quanto tempo cada quadro gastou em cada parte.  python3 etapas.py log.txt
entrega = passar a cena do Blender para o Cycles; monta = subir malhas e montar a árvore de raios; amostras = raios; limpeza = tirar ruído e gravar"""
import re, sys
Q, atual, soma = [], None, {}
def fase(s):
    if re.search(r'Sample \d|Path Tracing|Rendered \d', s): return 'amostras'
    if 'Denois' in s or 'Finished' in s: return 'limpeza'
    if 'Updating' in s or 'Building' in s or 'Loading' in s or 'Copying' in s: return 'monta'
    return 'entrega'
ant = None
for l in open(sys.argv[1], errors='ignore'):
    m = re.match(r'Fra:(-?\d+) .*?Time:(?:(\d+):)?(\d+):(\d+\.\d+) \|(.*)', l)
    if not m: continue
    t = int(m[2] or 0) * 3600 + int(m[3]) * 60 + float(m[4]); f = int(m[1]) + 1
    if ant is None or f != ant[0] or t < ant[1] - .5: Q.append([f, {}]); ant = (f, 0., 'entrega')
    d = Q[-1][1]; d[ant[2]] = d.get(ant[2], 0) + t - ant[1]; ant = (f, t, fase(m[5]))
for f, d in Q: print('ETAPAS quadro %d: ' % f + ', '.join('%s %.1f s' % (k, d.get(k, 0)) for k in ('entrega', 'monta', 'amostras', 'limpeza')))
