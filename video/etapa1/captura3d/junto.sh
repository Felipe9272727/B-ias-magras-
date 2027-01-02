# junto.sh <erro %|sem>: os cinco casos como cinco filmagens do mesmo bicho; primeiro cada um sozinho, depois com os ossos juntos
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy 2>&1 | tail -1
git fetch -q --depth 1 origin 4894122829ec35e0e00f4bc51dbeceee22e94222 && git archive FETCH_HEAD video/etapa1/andar | tar x -C $PH
V="visto do corpo\|ESCORREG\|^CORPO\|^CÂM"; C="anda freia vira rapido ajeita"; T=
for c in $C; do
  python3 $A/inventa.py $c $PH/video/etapa1/andar $SAIDA/$c $1 > /dev/null
  python3 $A/ajusta.py $SAIDA/$c.json $SAIDA/$c.npz | grep "ordem"
  echo "SOZINHO $1 $c"; python3 $A/prova.py $SAIDA/$c.npz $SAIDA/${c}_verdade.npz $SAIDA/$c.json | grep "$V"
  T="$T $SAIDA/$c"
done
for volta in 1 2; do
  OPENBLAS_NUM_THREADS=4 python3 $A/ossos.py $T
  for c in $C; do
    python3 $A/ajusta.py $SAIDA/$c.json $SAIDA/${c}_n.npz de $SAIDA/$c.npz | grep "ordem"
    mv $SAIDA/${c}_n.npz $SAIDA/$c.npz
    echo "JUNTO volta $volta $1 $c"; python3 $A/prova.py $SAIDA/$c.npz $SAIDA/${c}_verdade.npz $SAIDA/$c.json | grep "$V"
  done
done
