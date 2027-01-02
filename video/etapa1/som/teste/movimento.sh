# movimento.sh <pasta>: relogio da cena (ramo etapa1), cameras (ramo da LUZ) e, se ja rodar, o movimento do ANDAR sobre o CHAO; so le os ramos deles. Usar com "."
# Sai: tempo.json, cameras_a.py, teste.npz (movimento inventado) e, quando o motor dos outros roda, cenaA.npz. versoes.txt diz de que ponto de cada ramo veio.
( set +e; D=$1; AQUI=$(pwd); mkdir -p $D; cd "$(git rev-parse --show-toplevel)"; : > $D/versoes.txt
  for b in etapa1 etapa1-andar etapa1-chao etapa1-luz; do p=video/etapa1; [ $b != etapa1 ] && p=video/etapa1/${b#etapa1-}; git fetch -q --depth 1 origin $b && git archive FETCH_HEAD $p | tar x -C $D && echo "$b $(git log -1 --format='%h %cd' --date=iso FETCH_HEAD)" >> $D/versoes.txt; done
  cp $D/video/etapa1/cena_a/tempo.json $D; cp $D/video/etapa1/luz/cameras_a.py $D; python3 "$AQUI"/$(dirname "${BASH_SOURCE[0]}")/anima_teste.py $D/teste.npz $D/tempo.json
  cd $D/video/etapa1/andar; PYTHONDONTWRITEBYTECODE=1 python3 passos.py cenaA esqueleto_prov.json ../chao $D/cenaA.npz 2> $D/erro_andar.txt && echo "motor do ANDAR rodou" >> $D/versoes.txt || echo "motor do ANDAR nao rodou: $(tail -1 $D/erro_andar.txt)" >> $D/versoes.txt )
cat $1/versoes.txt
