# lista.sh: os pedacos de som separados por silencio em cada gravacao de agua e areia molhada (hora, forca, duracao, centro), para escolher os cortes
cd "$(dirname "$0")"; C=$PH/cand; . ./pega.sh $C; python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow scipy
for i in 207371 544710 544713 544716 544720 544726 544729 576593 625270 390391 470082 390005 389987 349456 349457 349459 349460 539175 383490; do python3 trechos.py $C $i .03 2 .03 10; done 2>&1 | grep -v "^ \|Traceback" | tee $SAIDA/trechos.txt
