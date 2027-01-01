# MATERIAL: mod:rock_09 mod:namaqualand_boulder_02 mod:namaqualand_boulder_05 mod:lambis_shell tex:sand_01 tex:brown_mud_dry tex:mud_cracked_dry_riverbed_002 tex:damp_beach_sand hdri:goegap hdri:kloofendal_43d_clear_puresky
# A praia dos caranguejos. planos: taru (ano 0, a espiral), bravu (ano 200, o buraco seco), asa (ano 200, orvalho e a asa embaixo da casca). 60 qps
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'esp_base.py'), encoding='utf-8').read())
PLANO = _r[1] if len(_r) > 1 else 'taru'; CA = Especie('caranguejo', math.pi); W_ = []
def areia(t1, t2, e1, e2, val, mancha=(.44, .62), esp=.05):
    M, nt, b = material('areia'); f = ruido(nt, .9, 7, *mancha) if mancha else None; c1 = mistura(nt, .4, imagem(nt, t1, 'cor', e1, False), imagem(nt, t1, 'cor', e1 * .28, False)); c2 = imagem(nt, t2, 'cor', e2, False); hs = no(nt, 'ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = val; nt.links.new(mistura(nt, f, c1, c2), hs.inputs['Color']); nt.links.new(hs.outputs['Color'], b.inputs['Base Color']); nt.links.new(imagem(nt, t1, 'asp', e1), b.inputs['Roughness']); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = esp; nt.links.new(mistura(nt, f, imagem(nt, t1, 'alt', e1), imagem(nt, t2, 'alt', e2)), bp.inputs['Height']); b2 = no(nt, 'ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .007; nt.links.new(ruido(nt, 95, 5, .2, .8), b2.inputs['Height']); nt.links.new(bp.outputs['Normal'], b2.inputs['Normal']); nt.links.new(b2.outputs['Normal'], b.inputs['Normal']); return M, nt, b
def segue(pts, quando):
    """caminho por pontos, com rumo fixo g em cada um: [(x, y, g)], [quadros]"""
    def f(q):
        for (a, b), (qa, qb) in zip(zip(pts, pts[1:]), zip(quando, quando[1:])):
            if q <= qb or b is pts[-1]: k = s01((q - qa) / (qb - qa)); k = k * k * (3 - 2 * k) * .4 + k * .6; return tuple(mix(u, v, k) for u, v in zip(a, b))
    return f
RO, BO, BP, CO = modelo('rock_09'), modelo('namaqualand_boulder_02'), modelo('namaqualand_boulder_05'), modelo('lambis_shell')
def pedras(n, r0, r1, livre, sem, tmin=.04, tmax=.24):
    random.seed(sem)
    for i in range(n):
        r, a = random.uniform(r0, r1), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
        if livre(x, y): poe(RO[0], (x, y), random.uniform(tmin, tmax), random.uniform(0, 6), .3, 1, alt)
if PLANO == 'taru':
    def alt(x, y): return .07 * nz(x, y, .35, 1) + .022 * nz(x, y, 1.3, 5) + .006 * nz(x, y, 5, 9) + .10 - .13 * suave((y - .9 - .25 * nz(x, 0, .6, 4)) / 2.6) - .05 * max(0, y - 3.5)
    M, nt, b = areia('sand_01', 'damp_beach_sand', .62, .5, .74, None) if False else areia('sand_01', 'damp_beach_sand', .62, .5, .74); terreno(alt, M, T=60, N=460, exp=2.3); AG = .030
    g = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], z.inputs[0]); mo = faixa_(nt, conta(nt, 'ADD', z.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', ruido(nt, 1.4, 5, 0, 1), .5), .05)), .075, .040); nt.links.new(mistura(nt, mo, cor_de(nt, b), mistura(nt, 1, cor_de(nt, b), (.46, .43, .42), 'MULTIPLY')), b.inputs['Base Color']); r_ = b.inputs['Roughness'].links[0].from_socket; nt.links.new(mistura(nt, mo, r_, (.18,) * 3), b.inputs['Roughness'])
    A, nt, b = material('agua'); b.inputs['Base Color'].default_value = (.60, .84, .86, 1); b.inputs['Transmission Weight'].default_value = .92; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = .03
    X = np.linspace(-1, 1, 260); X = np.sign(X) * np.abs(X) ** 1.9 * 40; Y = .3 + np.linspace(0, 1, 260) ** 2.3 * 60; V = [(x, y, AG) for y in Y for x in X]; i = np.arange(260 * 260).reshape(260, 260); m = bpy.data.meshes.new('agua'); m.from_pydata(V, [], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.materials.append(A); MAR = bpy.data.objects.new('agua', m); sc.collection.objects.link(MAR); MAR.visible_shadow = False; XY = np.array(V, np.float32)
    def onda(q):
        t = q / FPS; x, y = XY[:, 0], XY[:, 1]; k = np.clip((y - .3) / 6, .12, 1); z = AG + .012 * math.sin(t * .9) + k * (.030 * np.sin(y * 1.9 + .35 * np.sin(x * .6) + t * 1.5) + .016 * np.sin(y * 3.7 - x * .9 + t * 2.1) + .010 * np.sin(x * 2.9 + y * 1.3 - t * 1.7) + .005 * np.sin(x * 7.1 - y * 6.3 + t * 3.1)); XY[:, 2] = z; MAR.data.vertices.foreach_set('co', XY.ravel()); MAR.data.update()
    pedras(60, 1.3, 8, lambda x, y: y < 1.6 and abs(x) > .9, 7); [poe(BO[0], (x, y), t, g, .25, .9, alt) for x, y, t, g in ((-5.5, 5, 3.0, .4), (6.5, 7, 3.6, 2.1), (-10, 12, 6, 3.3))]; poe(CO[0], (.95, -.35), .2, 1.1, .1, 1, alt)
    T1 = CA.nasce('taru', .95, onde=segue([(-.25, .1, 2.35), (-.25, .1, 2.35), (-.05, 1.0, 2.1), (.35, 2.6, 1.9)], [0, 470, 760, 1140])); espiral(T1); T1.faz('parado', 1, 1.1, 3, 0, True).faz('larga', 60, .6, 1, 16).faz('anda', 462, 1.5, 17, 14)
    for i, (x, y, g, e) in enumerate(((1.5, 1.2, 2.9, .6), (2.2, .7, 2.2, .7), (-2.1, 1.5, 1.2, .62))): CA.nasce(f'c{i}', e, onde=lambda q, x=x, y=y, g=g: (x, y, g)).faz('parado', 1 - 70 * i, 1, 9, 0, True)
    ds, lamp = ceu_foto('kloofendal_43d_clear_puresky', .75, 0, 0); lamp.data.energy = 4.2; lamp.data.color = (1, .80, .56); lamp.rotation_euler = Vector((-.85, -.30, .42)).to_track_quat('Z', 'Y').to_euler()
    for m in list(bpy.data.materials):
        if m.use_nodes and m.name != 'agua': nevoa(m, (.60, .68, .74), 14, 70, .8)
    def quadro(q):
        onda(q); assenta(q, alt); x, y, _ = T1.onde(q); k = vai(q, 1, 470); j = vai(q, 440, 800); an = mix(math.radians(158), math.radians(221), vai(q, 60, 470)); ra = mix(1.15, 1.42, k); p = Vector((mix(-.25 + ra * math.cos(an), -1.25, j), mix(.1 + ra * math.sin(an), -1.15, j), alt(-1.2, -.9) + mix(mix(.50, .46, k), .62, j))); c = vai(q, 130, 400); olha(p, (mix(mix(x - .24, x - .06, c), x + .05, j), mix(mix(y + .20, y - .03, c), y, j), alt(x, y) + mix(mix(.46, .38, c), .24, j)), mix(mix(50, 44, c), 36, j), Vector((mix(x - .28, x - .2, c), mix(y + .22, y - .1, c), alt(x, y) + .42)), 2.4)
    filma(quadro, .05)
else:
    BUR = (0, .35)
    def alt(x, y):
        h = .09 * nz(x, y, .35, 1) + .022 * nz(x, y, 1.3, 5) + .006 * nz(x, y, 5, 9); d = math.hypot(x - BUR[0], (y - BUR[1]) * 1.1) * (1 + .12 * nz(x, y, 1.6, 8)); return h - (.50 if PLANO == 'bravu' else .16) * math.exp(-(d / .62) ** 6) + .07 * math.exp(-((d - .86) / .17) ** 2)
    M, nt, b = areia('mud_cracked_dry_riverbed_002', 'sand_01', .40, .62, .80, (.50, .68), .06); terreno(alt, M, T=34, N=460, exp=2.2); pedras(80, 1.3, 8, lambda x, y: not (abs(x) < 1.0 and y < 0), 9); [poe(BO[0], (x, y), t, g, .14, 1, alt) for x, y, t, g in ((-6.5, 9.5, 5, .3), (5.6, 10.5, 6, 2.2), (9.5, 5.5, 3.4, 4), (-9.5, 4.2, 3, 1.2))]
    ds, lamp = ceu_foto('goegap', .55, 4.8, 0); lamp.data.energy = 4.8; lamp.data.color = (1, .78, .52); lamp.rotation_euler = Vector((-.9, .22, .40)).to_track_quat('Z', 'Y').to_euler()
    if PLANO == 'bravu':   # na beira do buraco seco; a luz da deusa chega e ele levanta a pinça
        B = CA.nasce('bravu', .95, onde=segue([(.55, -.62, .55), (.18, -.40, 1.05), (.18, -.40, 1.05)], [0, 190, 840])); casca_clara(B); B.faz('parado', 1, 1, 5, 0, True).faz('anda', 1, 1.3, 4, 10).faz('doente', 205, .8, 1.3, 20).faz('larga', 520, .5, 1, 24)
        for i, (x, y, g, e) in enumerate(((-1.35, 1.15, -.6, .7), (1.45, 1.25, -2.4, .66), (.35, 1.75, -1.6, .6), (-1.9, .2, .1, .58))): z = CA.nasce(f'c{i}', e, onde=lambda q, x=x, y=y, g=g: (x, y, g)); casca_clara(z); z.faz('doente', 1 - 55 * i, .6, 9, 0, True)
        LZ = luz_deusa((.26, 1, .72), (1.8, 2.6, 2.6), (0, .1, .1), 2.4)
        def quadro(q): assenta(q, alt); k = vai(q, 1, 840); LZ.data.energy = 105 * vai(q, 330, 470) * (1 + .05 * math.sin(q * .05)); p = Vector((mix(-1.15, -.55, k), mix(-1.95, -1.75, k), alt(-.8, -1.8) + mix(.62, .85, k))); olha(p, (.10, .12, mix(.10, .08, k)), mix(36, 40, k), Vector((.18, -.45, .25)), 2.4)
    else:   # orvalho nas conchas; depois um deles abre a asa e sobe
        AGU, nt, b = material('orvalho'); b.inputs['Base Color'].default_value = (.85, .95, .96, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = .01; random.seed(2)
        def concha(x, y, r, g):
            N, K = 336, 26; V, F = [], []
            for j in range(K + 1):
                for i in range(N): t = j / K; w = i / N * 2 * math.pi; rr = r * t * (1 + .022 * math.cos(w * 21) * t ** 2) * (1 + .15 * math.cos(w)); V.append((rr * math.cos(w), rr * math.sin(w), r * .62 * t ** 2.1 + .022 * r * math.cos(w * 21) * t ** 1.5))
            for j in range(K):
                for i in range(N): F.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
            m = bpy.data.meshes.new('concha'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('concha', m); sc.collection.objects.link(o); o.modifiers.new('g', 'SOLIDIFY').thickness = .045 * r; m.materials.append(CON); o.location = (x, y, alt(x, y) - .01); o.rotation_euler = (random.uniform(-.08, .08), random.uniform(-.08, .08), g); bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r * .80, fill_type='NGON', location=(x + .1 * r, y, alt(x, y) + r * .36)); a = bpy.context.object; a.data.materials.append(AGU); a.visible_shadow = False
            for i in range(14): w = random.uniform(0, 6.28); u = random.uniform(.86, .97); t = .0025 + .0045 * random.random(); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=t, location=(x + r * u * (1 + .15 * math.cos(w)) * math.cos(w + g), y + r * u * (1 + .15 * math.cos(w)) * math.sin(w + g), alt(x, y) + r * .62 * u ** 2.1 + t * .5)); bpy.ops.object.shade_smooth(); bpy.context.object.visible_shadow = False; bpy.context.object.scale.z = .7; bpy.context.object.data.materials.append(AGU)
        CON, nt, b = material('concha'); nt.links.new(mistura(nt, ruido(nt, 14, 6, .3, .7, 'Object'), (.78, .62, .50), (.52, .32, .24)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .35
        for x, y, r, g in ((-.42, -.62, .17, .3), (-.05, -.82, .14, 1.4), (-.80, -.35, .15, 2.2), (.30, -.62, .13, 4)): concha(x, y, r, g)
        SB = 330
        def voo(q): t = max(0, (q - SB) / FPS); return .15 + .35 * max(0, t - .5) ** 1.5, .55 + .25 * max(0, t - .5) ** 1.6, 1.72 - .2 * s01(t / 2), alt(.15, .55) + .03 * vai(t, 0, .4) + .55 * vai(t, .25, 2.2) + .25 * max(0, t - 1.2) + .03 * math.sin(t * 6)
        V1 = CA.nasce('voa', .95, onde=voo); casca_clara(V1); asas_car(V1); V1.faz('parado', 1, 1, 5, 0, True).faz('larga', 190, .6, 1, 20)
        C2 = CA.nasce('c2', .72, onde=lambda q: (-1.05, .1, .2)); casca_clara(C2); asas_car(C2); C2.faz('larga', 20, .5, 1, 0).faz('parado', 1, 1, 7, 0, True)
        def quadro(q):
            assenta(q, alt); k = vai(q, SB - 95, SB - 25); bate(V1, k, .25 + .95 * math.sin(2 * math.pi * 9 * q / FPS) * vai(q, SB - 20, SB + 10)); j = vai(q, 520, 580); bate(C2, j, .2 + .05 * math.sin(q * .2)); x, y, _, z = voo(q); c = vai(q, 130, 260); u = vai(q, SB, SB + 150); p = Vector((mix(mix(-.55, -.85, c), -1.05, u), mix(mix(-1.55, -2.05, c), -2.35, u), mix(mix(.42, .55, c), .62, u))); olha(p, (mix(-.25, x - .05, c), mix(-.62, y, c), mix(.05, z + .28, c)), mix(70, 42, c), Vector((mix(-.40, x, c), mix(-.66, y - .1, c), mix(.08, z + .3, c))), mix(2.0, 2.6, c))
    for m in list(bpy.data.materials):
        if m.use_nodes and m.name not in ('orvalho', 'membrana'): nevoa(m, (.66, .58, .50), 12, 60, .6)
    filma(quadro, .75)
