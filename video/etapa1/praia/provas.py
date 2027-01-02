"""Rende a praia para conferir.  uso (depois de --): foto <camera> <t,t,..> <largura> <amostras> [detalhe]
   tira <camera> <t0> <t1> <n> <largura> <amostras> <parte> <partes> [detalhe]"""
import bpy, sys, os, time, resource
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import numpy as np, praia
A = sys.argv[sys.argv.index('--') + 1:]; S = os.environ['SAIDA']
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
c = bpy.context.scene; t0 = time.time()
if A[0] == 'foto': cam, T, larg, am = A[1], [float(v) for v in A[2].split(',')], int(A[3]), int(A[4]); det = float(A[5]) if len(A) > 5 else 1.
else: cam = A[1]; a, b, n = float(A[2]), float(A[3]), int(A[4]); larg, am, k, m = (int(v) for v in A[5:9]); T = list(np.round(np.linspace(a, b, n), 4))[k::m]; det = float(A[9]) if len(A) > 9 else 1.
P = praia.monta(c, cam, det); praia.ajusta_render(c, P, larg, larg * 9 // 16, am, guarda=len(T) > 1); mm = time.time() - t0; r = c.render; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94; L = [f'{cam} {larg} px {am} amostras detalhe {det}: montar {mm:.0f} s']
for t in T:
    d = P.atualiza(t); t1 = time.time(); r.filepath = f'{S}/{cam}_{t:06.3f}.jpg'; bpy.ops.render.render(write_still=True); L.append(f't={t:.3f} prepara {d:.1f} s, rende {time.time() - t1:.1f} s, bolhas {P.n_bolhas}, memoria {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:.1f} GB'); print('##', L[-1], flush=True)
open(f'{S}/medida_{cam}_{T[0]:.2f}.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
