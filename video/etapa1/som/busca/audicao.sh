# audicao.sh: corta os toques de cada gravacao candidata, monta o mesmo andar com cada uma e desenha tudo; lista os pedacos das gravacoes longas
cd "$(dirname "$0")"; set -e; C=$PH/cand; . ./pega.sh $C; mkdir -p $PH/bib
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow transformers scipy; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
python3 trechos.py $C 77470,77463,17511,586185,586186,586188,146407,146408,349456,403640,152772,152773,461412,620922,443887,443890,442412,69396,381636,249834,435838,651294,662864,867878,567727,486749,770031 | tee $SAIDA/trechos.txt
python3 trechos.py $C 516923,516921,627070,199332,627356,627358,627365,627790,627351,627338,654443,542120 .3 12 .25 10 | tee $SAIDA/trechos_longos.txt
python3 ../limpa.py $C fontes_teste.json $PH/bib; cp $PH/bib/provas/*.jpg $PH/bib/indice.json $SAIDA; . ../teste/movimento.sh $PH/mov
python3 audicao.py $PH/bib $PH/mov/teste.npz $PH/mov/video/etapa1/luz/cameras_a.py $SAIDA; for f in $SAIDA/t?.wav; do ffmpeg -v error -y -i $f ${f%.wav}.flac && rm $f; done
