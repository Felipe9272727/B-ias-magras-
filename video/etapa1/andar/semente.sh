# semente.sh <primeira> <última>: sorteios de passadas da praia, quatro por vez
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PH=${PH:-$HOME/ph}; mkdir -p $PH; . $A/versoes.txt
pega() { git fetch -q --depth 1 origin $1 && git archive $1 $2 | tar x -C $3; }
pega $chao_praia video/etapa1/chao $PH; pega $praia video/etapa1/praia $PH
PR=$PH/video/etapa1/praia; C=$PH/video/etapa1/chao; E=$A/esqueleto_krav.json
for r in 0 1 2 3; do PYTHONPATH=$A:$PR:$C python3 $A/semente.py $PR $C $E $(seq $(($1+r)) 4 $2) > $SAIDA/s_$1_$r.txt 2>&1 & done
wait; cat $SAIDA/s_*.txt
