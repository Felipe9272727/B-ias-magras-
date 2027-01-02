# rende.py: o mesmo render.py da LUZ (lido, nunca copiado), com três coisas a mais. Serve para medir menos pixels e menos quadros contra o nativo de 1080 linhas:
#   janela=x,y,l,a     rende só este retângulo, em pixels de 1920x1080 contados do canto de cima (múltiplos de 12: cai em pixel inteiro em 810, 720 e 540 linhas)
#   outras=p720:720:64,p540:540:64,n28:1080:28,sB:1080:64:7@126    no MESMO quadro já montado refaz com outras linhas, amostras e semente: nome:linhas:amostras[:semente][@último quadro]
#   guia=1             por quadro, um EXR sem desfoque nem foco: profundidade, vetor de movimento e quem é quem (1 bicho, 2 trouxa, 3 areia que anda)
# tempos.jsonl guarda os segundos de cada render; o resto (pedido, cena, câmera, luz) é igual ao render.py
import json, os, sys, time
AQ = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.join(os.path.dirname(AQ), 'luz', 'render.py'); fonte = open(ARQ).read().rstrip(); assert fonte.endswith('principal()')
g = {'__name__': '__main__', '__file__': ARQ}; exec(compile(fonte[:-len('principal()')], ARQ, 'exec'), g)
bpy, op, diz = g['bpy'], g['op'], g['diz']; J = [int(v) for v in op['janela'].split(',')] if op.get('janela') else [0, 0, 1920, 1080]; assert all(v % 12 == 0 for v in J), 'janela tem de ser multiplo de 12'
OUTRAS = []
for p in [p for p in op.get('outras', '').split(',') if p]: p, _, ate = p.partition('@'); v = p.split(':'); OUTRAS.append((v[0], int(v[1]), int(v[2]), int(v[3]) if len(v) > 3 else 0, int(ate or 10 ** 9)))


def recorta(r, linhas):
    """o mesmo retângulo da cena em qualquer número de linhas; um quarto de pixel de folga contra o arredondamento"""
    W, H = linhas * 16 // 9, linhas; x, y, l, a = J; k = linhas / 1080; r.resolution_x, r.resolution_y = W, H; r.use_border = r.use_crop_to_border = J != [0, 0, 1920, 1080]
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x * k + .25) / W, ((x + l) * k + .25) / W, (H - (y + a) * k + .25) / H, (H - y * k + .25) / H


_ajusta = g['ajusta']
def ajusta(cena): p = _ajusta(cena); recorta(cena.render, int(op['res'].split('x')[1])); return p
def tela(cena, linhas):
    """troca o número de linhas e avisa a pele do bicho, que escolhe o detalhe pelo tamanho do ponto de tela"""
    recorta(cena.render, linhas); t = sys.modules.get('taru'); t and cena.camera and t.lente(cena)
def anota(**k): open(op['saida'] + '/tempos.jsonl', 'a').write(json.dumps(k) + '\n')


def quem():
    dele = set(op['_pecas']) - {'provisao'}
    for o in bpy.data.objects: nomes = {o.name} | {p.name for p in g['pais'](o)}; o.pass_index = 1 if nomes & dele else 2 if 'provisao' in nomes else 3 if 'vivo' in o.name else 0


def depois(cena, arq):
    """chamado pelo render.py logo depois de cada quadro principal, com a cena ainda montada"""
    r, c, v, i = cena.render, cena.cycles, cena.view_layers[0], cena.render.image_settings; f = cena.frame_current + 1; n = '%05d' % f; anota(quadro=f, nome='principal', linhas=r.resolution_y, amostras=c.samples, s=round(time.time() - depois.t, 2)); antes = r.resolution_y, c.samples, c.seed
    for nome, linhas, am, sem, ate in OUTRAS:
        if f > ate: continue
        tela(cena, linhas); c.samples, c.seed, c.adaptive_min_samples = am, sem, min(16, am); d = f'{op["saida"]}/{nome}'; os.makedirs(d, exist_ok=True); r.filepath = f'{d}/q{n}.png'; t = time.time(); bpy.ops.render.render(write_still=True); anota(quadro=f, nome=nome, linhas=linhas, amostras=am, s=round(time.time() - t, 2))
    tela(cena, antes[0]); c.samples, c.seed = antes[1:]; c.adaptive_min_samples = min(16, c.samples)
    if op.get('guia') == '1':
        quem(); ex = (i.file_format, i.color_depth, i.compression); d = op['saida'] + '/guia'; os.makedirs(d, exist_ok=True); v.use_pass_z = v.use_pass_vector = v.use_pass_object_index = True; r.use_motion_blur = False; c.use_denoising = False; c.samples = 1; cena.camera.data.dof.use_dof = False
        i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIP'; r.filepath = f'{d}/g{n}.exr'; t = time.time(); bpy.ops.render.render(write_still=True); anota(quadro=f, nome='guia', linhas=r.resolution_y, amostras=1, s=round(time.time() - t, 2))
        v.use_pass_z = v.use_pass_vector = v.use_pass_object_index = False; r.use_motion_blur = float(op['desfoque']) > 0; c.use_denoising = op['limpeza'] != 'nao'; c.samples = antes[1]; cena.camera.data.dof.use_dof = True; i.file_format, i.color_depth = ex[:2]; i.compression = ex[2]; i.color_mode = 'RGB'
    json.dump(dict(pos=list(cena.camera.matrix_world.translation), giro=[list(l) for l in cena.camera.matrix_world.to_3x3()], mm=cena.camera.data.lens, sensor=cena.camera.data.sensor_width, janela=J), open(f'{op["saida"]}/cam{n}.json', 'w'))
    diz('FEITO', f); depois.t = time.time()
depois.t = time.time(); g['ajusta'] = ajusta; g['revela'] = depois; eval(compile('principal()', ARQ, 'exec'), g)
