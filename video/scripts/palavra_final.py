#!/usr/bin/env python3
"""A PALAVRA SECRETA: render 540p com voz -> vídeo final 1080p.

Monta a trilha UMA MÚSICA POR VEZ, porque um filtro com muitas entradas e -stream_loop travava o ffmpeg 6.1 do CI.
Cada bloco vira um wav já cortado e com fade; os blocos são concatenados num único wav, e só então vem o passo final.
O passo final tem 2 entradas de áudio: sidechain sob a voz, loudnorm -14 LUFS e upscale Lanczos 1080p.
Uso (de video/remotion): python3 ../scripts/palavra_final.py <render_com_voz.mkv> <saida.mp4>
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ent, sai = sys.argv[1:3]
PUB = Path('public')
tl = json.loads((PUB / 'timeline_palavra.json').read_text(encoding='utf-8'))
info = {m['id']: m for m in json.loads((PUB / 'music' / 'music.json').read_text(encoding='utf-8'))}
FPS = int(tl.get('fps', 30))

blocos = []  # [inicio_s, fim_s, id]
t = 0
for c in tl['cenas']:
    if c.get('musica') or not blocos:
        blocos.append([t / FPS, None, c.get('musica') or 'darkest-child'])
    t += c['dur']
for i, b in enumerate(blocos):
    b[1] = blocos[i + 1][0] if i + 1 < len(blocos) else t / FPS


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


tmp = Path(tempfile.mkdtemp(prefix='palavra_trilha_'))
lista = tmp / 'lista.txt'
with lista.open('w') as L:
    for i, (a, b, mid) in enumerate(blocos):
        d = b - a
        src = PUB / 'music' / f'{mid}.mp3'
        vol = info.get(mid, {}).get('suggested_bg_volume', 0.2) * 0.85
        reps = max(1, int(d // max(1.0, dur(src))) + 1)
        # repete a música com o concat demuxer (sem -stream_loop) e corta no tamanho do bloco
        rep = tmp / f'rep{i}.txt'
        rep.write_text(''.join(f"file '{src.resolve()}'\n" for _ in range(reps)))
        out = tmp / f'b{i:02d}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(rep),
                        '-af', f'aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{d:.3f},asetpts=PTS-STARTPTS,'
                               f'volume={vol:.3f},afade=t=in:d=0.8,afade=t=out:st={max(0, d - 1.2):.3f}:d=1.2',
                        '-t', f'{d:.3f}', str(out)], check=True)
        L.write(f"file '{out}'\n")
        print(f'{a:7.1f}-{b:7.1f}s  {mid}', flush=True)
trilha = tmp / 'trilha.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lista), '-c', 'copy', str(trilha)], check=True)

fil = ';'.join([
    '[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[voz][chave]',
    '[1:a]aformat=sample_rates=48000:channel_layouts=stereo[mus]',
    '[mus][chave]sidechaincompress=threshold=0.015:ratio=9:attack=25:release=450:makeup=1[md]',
    '[voz][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=false[a]',
    '[0:v]scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.08,unsharp=3:3:0.25[v]',
])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ent, '-i', str(trilha), '-filter_complex', fil, '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', '17', '-maxrate', '18M', '-bufsize', '36M',
                '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', sai], check=True)
print('ok', sai)
