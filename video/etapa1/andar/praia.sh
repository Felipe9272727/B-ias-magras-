# praia.sh <N>[de<M>] [horas a olhar…]: o andar dos planos (a) e (b) da demo, medidas e quadros em cinza nas câmeras da PRAIA. 5de4 = só os consertos de praia_retoque.py em cima da v4, sem motor. O npz vai ao release como andar_praia_v<N>.npz
set -e
A=video/etapa1/andar; N=${1%de*}; case $1 in *de*) DE=${1#*de};; esac; shift; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}; mkdir -p $PH
. $A/versoes.txt; R=$PWD
pega() { git fetch -q --depth 1 origin $1 && git archive $1 $2 | tar x -C $3; }
pega $chao_praia video/etapa1/chao $PH; pega $praia video/etapa1/praia $PH
pega $corpo video/etapa1/corpo .
PR=$PH/video/etapa1/praia; C=$PH/video/etapa1/chao; E=$R/$A/esqueleto_krav.json; Z=$PH/andar_praia_v$N.npz
gh release download etapa1-insumos -p $boneco -D $PH --clobber
[ -n "$PRONTO" ] && gh release download etapa1-insumos -p andar_praia_v$N.npz -D $PH || { if [ -n "$DE" ]; then gh release download etapa1-insumos -p andar_praia_v$DE.npz -D $PH --clobber; python3 $A/praia_retoque.py $PH/andar_praia_v$DE.npz $E $Z; else python3 $A/praia_anda.py $PR $C $E $Z; fi; gh release upload etapa1-insumos $Z; }
cp $Z $SAIDA/
( echo "VERSOES praia ${praia:0:7} chao ${chao_praia:0:7} $boneco"; PYTHONPATH=$R/$A:$PR:$C python3 $A/praia_mede.py $Z $A/formas.npz $E; PYTHONPATH=$R/$A:$PR:$C python3 $A/atravessa.py $Z $A/formas.npz $E 12 $R/$A/praia_cam.py ) 2>&1 | tee $SAIDA/medidas.txt || true
export HORAS="$*"; PRAIA=$PR $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $Z $E $C filme $PH/qp 0 1 CY 960 $PH/$boneco perto argila | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$"
cp $PH/qp/*.jpg $SAIDA/
