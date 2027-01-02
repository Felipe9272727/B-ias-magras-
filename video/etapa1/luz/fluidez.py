# fluidez.py: o juiz dos quadros por segundo. Compara, nos mesmos 2 segundos: 30 com desfoque, 60 nativo e 60 interpolado (RIFE 4.26, MIT).
# uso: fluidez.py <pasta> interpola | mede | video      pastas dentro dela: a30, b60, v60 (a verdade do meio, com o mesmo tempo de exposição do a30), i60
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D, modo = sys.argv[1], sys.argv[2]
def num(p): return int(os.path.basename(p)[1:6]) - 1                       # nos arquivos a conta começa em 1 (contrato); aqui dentro, em 0
def le(p): return np.asarray(Image.open(p).convert('RGB'))
def letra(t):
    try: return ImageFont.truetype('DejaVuSans-Bold.ttf', t)
    except OSError: return ImageFont.load_default()
A = {num(p) * 2: p for p in sorted(glob.glob(D + '/a30/q*.*'))}; N = {num(p): p for p in sorted(glob.glob(D + '/b60/q*.*'))}; V = {num(p): p for p in sorted(glob.glob(D + '/v60/q*.*'))}; I = {num(p): p for p in sorted(glob.glob(D + '/i60/q*.*'))}

if modo == 'interpola':                                                    # roda sem chave nenhuma no ambiente; pesos lidos em modo seguro
    import torch
    R = os.environ['RIFE']; sys.path.insert(0, R); from train_log.IFNet_HDv3 import IFNet
    pl = torch.device('cuda' if torch.cuda.is_available() else 'cpu'); net = IFNet().to(pl).eval(); w = torch.load(R + '/train_log/flownet.pkl', map_location=pl, weights_only=True); falta = net.load_state_dict({k.replace('module.', ''): v for k, v in w.items()}, strict=False); print('RIFE em', pl, 'faltando', falta.missing_keys[:3]); os.makedirs(D + '/i60', exist_ok=True)
    def t_(p): x = torch.from_numpy(le(p).copy()).permute(2, 0, 1)[None].float().to(pl) / 255; h, w_ = x.shape[2:]; return torch.nn.functional.pad(x, (0, -w_ % 128, 0, -h % 128)), h, w_
    q = sorted(A)
    with torch.no_grad():
        for a, b in zip(q, q[1:]):
            x, h, w_ = t_(A[a]); y, *_ = t_(A[b]); s = net(torch.cat((x, y), 1), .5, [16, 8, 4, 2, 1]); m = s[2][-1] if isinstance(s, (tuple, list)) else s; Image.fromarray((m[0, :, :h, :w_].clamp(0, 1) * 255).round().byte().permute(1, 2, 0).cpu().numpy()).save(f'{D}/i60/q{a + 2:05d}.png')
    print('INTERPOLADOS', len(q) - 1)

if modo == 'mede':                                                         # acha cada ponta de pata no quadro interpolado e mede quanto ela saiu do lugar
    def acha(ref, img, x, y, r=13, b=16):
        x, y = int(round(x)), int(round(y)); H, W = ref.shape
        if not (r + b < x < W - r - b - 1 and r + b < y < H - r - b - 1): return None
        t = ref[y - r:y + r + 1, x - r:x + r + 1]; t = t - t.mean(); z = np.lib.stride_tricks.sliding_window_view(img[y - r - b:y + r + b + 1, x - r - b:x + r + b + 1], (2 * r + 1, 2 * r + 1)); u = z - z.mean((2, 3), keepdims=True); c = (u * t).sum((2, 3)) / np.sqrt((u * u).sum((2, 3)) * (t * t).sum() + 1e-9); j, i = np.unravel_index(c.argmax(), c.shape); dx = dy = 0.0
        if 0 < i < 2 * b and 0 < j < 2 * b: f = lambda a, m, n: 0 if abs(a - 2 * m + n) < 1e-9 else .5 * (a - n) / (a - 2 * m + n); dx, dy = f(c[j, i - 1], c[j, i], c[j, i + 1]), f(c[j - 1, i], c[j, i], c[j + 1, i])
        return float(np.hypot(i + dx - b, j + dy - b)), float(c[j, i])
    cz = lambda p: le(p).astype(float) @ [.299, .587, .114]; L, seg, P = [], [], {}
    for p in glob.glob(D + '/v60/ficha_*.json') + glob.glob(D + '/b60/ficha_*.json'): d = json.load(open(p)); P.setdefault(d['quadro'] - 1, d.get('pontas_px', []))
    for f in sorted(set(V) & set(I)):
        v, i, a = cz(V[f]), cz(I[f]), cz(A[f - 1])
        for k, (x, y, ve) in enumerate(P.get(f, [])):
            if not ve: continue
            r, s = acha(v, i, x, y), acha(v, a, x, y)
            if r: L.append((r[0], r[1], f, k)); seg.append(s[0])
    anda = [float(np.hypot(P[f + 1][k][0] - P[f][k][0], P[f + 1][k][1] - P[f][k][1])) for f in sorted(P) if f + 1 in P for k in range(len(P[f])) if P[f][k][2] and P[f + 1][k][2]]
    e = np.array([x[0] for x in L]); s = np.array([x[1] for x in L]); nomes = ['E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4']; rap = np.array([max(0, *(float(np.hypot(P[x[2] + o][x[3]][0] - P[x[2]][x[3]][0], P[x[2] + o][x[3]][1] - P[x[2]][x[3]][1])) for o in (-1, 1) if x[2] + o in P), 0) for x in L]); voo = rap > 2
    larg = Image.open(V[sorted(V)[0]]).size[0]; lim = 2 * larg / 1920                      # o critério da mesa é 2 px em 1920 de largura
    rel = dict(largura=larg, limite_px=lim, pontas_medidas=len(L), erro_medio=e.mean(), erro_p95=np.percentile(e, 95), erro_maximo=e.max(), acima_do_limite=int((e > lim).sum()), perdidas=int((s < .6).sum()), so_pata_no_ar=dict(medidas=int(voo.sum()), erro_medio=float(e[voo].mean()) if voo.any() else 0, acima_do_limite=int((e[voo] > lim).sum()), perdidas=int((s[voo] < .6).sum())), sem_interpolar_erro_medio=float(np.mean(seg)), ponta_anda_px_por_quadro_60=dict(media=float(np.mean(anda)), maximo=float(np.max(anda))), piores=[dict(quadro60=x[2], pata=nomes[x[3]], erro_px=round(x[0], 2), semelhanca=round(x[1], 2)) for x in sorted(L, reverse=True)[:12]], regra='aprova só se nenhuma ponta passar do limite (2 px em 1920 de largura) nem se perder')
    rel['passou'] = rel['acima_do_limite'] == 0 and rel['perdidas'] == 0; json.dump(rel, open(D + '/fluidez.json', 'w'), indent=1, ensure_ascii=False, default=float); print('FLUIDEZ', json.dumps({k: v for k, v in rel.items() if k != 'piores'}, ensure_ascii=False, default=lambda v: round(float(v), 3))); print('PIORES', rel['piores'][:6])

