"""Foto de prova do chão. Uso: foto.py -- lente=macro nome=m1 amostras=48 res=1920x1080 t=0 lado=60"""
import bpy, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, palco, areia

A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]); lente = A.get('lente', 'media'); nome = A.get('nome', lente); W, H = (int(v) for v in A.get('res', '1920x1080').split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; chao.usa('A')
palco.ajusta(cena, W, H, int(A.get('amostras', 48))); palco.camera(cena, lente); palco.luz(cena, float(A.get('lado', 60)), float(A.get('pontos', 2.4)), compensa=float(A.get('comp', 0)))
if A.get('bloco', '1') == '1': palco.bloco()
areia.monta(cena, {'cena': 'aberta'}.get(lente, lente), float(A.get('t', 0)), coisas=A.get('coisas', '1') == '1', provisao=A.get('trouxa', '1') == '1')
if 'corte' in A: r = cena.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (float(v) for v in A['corte'].split(','))
cena.render.filepath = f"{os.environ['SAIDA']}/{nome}.jpg"; t = time.time(); bpy.ops.render.render(write_still=True); print('FOTO', nome, round(time.time() - t, 1), 's', flush=True)
if A.get('mede') == '1':            # quanto custa cada quadro antes de sombrear: uma amostra em tela pequena, com a cena já carregada
    cena.cycles.samples = 1; cena.render.resolution_percentage = 5; cena.cycles.use_denoising = False
    for k in range(3): cena.frame_set(k + 2); t = time.time(); bpy.ops.render.render(write_still=False); print('CUSTO FIXO POR QUADRO', round(time.time() - t, 1), 's', flush=True)
os.system(f'grep -i "VmHWM\\|VmRSS" /proc/{os.getpid()}/status')
