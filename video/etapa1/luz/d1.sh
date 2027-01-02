# d1.sh: o close da pinça esquerda (demo 10 a 15 s) com o gesto provisório e o corpo de verdade.  uso: d1.sh <nome> <quadros> chave=valor...    GESTO=<insumo .npz do ANDAR> troca o gesto
L=$(cd "$(dirname "$0")" && pwd); export ESQ=${ESQ:-corpo_esqueleto_v1.json}; N=$1; Q=$2; shift 2; bash "$L/traz.sh" || exit 3
G=${GESTO:-$PH/gesto_d1.npz}; [ -n "$GESTO" ] || python3 "$L/gesto_d1.py" "$PH/cenaA.npz" "$PH/krav_esqueleto.json" "$G" || exit 4
bash "$L/corpo_real.sh" "$N" 2 cena=luz/cena_a.py cameras=luz/cameras_demo.py mov="$G" quadros="$Q" "$@"
