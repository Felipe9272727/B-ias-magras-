# monta.sh <pecas.npz> <saida.blend> <tudo|pata_D1,pinca_E> <script de prova> [argumentos da prova...]
bash video/etapa1/corpo/prepara.sh corpo_base_v0.npz corpo_base_v0.blend "$1" > /dev/null || exit 1
$BLENDER -b $PH/corpo_base_v0.blend --python-exit-code 7 -P video/etapa1/corpo/monta.py -- "$1" "$2" "$3" || exit 1
B="$PH/$2"; shift 3; [ -n "$1" ] || exit 0; S="$1"; shift; cp $SAIDA/krav_esqueleto.json $PH/
$BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/$S -- "$B" $PH/krav_esqueleto.json "$@"
