#!/bin/bash
# Quem é o Humano?: baixa as 16 partes do Actions, junta, Lanczos 1080p + cor do canal, áudio montado fora -> gofile
# Uso: bash video/scripts/humano_final.sh <run_id>
set -e
# Uso: bash video/scripts/humano_final.sh <run_id> [<run_id> ...]  (baixa todos os artefatos parte_* de cada execução)
R=Felipe9272727/B-ias-magras-
D=humano/render; mkdir -p $D/partes; rm -f $D/partes/*.mp4
for RUN in "$@"; do gh run download $RUN -R $R -D $D/dl_$RUN && find $D/dl_$RUN -name 'parte_*.mp4' -exec mv {} $D/partes/ \; ; rm -rf $D/dl_$RUN; done
ls $D/partes
ls $D/partes/parte_*.mp4 | sort | sed "s#^#file '$PWD/#;s#\$#'#" > $D/lista.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/lista.txt -c copy $D/mudo_540.mp4
ffmpeg -v error -stats -y -i $D/mudo_540.mp4 -i $D/audio_final.m4a -map 0:v -map 1:a \
  -vf "scale=1920:1080:flags=lanczos,eq=contrast=1.06:saturation=1.18:gamma=0.98,unsharp=5:5:0.5,vignette=angle=0.42" \
  -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a copy -shortest -movflags +faststart $D/quem_e_o_humano.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $D/quem_e_o_humano.mp4
SRV=$(curl -s https://api.gofile.io/servers | python3 -c "import sys,json;print(json.load(sys.stdin)['data']['servers'][0]['name'])" 2>/dev/null || echo store1)
curl -s -F file=@$D/quem_e_o_humano.mp4 https://$SRV.gofile.io/contents/uploadfile | python3 -c "import sys,json;print(json.load(sys.stdin)['data']['downloadPage'])"
