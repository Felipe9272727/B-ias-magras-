#!/usr/bin/env python3
"""8 IAs PROCURANDO O HUMANO: render 540p -> video final 1080p Lanczos + Kevin MacLeod (acrossfade) + loudnorm 2-pass -14 LUFS.
Uso (de video/remotion): python3 ../scripts/fantasma_final.py <render_com_voz.mkv> <saida.mp4>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ent = Path(sys.argv[1])
sai = Path(sys.argv[2])
PUB = Path('public')
tl = json.loads((PUB / 'timeline_fantasma.json').read_text(encoding='utf-8'))
info = {m['id']: m for m in json.loads((PUB / 'music' / 'music.json').read_text(encoding='utf-8'))}

FPS = int(tl.get('fps', 30))
blocos = []
t = 0
for c in tl['cenas']:
    if c.get('musica') or not blocos:
        blocos.append([t / FPS, None, c.get('musica') or 'darkest-child'])
    t += c['dur']
for i, b in enumerate(blocos):
    b[1] = blocos[i + 1][0] if i + 1 < len(blocos) else t / FPS

XF = 1.0  # crossfade suave de 1.0s entre trilhas
ins, fil = [], []
n_bl = len(blocos)

for i, (a, b, mid) in enumerate(blocos):
    vol = min(0.62, info.get(mid, {}).get('suggested_bg_volume', 0.2) * 0.90)
    d = b - a
    # Cada bloco estende metade do crossfade nas pontas adjacentes para manter duracao exata
    pad_e = (XF * 0.5 if i > 0 else 0.0) + (XF * 0.5 if i < n_bl - 1 else 0.0)
    d_trim = d + pad_e

    mp3 = str(PUB / 'music' / f'{mid}.mp3')
    if mid == 'heroic-age':
        # Corta inicio e cauda silenciosa de heroic-age.mp3 (0.25..88.5 -> 88.25s = 4236000 samples) antes do loop
        ins += ['-i', mp3]
        cadeia = (
            f'[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,'
            f'atrim=0.25:88.5,asetpts=PTS-STARTPTS,aloop=loop=-1:size=4236000:start=0,'
            f'atrim=0:{d_trim:.3f},asetpts=PTS-STARTPTS,volume={vol:.3f}'
        )
    else:
        ins += ['-stream_loop', '-1', '-i', mp3]
        cadeia = (
            f'[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,'
            f'atrim=0:{d_trim:.3f},asetpts=PTS-STARTPTS,volume={vol:.3f}'
        )

    if i == 0:
        cadeia += ',afade=t=in:d=0.6'
    if i == n_bl - 1:
        cadeia += f',afade=t=out:st={max(0.0, d_trim - 1.5):.3f}:d=1.5'
    fil.append(f'{cadeia}[m{i}]')
    print(f'{a:7.1f}-{b:7.1f}s  {mid:24s}  vol={vol:.3f}  trim={d_trim:.2f}s')

# Encadeia acrossfade mantendo sincronizacao exata dos blocos musicais
if n_bl == 1:
    fil.append('[m0]anull[mus]')
else:
    prev = '[m0]'
    for i in range(1, n_bl):
        out_lbl = '[mus]' if i == n_bl - 1 else f'[mx{i}]'
        fil.append(f'{prev}[m{i}]acrossfade=d={XF:.2f}:c1=tri:c2=tri{out_lbl}')
        prev = out_lbl

# Usa stem puro de voz (fantasma_voz_chave.flac) quando disponivel para nao disparar ducking em SFX
chave_path = ent.with_name('fantasma_voz_chave.flac')
tem_chave = chave_path.exists()
if tem_chave:
    chave_idx = n_bl + 1
    ins += ['-i', str(chave_path)]
    fil.append(f'[{chave_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo[chave]')
    fil.append('[0:a]aformat=sample_rates=48000:channel_layouts=stereo[voz]')
else:
    fil.append('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[voz][chave]')

fil.append('[mus][chave]sidechaincompress=threshold=0.022:ratio=4.6:attack=25:release=340:makeup=1[md]')
fil.append('[voz][md]amix=inputs=2:normalize=0:duration=first[pre_norm]')

pre_graph = ';'.join(fil)

# Passe 1: medir EBU R128 exato (sem codificar video) para travar -14.0 LUFS
p1 = subprocess.run(
    [
        'ffmpeg', '-hide_banner', '-vn', '-i', str(ent), *ins,
        '-filter_complex', pre_graph + ';[pre_norm]loudnorm=I=-13.8:TP=-2.0:LRA=11:print_format=json[anull]',
        '-map', '[anull]', '-f', 'null', '-',
    ],
    capture_output=True, text=True, check=True,
).stderr
m = re.search(r'\{\s*"input_i"\s*:.*?"target_offset"\s*:.*?\}', p1, re.S)
assert m, f'Falha ao medir loudnorm pass 1:\n{p1[-800:]}'
stats = json.loads(m.group(0))
print('loudnorm pass1:', stats)

ln2 = (
    f"loudnorm=I=-13.8:TP=-2.0:LRA=11:linear=true:"
    f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
    f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
    f"offset={stats['target_offset']}"
)

# Passe 2: encode 1080p Lanczos + color grading nitido + audio -14.0 LUFS linear
final_graph = (
    pre_graph
    + f';[pre_norm]{ln2},alimiter=limit=0.77:attack=3:release=40:level=false[a]'
    + ';[0:v]scale=1920:1080:flags=lanczos,eq=contrast=1.05:brightness=0.015:saturation=1.14:gamma=1.03,unsharp=5:5:0.42[v]'
)

subprocess.run(
    [
        'ffmpeg', '-v', 'error', '-y', '-i', str(ent), *ins,
        '-filter_complex', final_graph, '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '18M', '-bufsize', '36M',
        '-pix_fmt', 'yuv420p', '-profile:v', 'high',
        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(sai),
    ],
    check=True,
)
print('ok', sai, f'chave_separada={tem_chave}')
