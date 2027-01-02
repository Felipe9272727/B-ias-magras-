"""Só as mãos, das puxadas às alisadas, sem gravar quadro: python3 maos.py <esqueleto.json> <pasta do chao.py> <saida.npz> [começo fim voltas lados] [cameras_a.py]
Diz, por gesto: fundo, lugar e largura da parte que toca a areia, folga das juntas, o que o braço atravessa, a face que fecha (medidor do CHÃO) e como P4 vê o gesto.
O npz sai no formato da cena (quadro 0 = segundo 0; fora do trecho, parado)"""
import importlib.util, os, sys, time
import numpy as np
sys.path.insert(0, sys.argv[2])
import chao, planos, passos as ps, fundo_mao as fm, gesto as G, puxa
ti, tf, voltas = (float(x) for x in (sys.argv[4:7] or (10.7, 16.8, 6))); lados = sys.argv[7] if len(sys.argv) > 7 else 'ED'; t0 = time.time()
p = planos.plano('cenaA'); chao.usa('A'); esq = ps.Esqueleto(sys.argv[1]); A, p = ps.monta_cena(p, esq, chao.altura, chao.afunda(30.)); A.pl['so_maos'] = lados
k = np.arange(int(round(ti * 30)), int(round(tf * 30)) + 1) * 8 + A.n0; C = np.zeros((len(k), 4, 4)); C[:, :3, :3], C[:, :3, 3], C[:, 3, 3] = A.Rc[k], A.pos[k], 1
ang, _, pts, ap = ps.patas_ang(A, k); print('patas em %.0f s' % (time.time() - t0), flush=True)
for v in range(int(voltas) + 1):
    a2, er = ps.pincas_ang(A, k); M = esq.mundo(C, {**ang, **a2})
    if v == int(voltas) or not fm.acerta(A, k, C, esq, {**ang, **a2}, er, v): break
T, N = A.t[k], list(esq.nomes); print('mãos em %.0f s' % (time.time() - t0)); fm.confere(M, N, esq.p, 30., ti, p['nivel'], lados)
i0, n = int(round(ti * 30)), 571; J = np.clip(np.arange(n) - i0, 0, len(k) - 1)
ponta = np.stack([(lambda W, o: W[:, :3, :3] @ (np.array(o['ponta'], float) - np.array(o['pivo'], float)) + W[:, :3, 3])(M[:, N.index(f'pata_{q}_dactilo')], esq.p[f'pata_{q}_dactilo']) for q in ps.PATAS], 1)
D = dict(qps=30., pecas=np.array(N), mundo=M[J].astype(np.float32), ponta=ponta[J].astype(np.float32), apoio=ap[J], t0_valido=ti, t1_valido=tf); np.savez_compressed(sys.argv[3], **D)

# ---- o medidor do CHÃO e a câmera de P4
import mede_mao as mm
puxa.usa_andar(D, maos=True)
cam = None
if len(sys.argv) > 8:
    s_ = importlib.util.spec_from_file_location('cam', sys.argv[8]); cam = importlib.util.module_from_spec(s_); s_.loader.exec_module(cam)


def tapado(P, c, K):
    """quais pontos P a câmera c não vê, porque uma das cápsulas K (a, b, ra, rb) está no meio"""
    r = np.zeros(len(P), bool)
    for a, b, ra, rb in K:
        for s in np.linspace(0, 1, 7):
            q, R = a + (b - a) * s, ra + (rb - ra) * s; d = P - c; u = np.clip(((q - c) * d).sum(1) / (d * d).sum(1), 0, .985); r |= np.linalg.norm(c + d * u[:, None] - q, axis=1) < R
    return r


def capsulas(j):
    K = []
    for l in lados:
        K += [(x[:3], x[3:6], x[6], x[7]) for x in puxa.mao(l, j / 30.)]
        W = {q: M[j - i0, N.index(f'pinca_{l}_{q}')][:3, 3] for q in ('base', 'mero', 'carpo', 'palma')}
        K += [(W['mero'], W['carpo'], .0055, .0065), (W['carpo'], W['palma'], .0065, .0075)]
    return K


