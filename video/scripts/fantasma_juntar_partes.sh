#!/bin/bash
# Junta as N=16 partes renderizadas de FantasmaVideo, mixa vozes + SFX e gera MP4 final 1080p Lanczos (-14 LUFS).
set -euo pipefail
N=${1:-16}
cd "$(dirname "$0")/../remotion"
mkdir -p out

: > out/fantasma_lista.txt
for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  echo "file 'fantasma_p${NN}.mkv'" >> out/fantasma_lista.txt
done

echo "Concatenando $N partes sem recodificar..."
ffmpeg -v error -y -f concat -safe 0 -i out/fantasma_lista.txt -c copy out/fantasma_mudo.mkv

echo "Mixando vozes + efeitos..."
python3 ../scripts/fantasma_audio.py out/fantasma_voz.flac

echo "Unindo video + audio..."
ffmpeg -v error -y -i out/fantasma_mudo.mkv -i out/fantasma_voz.flac -map 0:v -map 1:a -c:v copy -c:a flac out/fantasma_completo.mkv

echo "Verificando e baixando trilhas Kevin MacLeod faltantes..."
python3 ../scripts/fantasma_baixar_assets.py --music --sfx

echo "Upscale 1080p Lanczos + trilha Kevin MacLeod + loudnorm -14 LUFS..."
python3 ../scripts/fantasma_final.py out/fantasma_completo.mkv out/humano_fantasma_8_ias_1080p.mp4
ls -lh out/humano_fantasma_8_ias_1080p.mp4
