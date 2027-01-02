set -e
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/mede.py
python3 video/etapa1/pele/folha_mede.py $SAIDA/cru $SAIDA; rm -rf $SAIDA/cru
