# Profundidade (Depth Anything V2 small, Apache 2.0) e recorte do assunto (BiRefNet lite, MIT; ou ISNet, Apache 2.0), em ONNX no processador.
# Uso: python3 profundidade.py pasta_imagens pasta_cache novos.json    -> <sha>.png com R = profundidade tratada, G = recorte, B = profundidade crua; prof.json com foco, área e caixa
# O bicho recebe UMA profundidade só: a câmera o move inteiro, como recorte rígido, e ele nunca estica.
import json, os, sys, time, urllib.request
import numpy as np, onnxruntime as ort
from PIL import Image
from scipy import ndimage as nd
IMG, CACHE, NOVOS = sys.argv[1:4]; M = os.path.expanduser('~/modelos'); os.makedirs(M, exist_ok=True)
def modelo(nome, *urls):
    p = f'{M}/{nome}'
    for u in urls:
        if os.path.exists(p): break
        try: urllib.request.urlretrieve(u, p + '.tmp'); os.rename(p + '.tmp', p)
        except Exception as e: print('  sem', u, e)
    o = ort.SessionOptions(); o.intra_op_num_threads = os.cpu_count(); return ort.InferenceSession(p, o, providers=['CPUExecutionProvider'])
HF = 'https://huggingface.co'
D = modelo('da2s.onnx', f'{HF}/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx')
R = modelo('isnet.onnx', 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx')
med, dev = np.array([.485, .456, .406], np.float32), np.array([.229, .224, .225], np.float32)
def prof(im):
    w, h = im.size; e = 518 / min(w, h); a, b = [max(14, round(x * e / 14) * 14) for x in (w, h)]; x = (np.asarray(im.resize((a, b), Image.BICUBIC), np.float32) / 255 - med) / dev
    y = D.run(None, {D.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0].squeeze().astype(np.float32); return y
def recorte(im):
    x = np.asarray(im.resize((1024, 1024), Image.BICUBIC), np.float32) / 255 - .5; y = R.run(None, {R.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0].squeeze().astype(np.float32); return (y - y.min()) / (np.ptp(y) + 1e-6)
L = json.load(open(f'{CACHE}/prof.json')) if os.path.exists(f'{CACHE}/prof.json') else {}
for a, h in json.load(open(NOVOS)):
    t = time.time(); im = Image.open(f'{IMG}/{a}').convert('RGB'); W = 960; H = round(W * im.height / im.width)
    d = np.asarray(Image.fromarray(prof(im)).resize((W, H), Image.BICUBIC)); lo, hi = np.percentile(d, [1, 99]); d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
    m = np.asarray(Image.fromarray(recorte(im)).resize((W, H), Image.BILINEAR)); b = nd.binary_opening(m > .5, iterations=2); rot, n = nd.label(b); area = nd.sum(b, rot, range(1, n + 1)) if n else []
    bom = np.isin(rot, [i + 1 for i, s in enumerate(area) if s > .004 * W * H]) if n else b; bom = nd.binary_fill_holes(bom); cob = float(bom.mean())
    liso = nd.gaussian_filter(d, 9.0)                                    # cenário: rampa larga, sem degrau
    if .008 < cob < .80:
        foco = float(np.median(d[bom])); rot, n = nd.label(nd.binary_dilation(bom, iterations=10)); alvo = np.zeros_like(d)
        for i in range(1, n + 1): alvo[rot == i] = float(np.median(d[bom & (rot == i)])) if (bom & (rot == i)).any() else foco
        perto = nd.distance_transform_edt(~bom); k = np.clip((perto - 12) / 46, 0, 1); k = k * k * (3 - 2 * k)      # 12 pontos firmes em volta do bicho, depois a transição
        _, (iy, ix) = nd.distance_transform_edt(~bom, return_indices=True); rigido = alvo[iy, ix]; fim = rigido * (1 - k) + liso * k; ys, xs = np.where(bom); caixa = [round(float(v), 4) for v in (xs.min() / W, ys.min() / H, xs.max() / W, ys.max() / H)]
    else: foco = float(np.median(d)); fim = nd.gaussian_filter(d, 22.); caixa = [0, 0, 1, 1]
    fim = nd.gaussian_filter(fim, 2.5) if not (.008 < cob < .80) else np.where(bom, fim, nd.gaussian_filter(fim, 2.0))
    Image.fromarray((np.stack([fim, m, d], -1) * 255 + .5).clip(0, 255).astype(np.uint8)).save(f'{CACHE}/{h}.png', optimize=True)
    L[h] = {'foco': round(foco, 4), 'area': round(cob, 4), 'caixa': caixa}; print(f'  {a}: foco {foco:.2f}, bicho {cob*100:.0f}% do quadro, {time.time()-t:.1f} s', flush=True)
json.dump(L, open(f'{CACHE}/prof.json', 'w'))
