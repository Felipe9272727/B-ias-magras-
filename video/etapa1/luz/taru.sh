# taru.sh [NIVEL=foto] [Q=271] <saida.blend> [fotos=1]: veste o Taru (corpo + pele + rosto), guarda no release e, com fotos=1, confere que o arquivo pronto dá a mesma imagem que a montagem na hora.   taru.sh pele: só a memória do corpo com pele e sem rosto
while [[ $1 =~ ^[A-Z]+= ]]; do export "$1"; shift; done; L=$(cd "$(dirname "$0")" && pwd); export PELE=${PELE:-pele_krav_v9.blend} ROSTO=${ROSTO:-v1} TCORPO=${TCORPO:-v8}; U=https://github.com/Felipe9272727/B-ias-magras-; R=$U/releases/download/etapa1-insumos; bash "$L/traz.sh" || exit 3
foto() { N=$1; shift; mkdir -p "$SAIDA/$N"; "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$SAIDA/$N cena=luz/cena_a.py mov=cenaA.npz quadros=${Q:-192} res=1920x1080 amostras=32 "$@" > "$SAIDA/$N.log" 2>&1; S=$?; grep "^CORPO\|^TARU\|QUADRO\|MEMORIA\|AVISO\|Error\|ESCONDE\|CENA PRONTA\|line " "$SAIDA/$N.log" | cut -c1-260; [ $S = 0 ] || { tail -30 "$SAIDA/$N.log" | cut -c1-300; exit $S; }; }
[ "$1" = pele ] && { foto pele corpo=pele_krav_v4.blend; exit 0; }
bash "$L/traz_taru.sh" "$1" || exit 3; export TARU=$(echo "$1" | sed -n 's/^taru_pronto_\(v[0-9]*\).*/\1/p')
for f in corpo_krav_$TCORPO.blend rosto_$ROSTO.blend $PELE; do [ -f "$PH/$f" ] || curl -fsSL --retry 4 -o "$PH/$f" "$R/$f" || { echo "ERRO ao baixar $f"; exit 3; }; done
gh release view etapa1-insumos --json assets -q ".assets[].name" | grep -qx "$1" && { echo "ERRO: $1 já existe no release; use nome novo"; exit 6; }
"$BLENDER" -b --python-exit-code 7 -P "$L/taru.py" -- "$PH/$1" 2>&1 | grep -v "^$\|^Info"; [ "${PIPESTATUS[0]}" = 0 ] || exit 7
gh release upload etapa1-insumos "$PH/$1" && echo "NO RELEASE $1" || { echo "ERRO: $1 já existe no release; use nome novo"; exit 6; }
[ "$2" = fotos=1 ] || exit 0
foto pronto corpo=$1; foto nahora corpo=monta
python3 - "$SAIDA" ${Q:-192} <<'P'
import sys, numpy as np; from PIL import Image
a, b = (np.asarray(Image.open(f'{sys.argv[1]}/{n}/q{int(sys.argv[2]):05d}.png').convert('RGB')).astype(int) for n in ('pronto', 'nahora')); d = np.abs(a - b).max(2)
print('IGUAL? maior diferença', d.max(), 'de 255; média %.4f; pontos com mais de 2: %d de %d' % (d.mean(), (d > 2).sum(), d.size))
if d.max() > 2: Image.fromarray(np.clip(d * 20, 0, 255).astype(np.uint8)).save(sys.argv[1] + '/diferenca.png')
P
