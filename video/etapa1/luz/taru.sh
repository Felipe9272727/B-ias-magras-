# taru.sh <saida.blend> [fotos=1]: veste o Taru (corpo + pele + rosto), guarda no release e, com fotos=1, confere que o arquivo pronto dá a mesma imagem que a montagem na hora.   taru.sh pele: só a memória do corpo com pele e sem rosto
L=$(cd "$(dirname "$0")" && pwd); export ESQ=corpo_esqueleto_v1.json ROSTO=${ROSTO:-v1_previa} TCORPO=${TCORPO:-v4}; U=https://github.com/Felipe9272727/B-ias-magras-; R=$U/releases/download/etapa1-insumos; bash "$L/traz.sh" || exit 3
foto() { N=$1; shift; mkdir -p "$SAIDA/$N"; "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$SAIDA/$N cena=luz/cena_a.py mov=cenaA.npz quadros=${Q:-192} res=1920x1080 amostras=32 "$@" > "$SAIDA/$N.log" 2>&1; S=$?; grep "^CORPO\|^TARU\|QUADRO\|MEMORIA\|AVISO\|Error\|ESCONDE\|CENA PRONTA\|line " "$SAIDA/$N.log" | cut -c1-260; [ $S = 0 ] || { tail -30 "$SAIDA/$N.log" | cut -c1-300; exit $S; }; }
[ "$1" = pele ] && { foto pele corpo=pele_krav_v4.blend; exit 0; }
while read -r b v; do D=$PH/_t_$b; git init -q "$D"; (cd "$D" && git fetch -q --depth 1 --filter=blob:none "$U.git" "$v" && git sparse-checkout set --no-cone "/video/etapa1/$b/" && git checkout -q FETCH_HEAD) || { echo "ERRO ao trazer $b $v"; exit 3; }; mkdir -p "$PH/taru/video/etapa1"; cp -r "$D/video/etapa1/$b" "$PH/taru/video/etapa1/"; echo "TARU usa $b $v"; done < "$L/taru.txt"
for f in corpo_krav_$TCORPO.blend corpo_esqueleto_$TCORPO.json rosto_$ROSTO.blend rosto_esqueleto_$ROSTO.json; do [ -f "$PH/$f" ] || curl -fsSL --retry 4 -o "$PH/$f" "$R/$f" || { echo "ERRO ao baixar $f"; exit 3; }; done
"$BLENDER" -b --python-exit-code 7 -P "$L/taru.py" -- "$PH/$1" 2>&1 | grep -v "^$\|^Info"; [ "${PIPESTATUS[0]}" = 0 ] || exit 7
gh release upload etapa1-insumos "$PH/$1" --clobber && echo "NO RELEASE $1"
[ "$2" = fotos=1 ] || exit 0
foto pronto corpo=$1; foto nahora corpo=monta
python3 - "$SAIDA" ${Q:-192} <<'P'
import sys, numpy as np; from PIL import Image
a, b = (np.asarray(Image.open(f'{sys.argv[1]}/{n}/q{int(sys.argv[2]):05d}.png').convert('RGB')).astype(int) for n in ('pronto', 'nahora')); d = np.abs(a - b).max(2)
print('IGUAL? maior diferença', d.max(), 'de 255; média %.4f; pontos com mais de 2: %d de %d' % (d.mean(), (d > 2).sum(), d.size))
if d.max() > 2: Image.fromarray(np.clip(d * 20, 0, 255).astype(np.uint8)).save(sys.argv[1] + '/diferenca.png')
P
