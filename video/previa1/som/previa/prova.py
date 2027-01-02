# prova.py <pasta de trabalho> <saida>: confere a trilha da previa e desenha as folhas (o que se ve e o que se ouve, corte a corte)
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monta_som import SR, le_wav, lufs, janela, pico_real, lin
from folha import espectro, fonte
from PIL import Image, ImageDraw
import eventos as E
W, sai = sys.argv[1:3]; X = le_wav(f'{sai}/trilha_som.wav'); V = le_wav(f'{W}/voz.wav'); C = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/cortes.json')); N = C['total_quadros'] * 1600; EV = json.load(open(f'{sai}/trilha_eventos.json')); R = []
ok = lambda n, c, d='': R.append(f'{"PASSOU" if c else "FALHOU"}  {n}  {d}')
L = lambda x, a, b: float(-.691 + 10 * np.log10(janela(x[int(a * SR):int(b * SR)], .1, .05).mean() + 1e-12)); P = {k: le_wav(f'{W}/pista_{k}.wav') for k in ('fundo', 'bichos', 'fixos', 'musica')}
ok('duracao', len(X) == N, f'{len(X)} amostras, {len(X) / SR:.4f} s'); ok('pico', pico_real(X) <= -2.9, f'{pico_real(X):.1f} dBTP')
for a, b in E.SILENCIO: q = L(X, a + E.PARA + .05, b - .05); ok(f'silencio {a} a {b}', q < -50, f'{q:.1f} LUFS: so o ar do lugar, 34 dB ou mais abaixo da voz')
v2 = np.stack([V, V], 1) / np.sqrt(2); M = X + V[:, None]; print(f'trilha {lufs(X):.1f} LUFS, voz {lufs(V[:, None] * np.ones(2)):.1f}, soma {lufs(M):.1f} LUFS, pico da soma {pico_real(M):.1f}')
for f in C['falas']:
    a, b = f['ini'] + .1, f['fim'] - .1; vz = L(V[:, None] * np.ones(2), a, b); tr = L(X, a, b); mu = L(P['musica'], a, b); pior = max(-.691 + 10 * np.log10(janela(X[int(a * SR):int(b * SR)], .4, .1) + 1e-12)); ok(f"voz clara {a:6.1f} a {b:6.1f}", vz - tr >= 12 and vz - pior >= 6, f'voz {vz:.1f}  trilha {tr:.1f} (folga {vz - tr:.1f})  pior instante {pior:.1f}  musica {mu:.1f}' + ('' if mu < -70 else f' (folga {vz - mu:.1f})'))
fal = [(f['ini'], f['fim']) for f in C['falas']]; ps = [0] + [z for f in fal for z in f] + [N / SR]
for a, b in zip(ps[::2], ps[1::2]):
    if b - a > 1: print(f'pausa {a:6.1f} a {b:6.1f}: trilha {L(X, a + .2, b - .2):.1f}  fundo {L(P["fundo"], a + .2, b - .2):.1f}  bichos {L(P["bichos"], a + .2, b - .2):.1f}  fixos {L(P["fixos"], a + .2, b - .2):.1f}  musica {L(P["musica"], a + .2, b - .2):.1f}')
# degraus: o ambiente nao pode mudar de nivel de repente, fora da parada do roteiro e dos tres olhos (57,9 a 61,2), que o roteiro manda em corte seco. Mediana de 0,4 s antes contra 0,4 s depois: gota e bolha nao contam
q = np.maximum(-.691 + 10 * np.log10(janela(P['fundo'], .1, .02) + 1e-12), -58); m = lambda a, b: np.array([np.median(q[max(0, i + a):max(1, i + b)]) for i in range(len(q))]); dg = m(5, 25) - m(-25, -5); tt = .05 + np.arange(len(q)) * .02; achou = []
livre = np.array([not any(a - .6 <= u <= b + .8 for a, b in list(E.SILENCIO) + [(57.5, 61.0)]) and 2.4 < u < N / SR - 2.2 for u in tt])
for i in np.argsort(-np.abs(dg)):
    if livre[i] and abs(dg[i]) >= 3 and all(abs(tt[i] - u) > .8 for u, _ in achou): achou.append((float(tt[i]), float(dg[i])))
