"""refeitos.py log.txt: que malhas o Blender reenviou ao Cycles em cada quadro (linhas Synchronizing object)"""
import re, sys, collections
Q = []; ant = None
for l in open(sys.argv[1], errors='ignore'):
    m = re.match(r'Fra:(-?\d+) .*?Time:(?:(\d+):)?(\d+):(\d+\.\d+) \|(.*)', l)
    if not m: continue
    t = int(m[2] or 0) * 3600 + int(m[3]) * 60 + float(m[4]); f = int(m[1]) + 1; s = m[5]
    if ant is None or f != ant[0] or t < ant[1] - .5: Q.append((f, [], []))
    ant = (f, t); k = re.search(r'Synchronizing object \| (.*)', s); k and Q[-1][1].append(k[1].strip()); k = re.search(r'Updating Geometry BVH (.*?) (\d+)/(\d+)', s); k and Q[-1][2].append((k[1], int(k[3])))
for f, L, B in Q:
    c = collections.Counter(re.sub(r'[._]?\d+.*$', '', n) for n in L); print('quadro', f, 'reenviadas', len(L), dict(c.most_common(40)))
    print('   arvores refeitas:', max([b[1] for b in B] or [0]), [b[0] for b in B][:8])
