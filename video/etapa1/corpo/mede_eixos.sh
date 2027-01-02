# mede_eixos.sh <pecas.npz>: eixos, pivos e poses, sem abrir o Blender
bash video/etapa1/corpo/prepara.sh corpo_base_v0.npz "$1" > /dev/null; PY=$(command ls -d $HOME/blender/4.2/python/bin/python3.* | grep -v config | head -1)
export PYTHONPATH=$PH/pip; $PY video/etapa1/corpo/esqueleto.py $PH/$1 $SAIDA/esq_cru.json && $PY video/etapa1/corpo/pose.py $SAIDA/esq_cru.json $SAIDA/esq_pose.json
