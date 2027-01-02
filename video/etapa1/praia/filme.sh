# filme.sh <run> <prefixo das pastas, ex a> <quadros por segundo> <nome>      junta os quadros de um run nosso em video pequeno, tira de 24 quadros e quimografo
P=$(cd "$(dirname "$0")" && pwd); D=$PH/run_$1; mkdir -p "$D" "$SAIDA"; gh run download "$1" -D "$D" || exit 3
i=0; mkdir -p "$PH/seq"; for f in $(find "$D" -path "$D/$2*" -name 'q[0-9]*.jpg' | awk -F/ '{print $NF" "$0}' | sort -u -k1,1 | cut -d' ' -f2); do i=$((i+1)); cp "$f" "$PH/seq/$(printf %05d $i).jpg"; done; echo "$i quadros"
ffmpeg -v error -y -framerate "$3" -i "$PH/seq/%05d.jpg" -vf 'crop=trunc(iw/2)*2:trunc(ih/2)*2' -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -movflags +faststart "$SAIDA/$4.mp4" && python3 "$P/tira.py" "$PH/seq" "$SAIDA/$4" "$3"; ls -la "$SAIDA"
