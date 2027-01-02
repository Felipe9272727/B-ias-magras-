# conjunto.sh <trecho1:elevações> <trecho2:elevações> ...: filmagens do MESMO animal. Cada uma sozinha, depois os ossos juntos, e todas de novo com o osso comum
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy opencv-python-headless 2>&1 | tail -1
git fetch -q --depth 1 origin etapa1-captura2d && git archive FETCH_HEAD video/etapa1/captura2d | tar x -C $PH
gh release download etapa1-insumos -p corpo_esqueleto_v1.json -D $PH
T=
if [ "$1" = fotos ]; then shift; set -- "$@" $(python3 $A/fotos.py $A/pontos/vistas1.json $PH | sed 's/$/:30,45,60/'); fi
for x in "$@"; do
  c=${x%%:*}; O=$A/pontos; case $c in foto*) O=$PH;; esac; e=20,32,44; case $x in *:*) e=${x#*:};; esac
  python3 $A/medida.py $O/$c.json $A/medida.json $SAIDA/$c.json
  python3 $A/ajusta.py $SAIDA/$c.json $SAIDA/$c.npz $e 2600,6000 | grep "ordem\|imagem"
  T="$T $SAIDA/$c"
done
for volta in 1 2; do
  OPENBLAS_NUM_THREADS=4 python3 $A/ossos.py $T
  for f in $T; do python3 $A/ajusta.py $f.json ${f}_n.npz de $f.npz | grep "ordem"; mv ${f}_n.npz $f.npz; done
done
for x in "$@"; do
  c=${x%%:*}; case $c in foto*) python3 $A/relata.py $SAIDA/$c.json $SAIDA/$c.npz | grep "CORPO\|CASCO por\|FORMA"; continue;; esac
  echo "=== $c"; python3 $A/relata.py $SAIDA/$c.json $SAIDA/$c.npz > $SAIDA/$c.txt; cat $SAIDA/$c.txt
  python3 $A/para_krav.py $SAIDA/$c.npz $PH/corpo_esqueleto_v1.json $c $SAIDA/$c | tee -a $SAIDA/$c.txt
  python3 $A/tres_quadros.py $SAIDA/$c.json $SAIDA/$c.npz $SAIDA/${c}_krav.npz $SAIDA/${c}_tres $PH/video/etapa1/captura2d
done
