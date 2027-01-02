# real.sh <trecho> [elevações] [focos]: ajusta um trecho filmado de verdade (pontos/<trecho>.json, vindo do captura2d) e mostra os três quadros
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy opencv-python-headless 2>&1 | tail -1
git fetch -q --depth 1 origin etapa1-captura2d && git archive FETCH_HEAD video/etapa1/captura2d | tar x -C $PH
S=$SAIDA/$1
python3 $A/medida.py $A/pontos/$1.json $A/medida.json $S.json
python3 $A/ajusta.py $S.json $S.npz ${2:-20,32,44} ${3:-2600,6000}
python3 $A/relata.py $S.json $S.npz
gh release download etapa1-insumos -p corpo_esqueleto_v1.json -D $PH
python3 $A/para_krav.py $S.npz $PH/corpo_esqueleto_v1.json $1 $S
python3 $A/tres_quadros.py $S.json $S.npz ${S}_krav.npz ${S}_tres $PH/video/etapa1/captura2d
