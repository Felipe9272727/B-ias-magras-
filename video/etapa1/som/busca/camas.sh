# camas.sh: escolhe o melhor pedaco de cada fundo de vento e de mar, fecha em laco e ouve com as duas maquinas
cd "$(dirname "$0")"; set -e; C=$PH/cand; . ./pega.sh $C
python3 -m venv $PH/o; (. $PH/o/bin/activate; pip install -q "transformers==4.57.*" numpy accelerate; pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu)
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow transformers scipy; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
python3 camas.py $C $PH/camas.json 539808:mar,577324:mar,156618:mar,103558:mar,372021:mar,372020:mar,93651:mar,813228:mar,187726:mar,167404:mar,376965:vento,51035:vento,127609:vento,620100:vento,156414:vento,414112:vento,205109:vento,187243:vento,525027:vento,171445:vento | tee $SAIDA/camas.txt
cp $PH/camas.json $SAIDA; python3 ../limpa.py $C $PH/camas.json $PH/b | tee -a $SAIDA/camas.txt; cp $PH/b/provas/*.jpg $SAIDA; cp $PH/b/indice.json $SAIDA/indice_camas.json; . $PH/o/bin/activate
env -u GH_TOKEN -u GH_REPO python3 ../ouvinte.py $SAIDA/ouvinte_camas.txt $(ls $PH/b/*/*.wav | grep -v _D.wav); cat $SAIDA/ouvinte_camas.txt
