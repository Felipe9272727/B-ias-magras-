"""Pele do polvo presa direito: no modelo, a pele perto da boca salta da cabeça para o meio dos braços e rasga quando o braço abre. Aqui os pesos da raiz dos braços são refeitos por distância, sem salto: a membrana estica lisa."""
def costura(E):
    import bmesh
    BR_ = [n for n, _ in Octo.BR]; bo = E.arm.data.bones; M0 = E.arm.matrix_world; CAB = 'Bone004_02'; A = []
    for n in BR_:
        k = bo[n]; L = [k]
        while k.children: k = k.children[0]; L.append(k)
        P = np.array([tuple(M0 @ b.head_local) for b in L[:12]], np.float32); S = np.concatenate([[0], np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))]); A.append(([b.name for b in L[:12]], P, S))
    C = sum((M0 @ bo[n].head_local for n in BR_), Vector()) / 8; C = np.array(C, np.float32); print('RAIZ dos braços:', [[round(float(x), 3) for x in a[2][[1, 2, 4, 6, 9]]] for a in A[:2]], 'C', C.round(3).tolist(), flush=True)
    liso_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); tot = 0
    for o in E.mal:
        me = o.data; nV = len(me.vertices); co = np.empty(nV * 3, np.float32); me.vertices.foreach_get('co', co); W = np.array(o.matrix_world, np.float32); co = co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
        D, X = [], []
        for nomes, P, S in A:
            melhor = np.full(nV, 1e9, np.float32); arco = np.zeros(nV, np.float32)
            for j in range(len(P) - 1):
                u = P[j + 1] - P[j]; l2 = float(u @ u) + 1e-12; t = np.clip(((co - P[j]) @ u) / l2, 0, 1); d = np.linalg.norm(co - P[j] - t[:, None] * u, axis=1); m = d < melhor; melhor[m] = d[m]; arco[m] = S[j] + t[m] * math.sqrt(l2)
            D.append(melhor); X.append(arco)
        D, X = np.array(D), np.array(X); perto = D.argmin(0); i_ = np.arange(nV); s9 = np.array([a[2][9] for a in A])[perto]; s6 = np.array([a[2][6] for a in A])[perto]; x = X[perto, i_]; usa = (D[perto, i_] < .16) & (x < s9)
        novo = 1 - liso_(x, s6, s9); w = (1 / (D + .004)) ** 5; w /= w.sum(0); w[w < .03] = 0; w /= w.sum(0)
        gi = {g.index: g.name for g in o.vertex_groups}; ig = {g.name: g.index for g in o.vertex_groups}
        for n in [CAB] + [n for a in A for n in a[0]]:
            if n not in ig: ig[n] = o.vertex_groups.new(name=n).index
        b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); dl = b.verts.layers.deform.verify(); iC = ig[CAB]; cent = [(a[2][:-1] + a[2][1:]) / 2 for a in A]
        for v in np.nonzero(usa)[0].tolist():
            dv = b.verts[v][dl]; velho = dict(dv.items()); al = velho.get(iC, 0) / (sum(velho.values()) + 1e-9); z = co[v, 2] - C[2]
            if al > .6 and z > .07: continue   # manto, olhos e sifão ficam na cabeça
            alto_ = 1 - float(liso_(z, .025, .07)) if al > .6 else 1; R = {}; f = float(novo[v])
            for a in range(8):
                wa = float(w[a, v])
                if wa <= 0: continue
                nomes, P, S = A[a]; xa = float(X[a, v]); h = float(liso_(xa, S[1], S[4])) * alto_; R[iC] = R.get(iC, 0) + wa * (1 - h)
                if h > 0:
                    c = cent[a]; k = int(np.searchsorted(c, xa)) - 1
                    if k < 0: k0, k1, t = 0, 0, 0
                    elif k >= len(c) - 1: k0 = k1 = len(c) - 1; t = 0
                    else: k0, k1 = k, k + 1; t = float((xa - c[k]) / (c[k + 1] - c[k] + 1e-9))
                    for kk, tt in ((k0, 1 - t), (k1, t)):
                        if tt > 0: g = ig[nomes[kk]]; R[g] = R.get(g, 0) + wa * h * tt
            if f < 1:
                sv_ = sum(velho.values()) + 1e-9
                for g in R: R[g] *= f
                for g, p_ in velho.items(): R[g] = R.get(g, 0) + p_ / sv_ * (1 - f)
            dv.clear()
            for g, p_ in R.items():
                if p_ > .004: dv[g] = p_
            tot += 1
        b.to_mesh(me); b.free(); me.update()
    print('PELE do polvo: pesos refeitos em', tot, 'pontos', flush=True)
