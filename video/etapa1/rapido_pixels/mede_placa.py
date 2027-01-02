# mede_placa.py <pasta dos pesos>: segundos por quadro de 1920x1080 das redes de ampliar e de inventar quadro, na placa que estiver ligada. Entrada sorteada: o tempo não depende da imagem
import glob, os, sys, time
import torch
P = sys.argv[1]; d = 'cuda' if torch.cuda.is_available() else 'cpu'; print('PLACA', torch.cuda.get_device_name(0) if d == 'cuda' else 'nenhuma', 'torch', torch.__version__, flush=True); torch.set_grad_enabled(False)
def cron(nome, f, n=8):
    try:
        f(); f(); d == 'cuda' and torch.cuda.synchronize(); t = time.time()
        for _ in range(n): f()
        d == 'cuda' and torch.cuda.synchronize(); print('REDE %-34s %.3f s por quadro  memoria %.1f GB' % (nome, (time.time() - t) / n, torch.cuda.max_memory_allocated() / 2 ** 30 if d == 'cuda' else 0), flush=True); d == 'cuda' and torch.cuda.reset_peak_memory_stats()
    except Exception as e: print('REDE', nome, 'nao coube:', repr(e)[:160], flush=True)
    d == 'cuda' and torch.cuda.empty_cache()
from spandrel import ModelLoader
for p in sorted(glob.glob(P + '/*.pth') + glob.glob(P + '/*.safetensors')):
    try: m = ModelLoader(device=d).load_from_file(p).eval()
    except Exception as e: print('NAO ABRIU', p, repr(e)[:120]); continue
    meio = d == 'cuda' and m.supports_half; m = m.half() if meio else m
    for h in (720, 540): x = torch.rand(1, 3, h, h * 16 // 9, device=d, dtype=torch.half if meio else torch.float); cron(f'{os.path.basename(p)} de {h} linhas', lambda: m(x), 3 if 'hat' in p or 'swin' in p else 8)
if os.environ.get('RIFE'):
    sys.path.insert(0, os.environ['RIFE']); from train_log.IFNet_HDv3 import IFNet; r = IFNet().eval().to(d); r.load_state_dict({k.replace('module.', ''): v for k, v in torch.load(os.environ['RIFE'] + '/train_log/flownet.pkl', map_location=d, weights_only=True).items()}, strict=False); x = torch.rand(1, 6, 1152, 1920, device=d); cron('RIFE 4.26, um quadro de 1080', lambda: r(x, .5, [16, 8, 4, 2, 1]))
if os.environ.get('FILM'): f = torch.jit.load(os.environ['FILM'], map_location=d).eval(); x = torch.rand(1, 3, 1088, 1920, device=d); cron('FILM, um quadro de 1080', lambda: f(x, x, x.new_full((1, 1), .5)), 4)
