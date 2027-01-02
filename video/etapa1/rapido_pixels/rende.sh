# rende.sh <nome> chave=valor...     a Cena A com a janela e as variantes do rende.py. Deixa em $SAIDA/<nome>: q*.png (nativo), uma pasta por variante, guia/*.npz, cam*.json e tempos.jsonl
N=$1; shift; R=$(cd "$(dirname "$0")" && pwd); L=$R/../luz; D=$SAIDA/$N; mkdir -p "$D"; bash "$L/traz.sh" || exit 3; case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" || exit 3;; esac
"$BLENDER" -b --python-exit-code 7 -P "$R/rende.py" -- nome=$N saida=$D cena=luz/cena_a.py mov=cenaA.npz res=1920x1080 amostras=64 "$@" 2>&1 | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$\|^Info\|^COR\|^MEM"; S=${PIPESTATUS[0]}
[ -d "$D/guia" ] && { python3 -m venv $PH/v && $PH/v/bin/pip -q install numpy OpenEXR > /dev/null 2>&1; $PH/v/bin/python -I "$R/guia.py" "$D/guia" || S=8; }
exit "$S"
