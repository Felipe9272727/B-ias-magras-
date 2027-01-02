# escolhe.sh <lista.txt> <nome>: baixa os candidatos da lista, mede e desenha as folhas
cd "$(dirname "$0")"; set -e; C=$PH/cand; mkdir -p $C
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow pyarrow requests transformers; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
gh release download etapa1-insumos -p som_indice_v1.tsv.gz -D $PH
python3 baixa.py $PH/som_indice_v1.tsv.gz $C $1; du -sh $C; python3 mede.py $C $SAIDA; ls -la $SAIDA
cd $C; zip -q -0 $PH/$2.zip *; gh release upload etapa1-insumos $PH/$2.zip --clobber; ls -la $PH/$2.zip
