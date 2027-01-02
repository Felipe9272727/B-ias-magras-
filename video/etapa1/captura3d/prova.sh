# prova.sh <caso>: inventa a filmagem, ajusta e compara com a verdade
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy 2>&1 | tail -1
git fetch -q --depth 1 origin etapa1-andar && git archive FETCH_HEAD video/etapa1/andar | tar x -C $PH
python3 $A/inventa.py $1 $PH/video/etapa1/andar $SAIDA/$1
python3 $A/ajusta.py $SAIDA/$1.json $SAIDA/$1.npz $2 $3
python3 $A/prova.py $SAIDA/$1.npz $SAIDA/${1}_verdade.npz $SAIDA/$1.json $SAIDA/$1.jpg
