#!/bin/bash
# Junta as N=16 partes renderizadas (locais ou dos branches paredao-t1-v1-parte-00..15),
# mixa vozes + SFX (paredao_audio.py) e gera o MP4 final em 1080p Lanczos (-14 LUFS).
set -euo pipefail
N=${1:-16}
cd "$(dirname "$0")/../remotion"
mkdir -p out

if [ -f public/paredao_pedido.json ]; then
  BR_PREFIX=$(python3 -c "import json;print(json.load(open('public/paredao_pedido.json')).get('prefixo','paredao-t1-v1-parte'))")
else
  BR_PREFIX="paredao-t1-v1-parte"
fi
R="${PUSH_URL:-$(git remote get-url origin)}"

for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  F="out/paredao_p${NN}.mkv"
  if [ ! -s "$F" ]; then
    BR="${BR_PREFIX}-${NN}"
    echo "Baixando parte $NN do branch $BR..."
    D=$(mktemp -d)
    git clone --depth 1 --branch "$BR" "$R" "$D"
    cp "$D/parte_${NN}.mkv" "$F"
    rm -rf "$D"
  fi
done

: > out/paredao_lista.txt
for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  echo "file 'paredao_p${NN}.mkv'" >> out/paredao_lista.txt
done

echo "Concatenando $N partes sem recodificar..."
ffmpeg -v error -y -f concat -safe 0 -i out/paredao_lista.txt -c copy out/paredao_mudo.mkv

echo "Mixando vozes + efeitos..."
python3 ../scripts/paredao_audio.py out/paredao_voz.flac

echo "Unindo video + audio..."
ffmpeg -v error -y -i out/paredao_mudo.mkv -i out/paredao_voz.flac -map 0:v -map 1:a -c:v copy -c:a flac out/paredao_completo.mkv

echo "Verificando e baixando trilhas Kevin MacLeod faltantes..."
python3 ../scripts/paredao_baixar_assets.py --music --sfx

echo "Upscale 1080p Lanczos + trilha Kevin MacLeod + loudnorm -14 LUFS..."
python3 ../scripts/paredao_final.py out/paredao_completo.mkv out/paredao_das_ias_t1_1080p.mp4
ls -lh out/paredao_das_ias_t1_1080p.mp4
