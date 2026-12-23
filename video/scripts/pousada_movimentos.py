# tira da Universal Animation Library (Quaternius, CC0) so os movimentos usados, a 30 quadros por segundo, e mede a passada
# uso: python3 pousada_movimentos.py <arquivo .gltf> <saida .json>
import json, sys, struct, base64, os, math
P = sys.argv[1]; g = json.load(open(P)); b = open(os.path.join(os.path.dirname(P), g['buffers'][0]['uri']), 'rb').read()
OSSOS = ['hips', 'spine.001', 'spine.002', 'spine.003', 'neck', 'head'] + [f'{o}.{l}' for l in 'LR' for o in ('shoulder', 'upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toe')]
CLIPES = ['Idle_Loop', 'Idle_Talking_Loop', 'Idle_Torch_Loop', 'Walk_Loop', 'Walk_Formal_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop', 'Crouch_Fwd_Loop', 'Crouch_Idle_Loop', 'Fixing_Kneeling', 'Interact', 'PickUp_Table', 'Hit_Chest', 'Hit_Head', 'Roll', 'Jump_Start', 'Jump_Loop', 'Jump_Land', 'Dance_Loop', 'Sitting_Idle_Loop', 'Sitting_Talking_Loop', 'Push_Loop', 'Death01', 'Sword_Attack']
def ler(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; assert a['componentType'] == 5126
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); x = struct.unpack_from('<%df' % (n * a['count']), b, o); return [x[k * n:k * n + n] for k in range(a['count'])]
N = g['nodes']; idx = {n.get('name'): i for i, n in enumerate(N)}; pai = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
def qm(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return (aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz)
def qv(q, v): x, y, z, w = q; t = (2*(y*v[2]-z*v[1]), 2*(z*v[0]-x*v[2]), 2*(x*v[1]-y*v[0])); return (v[0]+w*t[0]+y*t[2]-z*t[1], v[1]+w*t[1]+z*t[0]-x*t[2], v[2]+w*t[2]+x*t[1]-y*t[0])
def em(T, V, t, giro):
    if t <= T[0][0]: return V[0]
    if t >= T[-1][0]: return V[-1]
    lo, hi = 0, len(T) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if T[m][0] <= t: lo = m
        else: hi = m
    k = (t - T[lo][0]) / (T[hi][0] - T[lo][0]); A, B = V[lo], V[hi]
    if giro and sum(x*y for x, y in zip(A, B)) < 0: B = tuple(-x for x in B)
    r = [x + (y - x) * k for x, y in zip(A, B)]
    if giro: s = math.sqrt(sum(x*x for x in r)); r = [x / s for x in r]
    return tuple(r)
R = {'ossos': [], 'clipes': {}}
for o in OSSOS:
    i = idx['DEF-' + o]; p = N[pai[i]]['name'].replace('DEF-', ''); R['ossos'].append([o, p if p != 'root' else '', [round(v, 5) for v in N[i].get('translation', [0, 0, 0])], [round(v, 6) for v in N[i].get('rotation', [0, 0, 0, 1])]])
raiz = N[idx['root']]['rotation']
for nome in CLIPES:
    a = next(x for x in g['animations'] if x['name'] == nome); ch = {(c['target']['node'], c['target']['path']): a['samplers'][c['sampler']] for c in a['channels']}
    dur = max(g['accessors'][s['input']]['max'][0] for s in a['samplers']); n = max(2, round(dur * 30) + 1); dados = []; quadril = []; tab = {}
    for o in OSSOS:
        i = idx['DEF-' + o]; s = ch[(i, 'rotation')]; tab[o] = (ler(s['input']), ler(s['output']))
    s = ch[(idx['DEF-hips'], 'translation')]; hT, hV = ler(s['input']), ler(s['output']); pes = {'L': [], 'R': []}
    for k in range(n):
        t = dur * k / (n - 1); Q = {o: em(*tab[o], t, True) for o in OSSOS}; h = em(hT, hV, t, False)
        for o in OSSOS: dados += [max(-32767, min(32767, round(v * 32767))) for v in Q[o]]
        quadril += [round(v, 4) for v in h]
        for l in 'LR':
            q = qm(raiz, Q['hips']); p = qv(raiz, h)
            for o in (f'thigh.{l}', f'shin.{l}', f'foot.{l}', f'toe.{l}'): tr = N[idx['DEF-' + o]]['translation']; d = qv(q, tr); p = tuple(x + y for x, y in zip(p, d)); q = qm(q, Q[o])
            pes[l].append(p)
    passo = 0; ds = []
    for l in 'LR':
        base = min(p[1] for p in pes[l]); ds += [(pes[l][k][2] - pes[l][k + 1][2]) / (dur / (n - 1)) for k in range(n - 1) if pes[l][k][1] < base + 0.025 and pes[l][k + 1][1] < base + 0.025]
    ds.sort(); passo = ds[len(ds) // 2] if ds else 0
    R['clipes'][nome] = {'dur': round(dur, 4), 'n': n, 'passo': round(passo, 3), 'h': quadril, 'q': base64.b64encode(struct.pack('<%dh' % len(dados), *dados)).decode()}
    print('%-22s %.2fs %3d quadros | chao %.2f m/s | quadril y %.2f a %.2f, z %.2f a %.2f' % (nome, dur, n, passo, min(quadril[2::3]), max(quadril[2::3]), min(quadril[1::3]), max(quadril[1::3])))
json.dump(R, open(sys.argv[2], 'w'), separators=(',', ':')); print(os.path.getsize(sys.argv[2]) // 1024, 'KB')