if modo == 'video':
    F = sorted(N); W, H = Image.open(N[F[0]]).size; rel = json.load(open(D + '/fluidez.json')) if os.path.exists(D + '/fluidez.json') else {}; P = {}
    for p in glob.glob(D + '/b60/ficha_*.json'): d = json.load(open(p)); P[d['quadro'] - 1] = [q for q in d.get('pontas_px', []) if q[2]]
    cx = np.array([np.mean([q[0] for q in P.get(f, [])] or [W / 2]) for f in F]); g = np.exp(-.5 * (np.arange(-45, 46) / 18) ** 2); cx = np.convolve(np.pad(cx, 45, mode='edge'), g / g.sum(), 'valid'); pw, ph = min(640, W // 2), H; rot = ['30 com desfoque', '60 de verdade', '60 interpolado']; B = letra(26); os.makedirs(D + '/_v', exist_ok=True); fila = []
    def tres(f):
        a = f - f % 2; return [A.get(a) or N[f], N[f], (A.get(f) if f % 2 == 0 else I.get(f)) or N[f]]
    for k, f in enumerate(F):
        x = int(np.clip(cx[k] - pw / 2, 0, W - pw)); q = Image.new('RGB', (pw * 3 + 8, ph), (255, 235, 120)); d = ImageDraw.Draw(q)
        for j, p in enumerate(tres(f)): q.paste(Image.open(p).convert('RGB').crop((x, 0, x + pw, ph)), (j * (pw + 4), 0)); d.rectangle((j * (pw + 4) + 8, 8, j * (pw + 4) + 22 + d.textlength(rot[j], B), 46), fill=(20, 20, 20)); d.text((j * (pw + 4) + 15, 12), rot[j], fill=(255, 235, 120), font=B)
        q.save(f'{D}/_v/{k:04d}.jpg', quality=96); fila.append(f'{D}/_v/{k:04d}.jpg')
    ordem = fila * 3 + [p for p in fila for _ in range(4)]; open(D + '/_v/l.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\nduration {1 / 60:.6f}\n" for p in ordem))      # 3 vezes em velocidade normal, 1 vez a um quarto
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '60', '-f', 'concat', '-safe', '0', '-i', D + '/_v/l.txt', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-r', '60', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', D + '/fluidez.mp4'], check=True)
    pio = rel.get('piores', []); alvo = [x['quadro60'] for x in pio[:3]] or F[len(F) // 2:len(F) // 2 + 3]; c = 150; fo = Image.new('RGB', (4 * 2 * c + 12, len(alvo) * (2 * c + 30)), (25, 25, 25)); d = ImageDraw.Draw(fo)
    for l, f in enumerate(alvo):                                            # lupa nas piores pontas: verdade, interpolado, 60 nativo e o 30 repetido
        k = ['E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4'].index(pio[l]['pata']) if pio else 0; j = f'{D}/v60/ficha_{f:05d}.json'; x, y = json.load(open(j))['pontas_px'][k][:2] if os.path.exists(j) else (W / 2, H / 2); x, y = int(np.clip(x, c // 2, W - c // 2)), int(np.clip(y, c // 2, H - c // 2))
        for m, (p, n) in enumerate(((V.get(f), 'verdade'), (I.get(f), 'interpolado'), (N.get(f), '60 de verdade'), (A.get(f - 1), '30 repetido'))):
            if p: fo.paste(Image.open(p).convert('RGB').crop((x - c // 2, y - c // 2, x + c // 2, y + c // 2)).resize((2 * c, 2 * c), Image.LANCZOS), (m * (2 * c + 4), l * (2 * c + 30) + 30)); d.text((m * (2 * c + 4) + 4, l * (2 * c + 30) + 2), '%s q%d%s' % (n, f, ' pata %s erro %.1f px' % (pio[l]['pata'], pio[l]['erro_px']) if pio and m == 1 else ''), fill=(255, 235, 120), font=letra(18))
    fo.save(D + '/fluidez_piores.jpg', quality=92); print('VIDEO', D + '/fluidez.mp4', len(ordem) / 60, 's')
