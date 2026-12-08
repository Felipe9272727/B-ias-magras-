#!/usr/bin/env python3
"""8 IAs PROCURANDO O HUMANO: monta a faixa de vozes + efeitos direto de timeline_fantasma.json.
Uso (de video/remotion): python3 ../scripts/fantasma_audio.py out/fantasma_voz.flac
"""
import json
import subprocess
import sys
from pathlib import Path

SR, FPS = 48000, 30
PUB = Path('public')
out_file = sys.argv[1]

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
mix = np.zeros((total * SR // FPS + SR, 2), dtype=np.float32)
cache = {}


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
    fim = (ini + c['dur']) * SR // FPS
    for a in c.get('audio', []):
        s = ler(a['src']) * a.get('vol', 1.0)
        p = (ini + a['at']) * SR // FPS
        n = max(0, min(len(s), fim - p))
        mix[p:p + n] += s[:n]
    ini += c['dur']

mix = mix[:total * SR // FPS]
print('pico', float(np.abs(mix).max()))
Path(out_file).parent.mkdir(parents=True, exist_ok=True)
subprocess.run(
    ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'flac', out_file],
    input=mix.tobytes(), check=True,
)
print('ok', out_file, round(total / FPS / 60, 2), 'min')
