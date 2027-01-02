# musica.sh: procura a musica da previa
cd "$(dirname "$0")"; python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow requests transformers scipy; pip install -q torch --index-url https://download.pytorch.org/whl/cpu; python3 musica.py $SAIDA
