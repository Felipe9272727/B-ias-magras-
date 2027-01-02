# monta.sh <pecas.npz> <saida.blend> <tudo|pata_D1,pinca_E> [sobe|nao] [cru.npz] : (remenda de novo se vier o recorte cru,) monta o boneco, acha as poses e guarda no release
bash video/etapa1/corpo/prepara.sh corpo_base_v0.npz corpo_base_v0.blend ${5:-$1} > /dev/null || exit 1
if [ -n "$5" ]; then $BLENDER -b $PH/corpo_base_v0.blend --python-exit-code 7 -P video/etapa1/corpo/corta.py -- tudo "${1%.npz}" "$5" || exit 1; fi
$BLENDER -b $PH/corpo_base_v0.blend --python-exit-code 7 -P video/etapa1/corpo/monta.py -- "$1" "$2" "$3" || exit 1
cp $SAIDA/krav_esqueleto.json $PH/; N=corpo_esqueleto_${2##*_}; cp $SAIDA/krav_esqueleto.json $PH/${N%.blend}.json
if [ "$4" = sobe ]; then for a in "$PH/$1" "$PH/$2" "$PH/${N%.blend}.json"; do gh release upload etapa1-insumos "$a" --clobber && ls -la "$a"; done; fi
