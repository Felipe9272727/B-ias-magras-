#!/bin/bash
# costura.sh <areia aprovada> <andar novo.npz> <nome novo> "<TROCA do ensaio aprovado>" [andar com que a aprovada foi feita, se ela não tem o número dos grãos]
# troca só as pegadas: simula de novo na mesma caixa com as patas novas e guarda no release chao_reacao_<nome novo>.npz, com a cova grão a grão igual à aprovada
set -e; AQUI="$(cd "$(dirname "$0")" && pwd)"; V=chao_reacao_$1.npz; export MAOS=1 TROCA="$4"; T=$PH/costura; mkdir -p $T/num $T/novo; for a in $V $2 $5; do [ -f $PH/$a ] || gh release download etapa1-insumos -p $a -D $PH; done
if python3 -c "import numpy as np, sys; sys.exit('quais' in np.load('$PH/$V', allow_pickle=False).files)"; then IDS=$PH/$V COMO=$PH/$V python3 $AQUI/buraco.py $T/num 19.0 .75 x $PH/$5; else cp $PH/$V $T/num/; fi
COMO=$PH/$V python3 $AQUI/buraco.py $T/novo 19.0 .75 $3 $PH/$2; cp $T/novo/buraco.jpg $SAIDA/$3.jpg
python3 $AQUI/costura.py $T/num/$V $T/novo/chao_reacao_$3.npz $T/chao_reacao_$3.npz "$4" $PH/$2
[ -n "$SEM_RELEASE" ] || gh release upload etapa1-insumos $T/chao_reacao_$3.npz --clobber
