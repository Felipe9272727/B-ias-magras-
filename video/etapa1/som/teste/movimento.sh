# movimento.sh <pasta>: relogio da cena (ramo etapa1), cameras (ramo da LUZ) e, se ja rodar, o movimento do ANDAR sobre o CHAO; so le os ramos deles. Usar com "."
# Sai: tempo.json, video/etapa1/luz/cameras_a.py (le o relogio ao lado dele), teste.npz (movimento inventado) e, quando o motor do ANDAR roda, cenaA.npz. versoes.txt diz de que ponto de cada ramo veio.
( set +e; D=$1; AQUI=$(pwd); mkdir -p $D; cd "$(git rev-parse --show-toplevel)"; : > $D/versoes.txt
  for b in etapa1 etapa1-andar etapa1-chao etapa1-luz; do p=video/etapa1; [ $b != etapa1 ] && p=video/etapa1/${b#etapa1-}; git fetch -q --depth 1 origin $b && git archive FETCH_HEAD $p | tar x -C $D && echo "$b $(git log -1 --format='%h %cd' --date=iso FETCH_HEAD)" >> $D/versoes.txt; done
  cp $D/video/etapa1/cena_a/tempo.json $D; python3 "$AQUI"/$(dirname "${BASH_SOURCE[0]}")/anima_teste.py $D/teste.npz $D/tempo.json
  cd $D; A=video/etapa1/andar; if [ -f $A/cena_a.npz ]; then cp $A/cena_a.npz $D/cenaA.npz; fi; E=$(ls $A/esqueleto_krav.json $A/esqueleto_prov.json 2> /dev/null | head -1)
  { [ -f $D/cenaA.npz ] && echo 'veio pronto do ramo' > $D/andar.txt || PYTHONDONTWRITEBYTECODE=1 python3 $A/passos.py cenaA $E video/etapa1/chao $D/cenaA.npz > $D/andar.txt 2>&1; } && echo "motor do ANDAR rodou" >> $D/versoes.txt || { rm -f $D/cenaA.npz; echo "motor do ANDAR nao rodou: $(tail -1 $D/andar.txt)" >> $D/versoes.txt; } )
cat $1/versoes.txt
