#!/usr/bin/env python3
"""QUEM É O HUMANO?: faixa de áudio montada fora do Remotion (lição do AGE).
1) vozes + efeitos de public/humano/audio.json somados em numpy (48 kHz mono) -> humano/render/vozes.flac
2) trilha: uma música por capítulo (lista TRILHA, volume calibrado do music.json, fades), abaixando sob a voz
   (sidechaincompress 0.015 / 9), loudnorm -14 LUFS e limitador -> humano/render/audio_final.m4a
Uso: python3 video/scripts/humano_audio.py"""
import json, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / 'remotion' / 'public'
OUT = ROOT.parent / 'humano' / 'render'; OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
A = json.loads((PUB / 'humano' / 'audio.json').read_text())
FPS, DUR = A['fps'], A['dur'] / A['fps']
MUS = {m['id']: m for m in json.loads((PUB / 'music' / 'music.json').read_text())}
# capítulo (na ordem) -> música; a abertura é tensa, partidas alternam humor e suspense, a final é épica
TRILHA = ['investigations', 'monkeys-spinning-monkeys', 'spy-glass', 'pumpkin-polka', 'a-really-dark-alley', 'local-forecast-elevator',
          'crypto', 'eyes-in-the-void', 'hitman', 'anabasis-i', 'end-of-the-trip']


def ler(src):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(PUB / src), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def main():
    total = int(DUR * SR) + SR
    vozes = np.zeros(total, dtype=np.float32)
    cache = {}
    for c in A['clips']:
        if not c.get('src'):
            continue
        x = cache.get(c['src'])
        if x is None:
            x = cache[c['src']] = ler(c['src'])
        i = int(c['ini'] / FPS * SR)
        n = min(len(x), total - i)
        if n > 0:
            vozes[i:i + n] += x[:n] * c.get('vol', 1)
    vozes = np.clip(vozes, -1, 1)
    wav = OUT / 'vozes.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', str(wav)], input=vozes.tobytes(), check=True)
    # trilha: segmentos por capítulo
    caps = A.get('caps') or [{'ini': 0}]
    if caps[0]['ini'] > 0:
        caps = [{'ini': 0}] + caps
    usados = []
    musica = np.zeros(total, dtype=np.float32)
    for k, cp in enumerate(caps):
        a = cp['ini'] / FPS; b = caps[k + 1]['ini'] / FPS if k + 1 < len(caps) else DUR
        mid = TRILHA[k % len(TRILHA)]
        m = MUS.get(mid, {}); arq = PUB / 'music' / f'{mid}.mp3'
        if not arq.exists():
            print('sem música', mid); continue
        usados.append(m.get('title', mid))
        x = ler(f'music/{mid}.mp3')
        n = int((b - a + 1.5) * SR)
        x = np.tile(x, n // len(x) + 1)[:n]
        f = int(1.2 * SR); x[:f] *= np.linspace(0, 1, f); x[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))
        i = int(a * SR); n = min(n, total - i)
        musica[i:i + n] += x[:n] * m.get('suggested_bg_volume', 0.25)
    mwav = OUT / 'musica.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', str(mwav)], input=np.clip(musica, -1, 1).tobytes(), check=True)
    fc = ('[0:a]asplit=2[voz][key];'
          '[1:a][key]sidechaincompress=threshold=0.015:ratio=9:attack=25:release=450:makeup=1[duck];'
          '[voz][duck]amix=inputs=2:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=false[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wav), '-i', str(mwav), '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '2',
                    '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR:.3f}', str(OUT / 'audio_final.m4a')], check=True)
    (OUT / 'musicas_usadas.txt').write_text('\n'.join(dict.fromkeys(usados)))
    print('ok', OUT / 'audio_final.m4a', f'{DUR / 60:.2f} min', 'músicas:', ', '.join(dict.fromkeys(usados)))


if __name__ == '__main__':
    main()
