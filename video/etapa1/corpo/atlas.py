# atlas.py <membros> <closes: sim/nao>: separa as patas pedidas, mostra as pecas em cores e as juntas em close
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import separa as sp, vista as vt
from vista import BVHTree
quais = argumentos()[0].split(','); closes = argumentos()[1] == 'sim'
z = np.load(PH + '/corpo_base_v0.npz'); k = ~z['pelo'].astype(bool)
B = sp.Bicho(z['V'].astype(float), z['F'].astype(int)[k], z['U'].astype(float)[k], z['M'].astype(int)[k], diz); diz('pronto para cortar')
sp.patas(B, [q for q in quais if q.startswith('pata')]); sp.pincas(B, [q for q in quais if q.startswith('pinca')])
imgs = vt.prepara_cena(); res = {}
for m in quais:
    SG = sp.segs(m); ids = [B.nomes.index('%s_%s' % (m, s)) for s in SG]; f = np.isin(B.nome, ids)
    P = B.V[np.unique(B.F[f])]; cen = (P.min(0) + P.max(0)) / 2; q = P - P.mean(0); l, v = np.linalg.eigh(q.T @ q)
    perto = (np.linalg.norm(B.V[B.F[:, 0]] - cen, axis=1) < .075); g = np.zeros(len(B.F), int)
    for i, n in enumerate(ids): g[B.nome == n] = i + 1
    usa = f | (perto & (B.nome == 0) & (np.linalg.norm(B.V[B.F[:, 0]] - B.V[np.unique(B.F[B.nome == ids[4]])].mean(0), axis=1) < .012))
    o = vt.objeto('cor_' + m, B.V, B.F[usa], B.U[usa], B.M[usa], imgs, g[usa]); tam = float(np.ptp(q @ v, axis=0).max() * 1.06)
    folha(vt.quatro(m, o, cen, v[:, 2], tam, legenda='vermelho %s, azul %s, verde %s, amarelo %s, roxo %s' % tuple(SG)), 2, 'pecas_' + m, 1900, 86); bpy.data.objects.remove(o)
    res[m] = {}
    for i, s in enumerate(SG):
        ls = B.linha('%s_%s' % (m, s), sp.depois(m, i))
        L = B.V[ls[0]]; c = L.mean(0); w = np.linalg.svd(L - c)[2]; fs = B.nome == ids[i]; cf = B.V[np.unique(B.F[fs])].mean(0); n = w[2] * np.sign(w[2] @ (cf - c)); r = np.abs((L - c) @ w.T).max(0)
        ar = np.linalg.norm(np.cross(B.V[B.F[fs][:, 1]] - B.V[B.F[fs][:, 0]], B.V[B.F[fs][:, 2]] - B.V[B.F[fs][:, 0]]), axis=1).sum() / 2
        res[m][s] = dict(centro=(c * 1000).round(2).tolist(), normal=n.round(4).tolist(), largo=w[0].round(4).tolist(), fino=w[1].round(4).tolist(), meia_largura=(r * 1000).round(2).tolist(), volta=round(sp.comprimento(B.V, ls[0]) * 1000, 1), lacos=[len(x) for x in ls], faces=int(fs.sum()), area_mm2=round(ar * 1e6, 1), centro_peca=(cf * 1000).round(2).tolist())
        print('JUNTA', m, s, json.dumps(res[m][s]))
    if closes:
        mapa = {}; o = vt.objeto('foto_' + m, B.V, B.F[usa], B.U[usa], B.M[usa], imgs); bvh = BVHTree.FromPolygons(B.V.tolist(), B.F[usa].tolist())
        o2 = None
        for i, s in enumerate(SG):
            d = res[m][s]; c = np.array(d['centro']) / 1000
            if i >= (3 if m[:4] == 'pata' else 2) and o2 is None:   # raiz: mostra com o corpo em volta
                o.hide_render = True; u2 = (np.linalg.norm(B.V[B.F[:, 0]] - c, axis=1) < (.03 if m[:4] == 'pata' else .045)) & (f | (B.nome == 0)); o2 = vt.objeto('raiz_' + m, B.V, B.F[u2], B.U[u2], B.M[u2], imgs); bvh = BVHTree.FromPolygons(B.V.tolist(), B.F[u2].tolist())
            lin = [((255, 60, 255) if j == i else (60, 255, 255), x) for j, t in enumerate(SG) for x in B.linha('%s_%s' % (m, t), sp.depois(m, j))[:3]]
            folha(vt.oito('%s %s' % (m, s), bvh, c, d['normal'], .022 if m[0:4] == 'pata' else (.026, .036, .036, .034, .034)[i], lin, B.V, mapa=mapa), 4, 'junta_%s_%s' % (m, s), 1920, 88); diz('close', s)
        vt.grava_mapa('mapa_' + m, mapa)
json.dump(res, open(SA + '/juntas_medidas.json', 'w'), indent=1); diz('fim')
