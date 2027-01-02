# esboco.sh <plano> [t0 passo n] [video]: motor + medidas + folhas de boneco em cinza, sem Blender (rápido)
set -e
A=video/etapa1/andar; N=$1; T0=${2:-0.4}; DT=${3:-0.04}; M=${4:-24}
git fetch -q --depth 1 origin etapa1-chao && git archive FETCH_HEAD video/etapa1/chao/chao.py | tar x -C $PH
C=$PH/video/etapa1/chao; E=${ESQ:-$A/esqueleto_prov.json}; export PYTHONDONTWRITEBYTECODE=1
time python3 $A/passos.py $N $E $C $PH/$N.npz
python3 $A/mede.py $PH/$N.npz $E $C $SAIDA/${N}_curva
python3 $A/esboco.py $PH/$N.npz $E $C lado $SAIDA/${N}_lado folha $T0 $DT $M &
python3 $A/esboco.py $PH/$N.npz $E $C frente $SAIDA/${N}_frente folha $T0 $DT 12 &
python3 $A/esboco.py $PH/$N.npz $E $C cima $SAIDA/${N}_cima folha $T0 $DT 24 &
wait
[ "$5" = video ] && python3 $A/esboco.py $PH/$N.npz $E $C tres $SAIDA/${N}_esboco video
cp $PH/$N.npz $SAIDA/
