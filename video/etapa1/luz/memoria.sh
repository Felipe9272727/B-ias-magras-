# memoria.sh <nome> <quadro> [argumentos] -- <variante> ...: pico de memória da máquina num quadro de 1080 linhas, uma variante por processo (1 amostra: a memória não depende das amostras)
# variante = argumentos do render.py separados por vírgula ("fundo=0,alivia=0"), ou "nada"
L=$(cd "$(dirname "$0")" && pwd); export ESQ=corpo_esqueleto_v1.json; bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; A=(); while [ "$1" != "--" ]; do A+=("$1"); shift; done; shift
for v in "$@"; do x=(); [ "$v" = nada ] || IFS=, read -ra x <<< "$v"; l=$SAIDA/_log.txt; : > $l
  "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena=luz/cena_a.py mov=cenaA.npz corpo=corpo_krav_v1.blend saida=$SAIDA prefixo=m quadros=$Q res=1920x1080 amostras=1 formato=jpg refaz=1 "${A[@]}" "${x[@]}" --cycles-print-stats > $l 2>&1 & p=$!; pico=0; onde=""; antes=0
  while kill -0 $p 2>/dev/null; do r=$(awk '/VmRSS/{print int($2/1024)}' /proc/$p/status 2>/dev/null); r=${r:-0}; f=$(tail -c 400 $l | tr '\r' '\n' | tail -1 | sed 's/.*Time:[^|]*|//' | cut -c1-110)
    [ $r -gt $pico ] && { pico=$r; onde=$f; }; [ $((r - antes)) -gt 600 ] && { echo "   subiu para $r MB em: $f"; antes=$r; }; sleep .5; done; wait $p; c=$?
  echo "PICO $N $v: $pico MB (saida $c) em: $onde"; [ "$v" = nada ] && grep -A75 "Scene stats\|Mesh:\|Geometry:" $l | cut -c1-120 | head -90; grep "^PRAIA\|^JUNTOS\|QUADRO\|Error\|CPU only\|MEMORIA" $l | cut -c1-900; done; rm -f $SAIDA/_log.txt
