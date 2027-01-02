set -e
nproc; free -g | head -2
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/explora.py
python3 video/etapa1/pele/regua.py $SAIDA/cru $SAIDA; cp $SAIDA/cru/textura*.jpg $SAIDA/; rm -rf $SAIDA/cru
