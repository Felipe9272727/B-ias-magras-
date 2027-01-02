# ab_prova.sh <plano> <parte> <de quantas> [velho]: um plano da abertura da LUZ com os bichos em cinza, do movimento ao filme. velho = como a LUZ tinha (planos_ab.py e motor dela); sem isso, o planos_ab.py deste ramo e o motor daqui. de quantas = 0: só as medidas
set -e
A=video/etapa1/andar; export PLANO=$1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1; I=$2; DE=$3; . $A/versoes.txt; B=$PH/b/video/etapa1; mkdir -p $PH/b $PH/m
pega() { git fetch -q --depth 1 origin $1 && git archive $1 $2 | tar x -C $3; }
pega $ab_luz video/etapa1/luz/ab $PH; pega $ab_praia video/etapa1/praia $PH/b; pega $chao video/etapa1/chao $PH/b; pega $corpo video/etapa1/corpo .; AB=$PH/video/etapa1/luz/ab
if [ "$4" = velho ]; then pega $ab_andar video/etapa1/andar $PH/b; else cp -r $A $B/; cp video/etapa1/luz/ab/planos_ab.py $AB/; cat $A/ab_camera.py >> $AB/cameras_ab.py; fi
gh release download etapa1-insumos -p $boneco -p corpo_esqueleto_v8.json -p andar_praia_v5.npz -D $PH; E=$PH/corpo_esqueleto_v8.json; T0=$(date +%s)
if [ "$4" = velho ]; then python3 $AB/mov_ab.py $PLANO $B $E $PH/m; else python3 $A/ab_mov.py $PLANO $AB $B $E $PH/andar_praia_v5.npz $PH/m; fi | grep "BICHO\|SOLTA\|CONCHA\|trecho"; echo "MOTOR $(( $(date +%s) - T0 )) s"
if [ $I = 0 ]; then mkdir -p $SAIDA/mov; cp $PH/m/*.npz $SAIDA/mov/; python3 $A/ab_mede.py $PH/m $A/formas.npz $E $AB $B $PLANO 2>&1 | tee $SAIDA/medidas.txt
  for f in $(ls $PH/m/ab_*.npz | head -4); do echo "$(basename $f)"; PYTHONPATH=$A python3 $A/atravessa.py $f $A/formas.npz $E 4 2>&1 | head -6; done | tee $SAIDA/atravessa.txt || true; fi
[ $DE = 0 ] && exit 0
read Q0 Q1 <<< $(python3 -c "
import re; n=int(re.search(r'\b$PLANO=(\d+)', open('$AB/planos_ab.py').read())[1]); print(n*$I//$DE, n*($I+1)//$DE-1)")
unset OMP_NUM_THREADS; $BLENDER -b --python-exit-code 7 -P $A/ab_cinza.py -- $PH/m $AB $B $PH/$boneco $PH/q $Q0 $Q1 ${LARGURA:-960} | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$"
mkdir -p $SAIDA/filme; cp $PH/q/*.jpg $SAIDA/filme/; ffmpeg -loglevel error -y -framerate 30 -start_number $Q0 -i $PH/q/%05d.jpg -crf 21 -c:v libx264 -preset slow -g 30 -pix_fmt yuv420p -movflags +faststart $SAIDA/${PLANO}_$I.mp4
