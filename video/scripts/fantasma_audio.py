#!/usr/bin/env python3
"""8 IAs PROCURANDO O HUMANO: monta faixa combinada (vozes + SFX) e faixa pura de vozes (chave sidechain).
Uso (de video/remotion): python3 ../scripts/fantasma_audio.py out/fantasma_voz.flac
"""
import json
import subprocess
import sys
from pathlib import Path

SR, FPS = 48000, 30
PUB = Path('public')
out_file = Path(sys.argv[1])
chave_file = out_file.with_name('fantasma_voz_chave.flac')

tl = json.loads((PUB / 'timeline_fantasma.json').read_text(encoding='utf-8'))
faltando = sorted({
    a['src']
    for c in tl['cenas']
    for a in c.get('audio', [])
    if a.get('src') and not (PUB / a['src']).exists()
})
if faltando:
    raise SystemExit(f'Arquivos de audio ausentes ({len(faltando)}): {faltando[:5]}')

import numpy as np  # noqa: E402

total = sum(c['dur'] for c in tl['cenas'])
total_samples = total * SR // FPS
mix = np.zeros((total_samples + SR, 2), dtype=np.float32)
voz_chave = np.zeros((total_samples + SR, 2), dtype=np.float32)
cache = {}
fade_sfx = int(0.08 * SR)  # 80ms fade de seguranca caso SFX toque o limite final


def ler(src):
    if src not in cache:
        raw = subprocess.run(
            ['ffmpeg', '-v', 'error', '-i', str(PUB / src), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
            capture_output=True, check=True,
        ).stdout
        cache[src] = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    return cache[src]


ini = 0
for c in tl['cenas']:
    for a in c.get('audio', []):
        src = a['src']
        s = ler(src) * a.get('vol', 1.0)
        p = (ini + a['at']) * SR // FPS
        if p >= total_samples:
            continue
        disp = total_samples - p
        n = min(len(s), disp)
        if n <= 0:
            continue
        chunk = s[:n].copy()
        # Se SFX ultrapassar o fim total do video, aplica fade suave de 80ms em vez de corte seco
        if len(s) > disp and n > fade_sfx:
            ramp = np.linspace(1.0, 0.0, fade_sfx, dtype=np.float32)[:, None]
            chunk[-fade_sfx:] *= ramp
        mix[p:p + n] += chunk
        if src.startswith('fantasma/'):
            voz_chave[p:p + n] += chunk
    ini += c['dur']

mix = mix[:total_samples]
voz_chave = voz_chave[:total_samples]
print('pico_mix', float(np.abs(mix).max()), 'pico_voz', float(np.abs(voz_chave).max()))

out_file.parent.mkdir(parents=True, exist_ok=True)
for target, arr in ((out_file, mix), (chave_file, voz_chave)):
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'flac', str(target)],
        input=arr.tobytes(), check=True,
    )
print('ok', out_file, chave_file, round(total / FPS / 60, 2), 'min')
