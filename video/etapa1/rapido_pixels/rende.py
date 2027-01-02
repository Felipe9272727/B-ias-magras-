# rende.py: o mesmo render.py da LUZ (lido, nunca copiado), com quatro coisas a mais. Serve para medir menos pixels e menos quadros contra o nativo de 1080 linhas:
#   janela=x,y,l,a     rende só este retângulo, em pixels de 1920x1080 contados do canto de cima (múltiplos de 12: cai em pixel inteiro em 810, 720 e 540 linhas)
#   outras=p720:720:64,n28:1080:28,sB:1080:64:s7@126,sd:1080:64:d0:par    no MESMO quadro já montado refaz com outras linhas e amostras: nome:linhas:amostras[:sN semente][:d0 sem desfoque][:par só um quadro sim, outro não][:jx_y_l_a outro retângulo][@último quadro]
#   guia=1             por quadro, um EXR sem desfoque nem foco: profundidade, vetor de movimento e quem é quem (1 bicho, 2 trouxa, 3 areia que anda, 4 água e espuma)
#   contorno=1         por quadro, pontos de cada peça do bicho no mundo: dá a máscara do bicho e da sombra dele sem renderizar nada
# tempos.jsonl guarda os segundos de cada render; o resto (pedido, cena, câmera, luz) é igual ao render.py
import json, os, sys, time
AQ = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.join(os.path.dirname(AQ), 'luz', 'render.py'); fonte = open(ARQ).read().rstrip(); assert fonte.endswith('principal()')
g = {'__name__': '__main__', '__file__': ARQ}; exec(compile(fonte[:-len('principal()')], ARQ, 'exec'), g)
bpy, op, diz, np = g['bpy'], g['op'], g['diz'], g['np']; J = [int(v) for v in op['janela'].split(',')] if op.get('janela') else [0, 0, 1920, 1080]; assert all(v % 12 == 0 for v in J), 'janela tem de ser multiplo de 12'
OUTRAS = []
for p in [p for p in op.get('outras', '').split(',') if p]:
    p, _, ate = p.partition('@'); v = p.split(':'); OUTRAS.append(dict(nome=v[0], linhas=int(v[1]), am=int(v[2]), sem=next((int(x[1:]) for x in v[3:] if x[0] == 's'), 0), d0='d0' in v[3:], par='par' in v[3:], ate=int(ate or 10 ** 9), j=next(([int(y) for y in x[1:].split('_')] for x in v[3:] if x[0] == 'j'), None)))
OUTRAS.sort(key=lambda o: o['d0'])                       # as sem desfoque por último: ligar e desligar obriga a entregar a cena de novo


def recorta(r, linhas, j=None):
    """o mesmo retângulo da cena em qualquer número de linhas; um quarto de pixel de folga contra o arredondamento"""
    W, H = linhas * 16 // 9, linhas; x, y, l, a = j or J; k = linhas / 1080; r.resolution_x, r.resolution_y = W, H; r.use_border = r.use_crop_to_border = [x, y, l, a] != [0, 0, 1920, 1080]
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x * k + .25) / W, ((x + l) * k + .25) / W, (H - (y + a) * k + .25) / H, (H - y * k + .25) / H


_ajusta = g['ajusta']
def ajusta(cena): p = _ajusta(cena); recorta(cena.render, int(op['res'].split('x')[1])); return p
def tela(cena, linhas, j=None):
    """troca o número de linhas e avisa a pele do bicho, que escolhe o detalhe pelo tamanho do ponto de tela"""
    recorta(cena.render, linhas, j); t = sys.modules.get('taru'); t and cena.camera and t.lente(cena)
def anota(**k): open(op['saida'] + '/tempos.jsonl', 'a').write(json.dumps(k) + '\n')


def quem():
    dele = set(op['_pecas']) - {'provisao'}
    for o in bpy.data.objects: nomes = {o.name} | {p.name for p in g['pais'](o)}; o.pass_index = 1 if nomes & dele else 2 if 'provisao' in nomes else 3 if 'vivo' in o.name else 4 if o.name.split('.')[0] in ('mar', 'mar_longe', 'lamina') or 'espuma' in o.name or 'bolha' in o.name else 0


