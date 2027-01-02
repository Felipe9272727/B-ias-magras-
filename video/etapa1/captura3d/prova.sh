# prova.sh <caso>: inventa a filmagem, ajusta e compara com a verdade
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy 2>&1 | tail -1
git fetch -q --depth 1 origin 4894122829ec35e0e00f4bc51dbeceee22e94222 && git archive FETCH_HEAD video/etapa1/andar | tar x -C $PH
python3 $A/inventa.py $1 $PH/video/etapa1/andar $SAIDA/$1
python3 $A/ajusta.py $SAIDA/$1.json $SAIDA/$1.npz $2 $3
python3 $A/prova.py $SAIDA/$1.npz $SAIDA/${1}_verdade.npz $SAIDA/$1.json $SAIDA/$1.jpg
# gabarito: o mesmo ajuste começando da câmera certa. Se o custo dele for bem menor, o ajuste acima parou num buraco raso
read E F < <(python3 -c "import numpy as np;v=np.load('$SAIDA/${1}_verdade.npz');print(float(v['elev']),float(v['foco']))")
echo "=== GABARITO (câmera certa no começo)"; python3 $A/ajusta.py $SAIDA/$1.json $SAIDA/${1}_gab.npz $E $F | grep "fim\|ordem"
python3 $A/prova.py $SAIDA/${1}_gab.npz $SAIDA/${1}_verdade.npz $SAIDA/$1.json | grep "mundo\|corpo\|CÂM\|DIRE"
# leva para o corpo do Krávi e mostra os três quadros
ESQ=$PH/video/etapa1/andar/esqueleto_prov.json
gh release download etapa1-insumos -p corpo_esqueleto_v1.json -D $PH 2>/dev/null && ESQ=$PH/corpo_esqueleto_v1.json
python3 $A/para_krav.py $SAIDA/$1.npz $ESQ $1 $SAIDA/$1
python3 $A/tres_quadros.py $SAIDA/$1.json $SAIDA/$1.npz $SAIDA/${1}_krav.npz $SAIDA/${1}_tres
