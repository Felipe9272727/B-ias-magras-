#!/bin/bash
# Junta as N=16 partes renderizadas (locais ou dos branches palavra-v1-parte-00..15),
# mixa vozes + SFX (palavra_audio.py) e gera o MP4 final em 1080p Lanczos (-14 LUFS).
set -euo pipefail
N=${1:-16}
cd "$(dirname "$0")/../remotion"
mkdir -p out

if [ -f public/palavra_pedido.json ]; then
  BR_PREFIX=$(python3 -c "import json;print(json.load(open('public/palavra_pedido.json')).get('prefixo','palavra-v1-parte'))")
else
  BR_PREFIX="palavra-v1-parte"
fi
R="${PUSH_URL:-$(git remote get-url origin)}"

for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  F="out/palavra_p${NN}.mkv"
  if [ ! -s "$F" ]; then
    BR="${BR_PREFIX}-${NN}"
    echo "Baixando parte $NN do branch $BR..."
    D=$(mktemp -d)
    git clone --depth 1 --branch "$BR" "$R" "$D"
    cp "$D/parte_${NN}.mkv" "$F"
    rm -rf "$D"
  fi
done

: > out/palavra_lista.txt
for I in $(seq 0 $((N - 1))); do
  NN=$(printf %02d "$I")
  echo "file 'palavra_p${NN}.mkv'" >> out/palavra_lista.txt
done

echo "Concatenando $N partes sem recodificar..."
ffmpeg -v error -y -f concat -safe 0 -i out/palavra_lista.txt -c copy out/palavra_mudo.mkv

echo "Mixando vozes + efeitos..."
python3 ../scripts/palavra_audio.py out/palavra_voz.flac

echo "Unindo video + audio..."
ffmpeg -v error -y -i out/palavra_mudo.mkv -i out/palavra_voz.flac -map 0:v -map 1:a -c:v copy -c:a flac out/palavra_completo.mkv

echo "Verificando e baixando trilhas Kevin MacLeod faltantes..."
python3 ../scripts/palavra_baixar_assets.py --music --sfx

echo "Upscale 1080p Lanczos + trilha Kevin MacLeod + loudnorm -14 LUFS..."
python3 ../scripts/palavra_final.py out/palavra_completo.mkv out/a_palavra_secreta_1080p.mp4
ls -lh out/a_palavra_secreta_1080p.mp4
