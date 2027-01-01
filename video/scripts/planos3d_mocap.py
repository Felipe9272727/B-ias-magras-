# laboratório da captura de movimento do polvo: esquerda = braços calculados, direita = curvas do vídeo real (não entra no filme)
exec(compile(open(os.path.join(AQUI, 'esp_mocap.py'), encoding='utf-8').read(), 'esp_mocap.py', 'exec'))
def _par(f1, f2, **k):
    a = polvo(tom=(1, 1, 1), rota=f1, perna=False, esc=.9, **k); b = polvo(tom=(1, 1, 1), rota=f2, perna=False, esc=.9, **k); a.fase = b.fase = .30; return a, b
def p_mc1():   # parado no fundo; no fim o da direita levanta um braço
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 3 or y > 2.2); a, b = _par([(1, -.80, 0, 262)], [(1, .80, 0, 262)]); capta(b, gesto={2: lambda q: vai(q, 110, 190)})
    CAM.append([(1, (-.10, -3.05, 1.45), (0, .02, .10), 36, 5.6), (D, (.10, -2.95, 1.40), (0, .02, .10), 36, 5.6)])
def p_mc2():   # solto na água e depois o jato, da esquerda para a direita
    lugar('fundo', pedras=8, livre=lambda x, y: abs(x) > 5 or y > 3); r = lambda x: [(1, x, 0, 2), (70, x + .03, 0, 2), (110, x + .28, 0, 2), (240, x + 1.75, 0, 2)]; a, b = _par(r(-1.75), r(-.02), nada=.62); capta(b)
    CAM.append([(1, (-.90, -3.0, 1.20), (-.90, 0, .62), 34, 5.6), (80, (-.86, -3.0, 1.20), (-.86, 0, .62), 34, 5.6), (112, (-.64, -2.95, 1.20), (-.64, 0, .62), 34, 5.6), (D, (.78, -2.9, 1.15), (.78, 0, .62), 34, 5.6)])
