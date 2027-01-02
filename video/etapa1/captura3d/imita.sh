# imita.sh: o que esperar do caso real. Dois trechos inventados com os buracos, a confiança, o apoio e o erro de marcação de lado1 e freada1, sem medida dos ossos; depois os mesmos com cinco fotos soltas a mais
set -e
A=video/etapa1/captura3d; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A OPENBLAS_NUM_THREADS=1
pip install --quiet --break-system-packages numpy scipy 2>&1 | tail -1
git fetch -q --depth 1 origin 4894122829ec35e0e00f4bc51dbeceee22e94222 && git archive FETCH_HEAD video/etapa1/andar | tar x -C $PH
V="visto do corpo\|no mundo\|ESCORREG\|^CORPO\|^CÂM"; T=; F=
for c in lado1 freada1; do
  python3 $A/inventa.py $c $PH/video/etapa1/andar $SAIDA/$c sem $A/pontos/$c.json | grep imita
  python3 $A/medida.py $SAIDA/$c.json $A/medida.json $SAIDA/$c.json | grep ENTROU
  python3 $A/ajusta.py $SAIDA/$c.json $SAIDA/$c.npz 28,40,52 2600,6000 | grep ordem
  echo "SOZINHO $c"; python3 $A/prova.py $SAIDA/$c.npz $SAIDA/${c}_verdade.npz $SAIDA/$c.json | grep "$V"; T="$T $SAIDA/$c"
done
mkdir -p $PH/a; cp $SAIDA/lado1* $SAIDA/freada1* $PH/a/
passa() {                                                       # passa <rótulo> <trechos...>: duas voltas de ossos juntos e reajuste
  r=$1; shift
  for volta in 1 2; do
    OPENBLAS_NUM_THREADS=4 python3 $A/ossos.py "$@" | grep ERRO
    for f in "$@"; do python3 $A/ajusta.py $f.json ${f}_n.npz de $f.npz > /dev/null; mv ${f}_n.npz $f.npz; done
  done
  for c in lado1 freada1; do echo "$r $c"; python3 $A/prova.py $SAIDA/$c.npz $SAIDA/${c}_verdade.npz $SAIDA/$c.json $SAIDA/${c}_$r.jpg | grep "$V"; done
}
passa DOIS $T
for c in anda:20 freia:45 vira:30 rapido:15 ajeita:40; do
  k=${c#*:}; c=${c%:*}; f=$SAIDA/foto_$c
  python3 $A/inventa.py $c $PH/video/etapa1/andar $PH/$c sem > /dev/null
  python3 $A/corta.py $PH/$c $k $f real
  python3 $A/medida.py $f.json $A/medida.json $f.json | grep ENTROU
  python3 $A/ajusta.py $f.json $f.npz 28,40,55 2600,6000 > /dev/null; F="$F $f"
done
cp $PH/a/* $SAIDA/
passa COM_FOTOS $T $F