g_ = np.array([(x, y) for x in np.arange(-.026, .0261, .004) for y in np.arange(-.026, .0261, .004) if np.hypot(x, y) < .027]); COVA = np.c_[g_, np.asarray(chao.sem_cova(g_[:, 0], g_[:, 1])) + .001]
for l in lados:
    s, f = er[l]['serie'], er[l]['folga_junta']
    for modo, a, b, n_ in fm.janelas(l):
        q, g0, g1, c, _ = G.puxadas()[n_]; m0 = g0 + G.VAI * (g1 - g0); m = (T >= m0) & (T <= b)
        if not m.any(): continue
        L = mm.linha(c); R = []; linhas = []
        for t in np.linspace(g0, g1, 25):
            g = puxa.gesto(q, t); i = mm.mede(puxa.pa(g), g, L)
            if i['fundo'] > (-1.2 if modo == 'puxa' else 0.) or g['fase'] != 'arrasta' or not ti <= t <= tf: continue
            r = mm.mede(puxa.mao(l, t), g, L); R.append(r); linhas.append('%.2f: %.1f/%.0f/%.0f/%.0f%%' % (t, r['fundo'], r['lado'], r['atraso'], r['face']))
        K = np.flatnonzero(m); toca = np.array([fm.toca(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], {x: np.array(esq.p[f'pinca_{l}_{x}']['pivo'], float) for x in ('palma', 'dedo')}, fm.grade(p['nivel'])) for j in K])
        w = np.array([M[j, N.index(f'pinca_{l}_palma')][:3, :3] @ ps.mao(esq, l)[1] for j in K]); fi = np.degrees(np.arctan2(-w[:, 0] * ps.LADO[l], -w[:, 1])); cai = np.degrees(np.arcsin(w[:, 2]))
        txt = ''
        if cam:
            H, AR, FA = [], [], []
            for z_, j in enumerate(K):
                t = float(T[j]); cc = np.array(cam.camera('P4', t, None)['pos']); cap = capsulas(j + i0); H.append(tapado(COVA, cc, cap).mean()); d = np.array([*puxa.gesto(q, min(t, b))['rumo'], 0.]); d /= np.linalg.norm(d); c0 = np.array([toca[z_, 1], toca[z_, 2], .004]); lado_ = np.array([-d[1], d[0], 0])
                AR.append(1 - tapado(np.array([c0 + d * u + lado_ * v for u in (.010, .016, .022) for v in (-.008, 0., .008)]), cc, cap).mean()); nf = np.array([-np.cos(np.radians(fi[z_])) * ps.LADO[l], np.sin(np.radians(fi[z_])), 0.]); v_ = cc - c0; FA.append(float(nf @ v_ / np.linalg.norm(v_)))
            az = np.radians(298.); dir_ = np.array([-np.sin(az), np.cos(az)]); fun = -np.array([np.cos(az), np.sin(az)]); mv = np.array([*(toca[-1, 1:3] - toca[0, 1:3])]); txt = ' | P4: cova tapada %.0f%% (pior %.0f%%), areia à frente à vista %.0f%%, face virada para a câmera %.2f, anda na tela para %.0f graus (0 = direita, 90 = cima)' % (100 * np.mean(H), 100 * np.max(H), 100 * np.mean(AR), np.mean(FA), np.degrees(np.arctan2(mv @ fun * np.sin(np.radians(25)), mv @ dir_)))
        print('RESUMO gesto %d %s: folga %s pior %.0f; atravessa %.1f mm em %s; fi %.0f a %.0f; cai %.0f a %.0f; medidor: fundo %.1f a %.1f, atraso até %.0f, face média %.0f%% pior %.0f%%' % (n_ + 1, l, f[m].min(0).round().astype(int).tolist(), f[m].min(), s[m, 1].max(), sorted(set(s[m, 2].astype(int).tolist()) - {-1}), fi[0], fi[-1], cai.min(), cai.max(),
              min(r['fundo'] for r in R), max(r['fundo'] for r in R), max(abs(r['atraso']) for r in R), np.mean([r['face'] for r in R]), min(r['face'] for r in R)) + txt, flush=True)
        print('   hora: fundo/lado/atraso/face ', ' '.join(linhas))
        print('   contato mm:', ' '.join('%.2f:(%.0f,%.0f)' % (T[j], 1000 * x[1], 1000 * x[2]) for j, x in zip(K[::3], toca[::3])))
    print(l, 'erro mm / o que atrapalha / giro fora:', ' '.join('%.2f:%.0f/%d/%.0f' % (T[i], s[i, 0], s[i, 2], s[i, 3]) for i in range(0, len(T), 3)), flush=True)
print('tudo em %.0f s' % (time.time() - t0))
