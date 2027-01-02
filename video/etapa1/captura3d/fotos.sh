# fotos.sh <erro %|sem>: prova das fotos soltas. Cinco quadros do mesmo bicho, cada um com a sua câmera e a sua pose, ossos e casco iguais em todos
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy 2>&1 | tail -1
git fetch -q --depth 1 origin 4894122829ec35e0e00f4bc51dbeceee22e94222 && git archive FETCH_HEAD video/etapa1/andar | tar x -C $PH
C="anda freia vira rapido ajeita"; T=
for c in $C; do
  python3 $A/inventa.py $c $PH/video/etapa1/andar $PH/$c $1 > /dev/null
  for k in 12 37; do
    f=$SAIDA/${c}_f$k; python3 $A/corta.py $PH/$c $k $f
    python3 $A/ajusta.py $f.json $f.npz 28,40,55 1900,3600 | grep "ordem"; T="$T $f"
  done
done
for volta in 1 2 3; do
  python3 $A/ossos.py $T
  for f in $T; do python3 $A/ajusta.py $f.json ${f}_n.npz de $f.npz | grep "ordem" | cut -c1-160; mv ${f}_n.npz $f.npz; done
done
python3 $A/ossos.py $T | tail -1
