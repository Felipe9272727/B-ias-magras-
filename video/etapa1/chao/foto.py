"""Foto de prova do chão. Uso: foto.py -- lente=macro nome=m1 amostras=48 res=1920x1080 t=0 lado=60"""
import bpy, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, palco, areia

A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]); lente = A.get('lente', 'media'); nome = A.get('nome', lente); W, H = (int(v) for v in A.get('res', '1920x1080').split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; chao.usa('A')
palco.ajusta(cena, W, H, int(A.get('amostras', 48))); palco.camera(cena, lente); palco.luz(cena, float(A.get('lado', 60)), float(A.get('pontos', 2.4)), compensa=float(A.get('comp', 0)))
if A.get('bloco', '1') == '1': palco.bloco()
areia.monta(cena, lente, float(A.get('t', 0)))
cena.render.filepath = f"{os.environ['SAIDA']}/{nome}.jpg"; t = time.time(); bpy.ops.render.render(write_still=True); print('FOTO', nome, round(time.time() - t, 1), 's', flush=True)
if A.get('mede') == '1':            # o segundo quadro mostra o custo com a cena já carregada
    t = time.time(); bpy.ops.render.render(write_still=False); print('SEGUNDO QUADRO', round(time.time() - t, 1), 's', flush=True)
os.system(f'grep -i "VmHWM\\|VmRSS" /proc/{os.getpid()}/status')
