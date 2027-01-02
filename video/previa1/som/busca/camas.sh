# camas.sh: escolhe o melhor pedaco de cada fundo de vento e de mar, fecha em laco e ouve com as duas maquinas
cd "$(dirname "$0")"; set -e; C=$PH/cand; . ./pega.sh $C
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow transformers scipy; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
python3 camas.py $C $PH/camas.json 577324:mar,103558:mar,93651:mar,372021:mar,813228:perto,575902:perto,542120:perto,868874:perto,156414:vento,376965:vento,51035:vento | tee $SAIDA/fundos.txt
cp $PH/camas.json $SAIDA; python3 ../limpa.py $C $PH/camas.json $PH/b ; cp $PH/b/provas/*.jpg $SAIDA; cp $PH/b/indice.json $SAIDA/indice_camas.json
