# corta.sh <membros|tudo> <arquivo> [cru.npz|novo] [sobe]: recorta (ou aproveita o recorte cru do release), fecha os lados que o escaneamento nao viu e guarda
C=""; [ "${3##*.}" = npz ] && C="$3"
bash video/etapa1/corpo/prepara.sh corpo_base_v0.npz corpo_base_v0.blend $C > /dev/null || exit 1
$BLENDER -b $PH/corpo_base_v0.blend --python-exit-code 7 -P video/etapa1/corpo/corta.py -- "$1" "$2" $C; R=$?
if [ "$4" = sobe ]; then for a in "$PH/$2_cru.npz" "$PH/$2.npz"; do [ -f "$a" ] && gh release upload etapa1-insumos "$a" --clobber && ls -la "$a"; done; fi
exit $R
