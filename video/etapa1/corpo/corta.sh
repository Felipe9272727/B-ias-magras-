# corta.sh <membros|tudo> <arquivo> [sobe]: recorta e, se pedido, guarda no release
bash video/etapa1/corpo/prepara.sh corpo_base_v0.npz corpo_base_v0.blend && $BLENDER -b $PH/corpo_base_v0.blend --python-exit-code 7 -P video/etapa1/corpo/corta.py -- "$1" "$2" || exit 1
if [ "$3" = sobe ]; then gh release upload etapa1-insumos "$PH/$2.npz" --clobber && ls -la "$PH/$2.npz"; fi
