# laboratório do movimento do polvo: esquerda = antigo (calculado), direita = novo (artista + vídeo real). Não entra no filme
def _par(f1, f2, **k):
    a = polvo(tom=(1, 1, 1), rota=f1, perna=False, esc=.9, **k); b = polvo(tom=(1, 1, 1), rota=f2, perna=False, esc=.9, **k); a.duro = True; _confere([a, b]); return a, b
def p_mc1():   # parado no fundo
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 3 or y > 2.2); a, b = _par([(1, -.85, 0, 262)], [(1, .85, 0, 262)])
    CAM.append([(1, (-.10, -3.05, 1.45), (0, .02, .10), 34, 5.6), (D, (.10, -2.95, 1.40), (0, .02, .10), 34, 5.6)])
def p_mc2():   # solto na água e depois o jato, da esquerda para a direita
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 5 or y > 3); r = lambda x: [(1, x, 0, 2), (70, x + .03, 0, 2), (110, x + .28, 0, 2), (240, x + 1.75, 0, 2)]; a, b = _par(r(-1.75), r(-.02), nada=.62)
    CAM.append([(1, (-.90, -3.0, 1.20), (-.90, 0, .62), 34, 5.6), (80, (-.86, -3.0, 1.20), (-.86, 0, .62), 34, 5.6), (112, (-.64, -2.95, 1.20), (-.64, 0, .62), 34, 5.6), (D, (.78, -2.9, 1.15), (.78, 0, .62), 34, 5.6)])
def p_mc3():   # andando na direção da câmera, um pouco de lado: 0,8 em 4 segundos
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 4 or y > 3); r = lambda x: [(1, x, .55, 285), (D, x + .22, -.25, 285)]; a, b = _par(r(-.98), r(.78))
    CAM.append([(1, (-.10, -2.95, 1.05), (0, .45, .12), 32, 5.6), (D, (.14, -3.15, 1.0), (.12, -.15, .12), 32, 5.6)])
def _confere(zs):
    """mede nos quadros seguidos: maior salto de osso e quanto escorrega a ventosa e a ponta de quem está apoiado"""
    import atexit; an = {}; M = {z.b.arm.name: dict(salto=[0], ventosa=[0], ponta=[0], enterra=[0]) for z in zs}
    def f(q):
        for z in zs:
            o = z.arm.matrix_world; PB = z.arm.pose.bones; X = [[o @ PB[n].head for n in c] for c in z.cad]; p = an.get(z); an[z] = (q, X); r = M[z.b.arm.name]; r['enterra'].append(max(alt(v.x, v.y) - v.z for c in X for v in c) / z.esc)
            if not p or not .5 < q - p[0] < 1.5: continue
            r['salto'].append(max((a - b).length for A, B in zip(X, p[1]) for a, b in zip(A, B)) / z.esc); v = getattr(z, '_viva', None)
            if v and not z.nada:
                for k in range(8):
                    F = z.__dict__['_viva']; f0, f1 = F.fase(p[0]) * F.a[k] + F.of[k], F.fase(q) * F.a[k] + F.of[k]
                    if math.floor(f0) == math.floor(f1) and f1 % 1 < F.ap[k]: i = int(round(.6 * len(X[k]))); r['ventosa'].append((X[k][i] - p[1][k][i]).length / z.esc); r['ponta'].append((X[k][-1] - p[1][k][-1]).length / z.esc)
    PRESOS.append(f); atexit.register(lambda: [print('MEDE', n, {a: (round(max(b), 4), round(sum(b) / len(b), 4)) for a, b in r.items()}, flush=True) for n, r in M.items()])
