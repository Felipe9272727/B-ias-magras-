# busca.sh <quantos por familia>: faz a lista uma vez, guarda no release e procura
cd "$(dirname "$0")"; set -e
gh release download etapa1-insumos -p som_indice_v1.tsv.gz -D $PH 2>/dev/null || {
  pip install -q --break-system-packages "numpy>=2" pyarrow requests; python3 indice.py $PH/som_indice_v1.tsv.gz
  gh release upload etapa1-insumos $PH/som_indice_v1.tsv.gz --clobber; }
ls -la $PH; python3 familias.py $PH/som_indice_v1.tsv.gz "$@" > $SAIDA/achados.txt; wc $SAIDA/achados.txt; grep "^==" $SAIDA/achados.txt
