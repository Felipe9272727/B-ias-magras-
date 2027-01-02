# praia.sh <pedaço, ex 1/1> <quadros> chave=valor...: os planos (a) e (b) da PRAIA com o bicho vestido e a caminhada de blocos.txt, em pasta própria ($PH/praia). Um caminho só para ensaio, cena pronta e placa. Antes: traz.sh
L=$(cd "$(dirname "$0")" && pwd); V() { awk -v k="$1" '$1==k{print $2}' "$L/blocos.txt"; }; Z=${PHP:-$PH/praia}; F=$PH/blocos/video/etapa1/praia; C=$(V taru); mkdir -p "$Z"; rm -f "$Z"/_*/.git/index.lock
sed -i "s/^luz .*/luz ${LUZ_PRAIA:-$(git -C "$L" rev-parse HEAD)}/" "$F/blocos.txt"
[ -f "$PH/$C" ] || { curl -fsSL --retry 4 -o "$PH/$C.$$" "https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/$C" && mv "$PH/$C.$$" "$PH/$C"; } || exit 3; ln -sf "$PH/$C" "$Z/$C"; PH=$Z bash "$L/traz_taru.sh" "$C" || exit 3
exec env -u MOV -u CORPO -u CENA PRAIA_DEMO="$F" ESQ="$(V esqueleto)" PH="$Z" bash "$F/demo.sh" "$1" "$2" cena=luz/praia_taru.py corpo="$C" andar="$(V andar_praia)" "${@:3}"
