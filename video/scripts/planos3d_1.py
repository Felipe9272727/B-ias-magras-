# a cena que vende o filme: a asa na nevasca do ano 400, em cinco tomadas (reunião 6)
def p_06e():   # cai um caranguejo; três vultos; o da faixa vê e decide; a asa baixa; o tremor passa; um velho vai embora pelo outro lado
    lugar('praia', 'nevasca', pedras=18); A, B_, C_, E_ = D * .20, D * .36, D * .50, D * .84; q_ = lambda u: int(D * u)
    o = pinguim(.10, .95, 262, 1.55, faixa=True, rota=[(1, .9, 5.6, 255), (A, .55, 3.3, 255), (B_, .12, .98, 262), (D, .10, .95, 262)], faz=[('abriga', int(C_), .62)]); u = pinguim(1.55, 1.55, 240, 1.45, rota=[(1, 2.4, 6.8, 250), (A, 2.1, 4.4, 250), (B_ + 24, 1.55, 1.60, 240), (D, 1.50, 1.55, 240)], faz=[('abriga', int(C_ + 42), .58)]); t_ = pinguim(-1.60, 2.25, 292, 1.42, rota=[(1, -1.2, 7.4, 275), (A, -1.4, 5.0, 278), (B_ + 46, -1.60, 2.3, 292), (D, -1.55, 2.2, 292)], faz=[('abriga', int(C_ + 88), .6)])
    c1 = caranguejo(-.32, -.42, 262, .74, clara=True, frio=.40, rota=[(1, -.62, -.44, 262), (q_(.09), -.40, -.42, 262), (q_(.62), -.40, -.42, 258), (q_(.80), -.08, .30, 250)], faz=[('doente', q_(.10), .6, 3)]); tomba(c1, [(1, 0), (q_(.085), 0), (q_(.125), 27), (q_(.155), 13), (q_(.185), 30), (q_(.50), 30), (q_(.60), 0)])   # tenta andar, a perna cede, tenta de novo, cai
    c2 = caranguejo(.46, .25, 205, .60, clara=True, frio=.36, base='doente'); c3 = caranguejo(1.05, -.25, 175, .62, clara=True, frio=.36, base='doente', rota=[(1, 1.05, -.25, 262), (q_(.66), 1.05, -.25, 255), (E_ - 4, .50, -.02, 245)]); caranguejo(-1.15, .20, 290, .56, clara=True, frio=.36, base='doente')
    velho = caranguejo(2.0, -1.0, 262, .64, clara=True, frio=.40, rota=[(1, 2.0, -1.0, 262), (E_ + 42, 2.0, -1.0, 262), (D + 90, 3.3, -1.5, 275)], faz=[('larga', int(E_ + 6), 1.1)]); concha(1.72, -1.30, .15, 40, orvalho=True)
    for z, fr in ((c1, 1.6), (c2, 1.3), (c3, 1.3)): z.frio = fr; cada(lambda q, z=z, fr=fr: setattr(z, 'frio', fr * (1 - .85 * vai(q, D * .66, D * .82))))   # debaixo da asa o tremor passa
    o.olhe = [(1, None), (int(A), c1), (int(B_ + 50), u), (int(B_ + 84), c1), (int(E_), c2)]; u.olhe = [(int(B_), o), (int(B_ + 75), c3)]; t_.olhe = [(int(B_), o), (int(B_ + 110), c1)]; o.sacode = [int(B_ + 8)]
    [peixe(x, y, .22, g, seco=True) for x, y, g in ((.10, -.62, 20), (.30, -.72, 75))]
    camera([(1, (-1.25, -1.75, .17), (-.45, -.20, .17), 46, 3.2), (A, (-1.10, -1.72, .16), (-.34, .10, .24), 46, 3.2)],   # o frio
           [(A + 1, (-.30, -2.60, .55), (.25, 1.5, .62), 62, 4), (B_, (-.22, -2.45, .52), (.15, 1.0, .72), 58, 4)],   # a chegada
           [(B_ + 1, (-.75, -.95, 1.02), (.10, .90, 1.12), 62, 4), (C_, (-.62, -.85, .98), (.08, .88, 1.05), 66, 4)],   # a decisão, no rosto
           [(C_ + 1, (-1.95, -2.35, .42), (.12, .55, .52), 36, 4), (E_, (-1.35, -2.15, .34), (.10, .50, .42), 40, 4)],   # o abrigo
           [(E_ + 1, (1.0, -3.0, .42), (1.75, -.75, .20), 44, 4), (D, (1.35, -2.95, .46), (2.05, -.60, .30), 46, 4)])   # o velho vai embora
