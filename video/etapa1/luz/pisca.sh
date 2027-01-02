# pisca.sh <nome> <quadros> <janela> <opções do jeito A, com ; no lugar de espaço, ou - para nenhuma> <opções do jeito B, ou nao para medir só o A> chave=valor... (plano=a e plano=b passam pelo script da PRAIA)   o mesmo pedaço do quadro em movimento, de dois jeitos, lado a lado a 1:1, e quanto cada um pisca
N=$1; Q=$2; J=$3; A=$4; B=$5; shift 5; L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" || exit 3; mkdir -p "$SAIDA/$N"
W=$(printf '%s\n' "$@" | sed -n 's/^plano=\([ab]\)$/\1/p'); F="$PH/blocos/video/etapa1/praia"; [ -n "$W" ] && { sed -i "s/^luz .*/luz $(git -C "$L" rev-parse HEAD)/" "$F/blocos.txt"; mkdir -p "$PH/praia"; }
pinta() { if [ -n "$W" ]; then local a=(); for x in "$@"; do case "$x" in plano=*) ;; *) a+=("$x");; esac; done; PH=$PH/praia bash "$F/demo.sh" 1/1 "$Q" "${a[@]}"; else "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- quadros=$Q "$@"; fi; }
for k in A B; do v=${!k}; [ "$v" = nao ] && continue; [ "$v" = - ] && v=; D=$SAIDA/_$k; mkdir -p "$D"
  pinta nome=$N$k saida=$D janela=$J res=1920x1080 amostras=64 formato=png "$@" ${v//;/ } > "$SAIDA/$N/$k.log" 2>&1 || { tail -30 "$SAIDA/$N/$k.log" | cut -c1-300; exit 7; }; grep "^RECORTA\|^TAMANHO\|QUADRO\|MEDIDA\|AVISO" "$SAIDA/$N/$k.log" | cut -c1-220 | sed "s/^/$k /" | tail -12; done
for k in A B; do [ -d "$SAIDA/_$k" ] && ffmpeg -loglevel error -y -framerate 30 -pattern_type glob -i "$SAIDA/_$k/q*.png" -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p "$SAIDA/$N/$N$k.mp4"; done
[ -d "$SAIDA/_B" ] && ffmpeg -loglevel error -y -i "$SAIDA/$N/${N}A.mp4" -i "$SAIDA/$N/${N}B.mp4" -filter_complex "hstack,loop=3:size=300" -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p "$SAIDA/$N/$N.mp4"; for k in A B; do [ -d "$SAIDA/_$k" ] && for q in $(ls "$SAIDA/_$k" | grep png | awk 'NR<4'); do cp "$SAIDA/_$k/$q" "$SAIDA/$N/$k$q"; done; done
python3 - "$SAIDA" <<'P'
import glob, sys, numpy as np; from PIL import Image
q = [np.stack([np.asarray(Image.open(f).convert('L')).astype(np.float32) for f in sorted(glob.glob(f'{sys.argv[1]}/_{k}/q*.png'))]) for k in 'AB' if glob.glob(f'{sys.argv[1]}/_{k}/q*.png')]
for k, v in zip('AB', q):
    d2 = np.abs(v[:-2] - 2 * v[1:-1] + v[2:]) / 2; d1 = np.abs(np.diff(v, axis=0)); print('PISCA', k, 'quadros', len(v), '| de um quadro para o outro: média %.3f' % d1.mean(), '| salto que vai e volta (cintilação): média %.3f, 1%% pior %.1f, 0,1%% pior %.1f, pontos acima de 20: %.4f%%' % (d2.mean(), *np.percentile(d2, (99, 99.9)), 100 * (d2 > 20).mean()), '| brilho %.2f' % v.mean())
if len(q) == 2: d = np.abs(q[0] - q[1]); print('A x B no mesmo quadro: média %.2f, pior %.0f' % (d.mean(), d.max()))
P
rm -rf "$SAIDA"/_A "$SAIDA"/_B
