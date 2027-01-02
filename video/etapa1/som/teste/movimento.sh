# movimento.sh <pasta>: gera o movimento da cena A com o que os blocos ANDAR, CHAO e LUZ ja publicaram nos ramos deles (so leitura); usar com "."
( D=$1; mkdir -p $D; cd "$(git rev-parse --show-toplevel)"; for b in andar chao luz; do git fetch -q --depth 1 origin etapa1-$b; git archive FETCH_HEAD video/etapa1/$b | tar x -C $D; echo "$b $(git log -1 --format='%h %cd' --date=iso FETCH_HEAD)"; done > $D/versoes.txt
  cd $D/video/etapa1/andar; PYTHONDONTWRITEBYTECODE=1 python3 passos.py cenaA esqueleto_prov.json ../chao $D/cenaA.npz )
