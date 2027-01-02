# contornos.py: abre a Cena A só com o bicho (sem areia, 1 min) e grava, para todos os quadros, onde está cada peça. Com isso a máscara do bicho e da sombra dele sai por conta, sem render
#   blender -b --python-exit-code 7 -P contornos.py -- cena=luz/cena_a.py mov=cenaA.npz corpo=taru_pronto_v1.blend fundo=0 folga=1 quadros=1-570        deixa $SAIDA/contornos.npz
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.join(os.path.dirname(AQ), 'luz', 'render.py'); fonte = open(ARQ).read().rstrip()
g = {'__name__': '__main__', '__file__': ARQ}; exec(compile(fonte[:-len('principal()')], ARQ, 'exec'), g); bpy, np, op = g['bpy'], g['np'], g['op']


def grava(cena, cams, qps, corpo, nomes, passo):
    ac = np.random.default_rng(3); P = []; nomes = set(nomes)
    for o in bpy.data.objects:
        if o.type != 'MESH' or not len(o.data.vertices) or not any(a.name in nomes for a in [o] + g['pais'](o)): continue
        v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); d = ac.normal(size=(60, 3)); P.append((o, v[np.unique((v @ d.T).argmax(0))]))          # os pontos mais para fora em 60 direções: é a casca convexa da peça
    Q = list(range(int(cams.PLANOS[0][1] * qps), int(round(cams.PLANOS[-1][2] * qps)))); M = np.empty((len(Q), len(P), 4, 4), np.float32)
    for i, f in enumerate(Q):
        cena.frame_set(f)
        for j, (o, _) in enumerate(P): M[i, j] = np.array(o.matrix_world)
    C = {n: [cams.camera(n, f / qps, corpo) for f in Q if a <= (f + 1e-6) / qps < b] for n, a, b in cams.PLANOS}; cam = np.array([list(c['pos']) + list(c['alvo']) + [c['mm']] + list(c['foco']) for n, _, _ in cams.PLANOS for c in C[n]], np.float64)
    np.savez_compressed(op['saida'] + '/contornos.npz', quadro=np.array(Q) + 1, nome=np.array([o.name for o, _ in P]), ponto=np.concatenate([v for _, v in P]).astype(np.float32), quantos=np.array([len(v) for _, v in P]), mundo=M, camera=cam, plano=np.array([n for n, _, _ in cams.PLANOS for _ in C[n]])); print('CONTORNOS', len(P), 'pecas', len(Q), 'quadros', flush=True)
g['conta_folga'] = grava; eval(compile('principal()', ARQ, 'exec'), g)