for u, g in sorted(achou): cc = min(C['cortes'], key=lambda c: abs(c['ini'] - u)); print(f"ambiente muda em {u:6.2f} s: {g:+.1f} dB" + (f" (corte para {cc['chave']} em {cc['ini']:.2f})" if abs(cc['ini'] - u) < .8 else ' (SEM corte)'))
fora = [x for x in achou if min(abs(c['ini'] - x[0]) for c in C['cortes']) >= .8 and abs(x[1]) >= 4]; ok('sem degrau fora dos cortes', not fora, f'{len(fora)} achados de 4 dB ou mais'); ok('troca de lugar nos cortes ate 8 dB', all(abs(g) <= 8 for _, g in achou), f'maior {max([abs(g) for _, g in achou] or [0]):.1f} dB')
base = P['fundo'] + P['musica']; j = np.abs(np.diff(base, 2, axis=0)).max(1); k = len(j) // 480 * 480; b2 = j[:k].reshape(-1, 480); viz = np.sqrt((b2 ** 2).mean(1)); viz = np.maximum(np.minimum(np.roll(viz, 1), np.roll(viz, -1)), 1e-4); z = b2.max(1) / viz; z[:2] = z[-2:] = 0; ok('sem estalo de emenda (ambiente e musica)', z.max() < 25, f'o salto mais fora do comum e {z.max():.0f} vezes o vizinho, em {z.argmax() / 100:.2f} s')
for a, b in zip(ps[::2], ps[1::2]):
    if b - a > 1 and not any(a < y and x < b for x, y in E.SILENCIO): y = L(P['fundo'], a + .2, b - .2); ok(f'pausa com ambiente de verdade {a:.1f} a {b:.1f}', y > -52, f'{y:.1f} LUFS')
w, lin_s = 1500, 26.03; n = 6; im = Image.new('RGB', (w, n * 268), (14, 16, 22)); d = ImageDraw.Draw(im)
for k in range(n):
    a = k * lin_s; y = k * 268; z = X[int(a * SR):int((a + lin_s) * SR)].mean(1); z = np.pad(z, (0, int(lin_s * SR) - len(z))); im.paste(espectro(z, w, 150, piso=-105, teto=-45), (0, y + 30)); xx = lambda s: (s - a) / lin_s * w
    for c in C['cortes']:
        if a <= c['ini'] < a + lin_s: d.line((xx(c['ini']), y, xx(c['ini']), y + 262), fill=(255, 255, 255)); d.text((xx(c['ini']) + 3, y), f"{c['ini']:.1f} {c['chave'][:26]}", font=fonte(11, True), fill=(255, 230, 120))
    for s in range(int(a) + 1, int(a + lin_s) + 1): d.text((xx(s), y + 181), str(s), font=fonte(9), fill=(160, 165, 175))
    for nome, x, cor in (('voz', V[:, None], (110, 110, 120)), ('fundo', P['fundo'], (90, 170, 255)), ('bichos', P['bichos'], (255, 170, 80)), ('fixos', P['fixos'], (255, 90, 120)), ('musica', P['musica'], (120, 230, 140)), ('trilha', X, (255, 255, 255))):
        q = -.691 + 10 * np.log10(janela(x[int(a * SR):int((a + lin_s) * SR)], .3, .05) + 1e-12); pts = [(xx(a + .15 + i * .05), y + 262 - max(0, min(70, (u + 60) * 1.55))) for i, u in enumerate(q)]; d.line(pts, fill=cor, width=2 if nome == 'trilha' else 1)
    for e in EV['eventos']:
        if e['pista'] == 'fixos' and a <= e['ini'] < a + lin_s: d.text((xx(e['ini']), y + 15), e['som'], font=fonte(10), fill=(255, 120, 140))
d.text((4, n * 268 - 14), 'curvas: cinza voz, azul fundo, laranja bichos, rosa fixos, verde musica, branco trilha (altura = LUFS de 0,3 s, de -60 a -15)', font=fonte(10), fill=(220, 220, 220)); im.save(f'{sai}/prova_previa.jpg', quality=86)
if len(sys.argv) > 3:
    from ouvido import Ouvido
    O = Ouvido(['wind over a dry desert', 'wind in tall reeds', 'wind in a forest', 'strong cold wind', 'small ocean waves on a beach', 'distant ocean', 'underwater ambience', 'a small crab walking on sand', 'a person walking', 'digging in sand', 'a shell placed on a stone', 'a deep drum hit', 'a low cello note', 'slow solemn orchestral music', 'birds', 'insects', 'people talking', 'car traffic', 'white noise', 'rain', 'silence'])
    print('\nOUVIDO DE MAQUINA por corte (so a trilha)')
    for c in C['cortes']:
        x = X[int(c['ini'] * SR):int((c['ini'] + c['dur']) * SR)].mean(1)
        if len(x) > SR and np.abs(x).max() > 1e-4: a, b, _ = O.ouve(x, 3); print(f"{c['ini']:6.1f} {c['chave']:18s} AST {', '.join(f'{k} {v}' for k, v in a)} | CLAP {', '.join(f'{k} {v}' for k, v in b)}")
    K, q = O.minutos(X.mean(1)); print('s\t' + '\t'.join(K)); print('\n'.join('\t'.join(map(str, z)) for z in q))
toca_proibido = sorted({e['arquivo'] for e in EV['eventos'] if e['arquivo'].startswith('pata_unha') or e['arquivo'].endswith('pata_pedra_09.wav')}); ok('nenhum som de inseto', not toca_proibido, str(toca_proibido)); cn = [e for e in EV['eventos'] if 129.9 <= e['ini'] < 149 and e['pista'] == 'bichos']; print('cena A:', len(cn), 'sons,', len({e['arquivo'] for e in cn}), 'tomadas diferentes')
print('\n'.join(R)); open(f'{sai}/prova_previa.txt', 'w').write('\n'.join(R) + '\n')
