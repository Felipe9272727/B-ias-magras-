bash video/etapa1/corpo/prepara.sh corpo_base_v0.npz corpo_base_v0.blend && $BLENDER -b $PH/corpo_base_v0.blend --python-exit-code 7 -P video/etapa1/corpo/pesos_teste.py -- "$@"
