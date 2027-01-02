# previa/entende.sh <nome da trilha no release>
cd "$(dirname "$0")/.."; set -e; python3 -m venv $PH/v; . $PH/v/bin/activate; pip install -q numpy faster-whisper; gh release download previa1-insumos -p $1_ouvir_com_voz.mp3 -p voz_abertura.zip -D $PH; mkdir -p $PH/voz; unzip -q -j $PH/voz_abertura.zip -d $PH/voz; python3 -I previa/entende.py $PH/$1_ouvir_com_voz.mp3 $PH/voz $SAIDA
