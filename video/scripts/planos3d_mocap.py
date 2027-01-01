# laboratório da captura de movimento do polvo: esquerda = braços calculados, direita = curvas do vídeo real (não entra no filme)
exec(compile(open(os.path.join(AQUI, 'esp_mocap.py'), encoding='utf-8').read(), 'esp_mocap.py', 'exec'))
def _par(f1, f2, **k):
    a = polvo(tom=(1, 1, 1), rota=f1, perna=False, esc=.9, **k); b = polvo(tom=(1, 1, 1), rota=f2, perna=False, esc=.9, **k); a.fase = b.fase = .30; return a, b
def p_mc1():   # parado no fundo; no fim o da direita levanta um braço
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 3 or y > 2.2); a, b = _par([(1, -.80, 0, 262)], [(1, .80, 0, 262)]); capta(b, gesto={0: lambda q: vai(q, 110, 190)})
    CAM.append([(1, (-.10, -3.05, 1.45), (0, .02, .10), 40, 5.6), (D, (.10, -2.95, 1.40), (0, .02, .10), 40, 5.6)])
def p_mc2():   # solto na água e depois o jato
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 4 or y > 3); r = lambda x: [(1, x, 0, 100), (70, x, .04, 100), (110, x, .30, 100), (240, x, 1.75, 100)]; a, b = _par(r(-.85), r(.85), nada=.62); capta(b)
    CAM.append([(1, (1.9, -2.7, 1.25), (0, .05, .62), 36, 5.6), (80, (1.9, -2.6, 1.25), (0, .15, .62), 36, 5.6), (D, (2.3, -1.15, 1.2), (0, 1.55, .62), 36, 5.6)])
