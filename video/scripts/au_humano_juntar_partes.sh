#!/bin/bash
# Junta as 16 partes renderizadas (locais ou dos branches au-humano-v1-parte-00..15),
# mixa vozes + SFX (au_humano_audio.py) e gera o MP4 final em 1080p Lanczos (-14 LUFS).
set -euo pipefail
N=${1:-16}
cd "$(dirname "$0")/../remotion"
mkdir -p out

BR_PREFIX=$(python3 -c "import json;print(json.load(open('public/au_humano_pedido.json')).get('prefixo','au-humano-v1-parte'))")
R="${PUSH_URL:-$(git remote get-url origin)}"

for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  F="out/au_humano_p${NN}.mkv"
  if [ ! -s "$F" ]; then
    BR="${BR_PREFIX}-${NN}"
    echo "Baixando parte $NN do branch $BR..."
    D=$(mktemp -d)
    git clone --depth 1 --branch "$BR" "$R" "$D"
    cp "$D/parte_${NN}.mkv" "$F"
    rm -rf "$D"
  fi
done

: > out/au_humano_lista.txt
for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  echo "file 'au_humano_p${NN}.mkv'" >> out/au_humano_lista.txt
done

echo "Concatenando $N partes sem recodificar..."
ffmpeg -v error -y -f concat -safe 0 -i out/au_humano_lista.txt -c copy out/au_humano_mudo.mkv

echo "Mixando vozes + efeitos..."
python3 ../scripts/au_humano_audio.py out/au_humano_voz.flac

echo "Unindo video + audio..."
ffmpeg -v error -y -i out/au_humano_mudo.mkv -i out/au_humano_voz.flac -map 0:v -map 1:a -c:v copy -c:a flac out/au_humano_completo.mkv

echo "Baixando trilhas Kevin MacLeod faltantes..."
python3 ../scripts/au_humano_baixar_assets.py --music

echo "Upscale 1080p Lanczos + trilha Kevin MacLeod + loudnorm -14 LUFS..."
python3 ../scripts/au_humano_final.py out/au_humano_completo.mkv out/among_us_humano_vs_ias_1080p.mp4
ls -lh out/among_us_humano_vs_ias_1080p.mp4
