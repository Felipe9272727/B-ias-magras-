# plano.sh <quadros> chave=valor...: um plano da abertura ($PLANO) chamado pelo placa.py, com os blocos já trazidos. Igual ao ab.sh, sem trazer nada e com o movimento em pasta própria, para dois planos poderem rodar juntos
A=$(cd "$(dirname "$0")" && pwd); L=$(dirname "$A"); Q=$1; shift; export PHAB=$PH/ab_$PLANO; mkdir -p "$PHAB"
[ -f "$PH/andar_praia_v5.npz" ] || { curl -fsSL --retry 4 -o "$PH/_apv5.$$" https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/andar_praia_v5.npz && mv "$PH/_apv5.$$" "$PH/andar_praia_v5.npz"; } || exit 4
[ -f "$PHAB/pronto" ] || { PYTHONDONTWRITEBYTECODE=1 python3 "$PH/blocos/video/etapa1/andar/ab_mov.py" "$PLANO" "$A" "$PH/blocos/video/etapa1" "$PH/krav_esqueleto.json" "$PH/andar_praia_v5.npz" "$PHAB" && touch "$PHAB/pronto"; } || exit 4
M=; [ -f "$PHAB/ab_0.npz" ] && M=$PHAB/ab_0.npz
exec "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena="$A/cena_ab.py" cameras="$A/cameras_ab.py" mov="$M" corpo="$(awk '$1=="taru"{print $2}' "$L/blocos.txt")" quadros="$Q" "$@"