def contorno(f):
    """até 150 pontos de cada peça do bicho (e do que anda preso nela), no mundo"""
    if not hasattr(contorno, 'P'):
        contorno.P = []; ac = np.random.default_rng(3)
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.pass_index in (1, 2) and len(o.data.vertices): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); i = np.unique(np.r_[v.argmin(0), v.argmax(0), ac.choice(len(v), min(len(v), 144), replace=False)]); contorno.P.append((o, v[i]))
    X = [v @ (M := np.array(o.matrix_world))[:3, :3].T + M[:3, 3] for o, v in contorno.P]; np.savez_compressed(f'{op["saida"]}/guia/c{f:05d}.npz', p=np.concatenate(X).astype(np.float32), n=np.array([len(x) for x in X]), nome=np.array([o.name for o, _ in contorno.P]))


def depois(cena, arq):
    """chamado pelo render.py logo depois de cada quadro principal, com a cena ainda montada"""
    r, c, v, i = cena.render, cena.cycles, cena.view_layers[0], cena.render.image_settings; f = cena.frame_current + 1; n = '%05d' % f; depois.um = getattr(depois, 'um', None) or int(op.get('primeiro', f)); anota(quadro=f, nome='principal', linhas=r.resolution_y, amostras=c.samples, s=round(time.time() - depois.t, 2)); antes = r.resolution_y, c.samples, c.seed; liga = float(op['desfoque']) > 0
    for o in OUTRAS:
        if f > o['ate'] or o['par'] and (f - depois.um) % 2: continue
        tela(cena, o['linhas'], o['j']); c.samples, c.seed, c.adaptive_min_samples = o['am'], o['sem'], min(16, o['am']); r.use_motion_blur = liga and not o['d0']; d = f'{op["saida"]}/{o["nome"]}'; os.makedirs(d, exist_ok=True); r.filepath = f'{d}/q{n}.png'; t = time.time(); bpy.ops.render.render(write_still=True); anota(quadro=f, nome=o['nome'], linhas=o['linhas'], amostras=o['am'], s=round(time.time() - t, 2))
    tela(cena, antes[0]); c.samples, c.seed = antes[1:]; c.adaptive_min_samples = min(16, c.samples)
    if op.get('guia') == '1':
        quem(); ex = (i.file_format, i.color_depth, i.compression); d = op['saida'] + '/guia'; os.makedirs(d, exist_ok=True); v.use_pass_z = v.use_pass_vector = v.use_pass_object_index = True; r.use_motion_blur = False; c.use_denoising = False; c.samples = 1; cena.camera.data.dof.use_dof = False
        i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIP'; r.filepath = f'{d}/g{n}.exr'; t = time.time(); bpy.ops.render.render(write_still=True); anota(quadro=f, nome='guia', linhas=r.resolution_y, amostras=1, s=round(time.time() - t, 2))
        v.use_pass_z = v.use_pass_vector = v.use_pass_object_index = False; c.use_denoising = op['limpeza'] != 'nao'; c.samples = antes[1]; cena.camera.data.dof.use_dof = True; i.file_format, i.color_depth = ex[:2]; i.compression = ex[2]; i.color_mode = 'RGB'
        if op.get('contorno') == '1': contorno(f)
    r.use_motion_blur = liga
    json.dump(dict(pos=list(cena.camera.matrix_world.translation), giro=[list(l) for l in cena.camera.matrix_world.to_3x3()], mm=cena.camera.data.lens, sensor=cena.camera.data.sensor_width, janela=J), open(f'{op["saida"]}/cam{n}.json', 'w'))
    diz('FEITO', f); depois.t = time.time()
depois.t = time.time(); g['ajusta'] = ajusta; g['revela'] = depois; eval(compile('principal()', ARQ, 'exec'), g)
