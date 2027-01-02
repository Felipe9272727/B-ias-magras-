# audicao.sh: corta os toques de cada gravacao candidata, monta o mesmo andar com cada uma e desenha tudo
cd "$(dirname "$0")"; set -e; C=$PH/cand; mkdir -p $C/1 $C/2 $PH/bib
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow transformers scipy; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
for v in 1 2; do gh release download etapa1-insumos -p som_candidatos_v$v.zip -D $PH; (cd $C/$v; unzip -q $PH/som_candidatos_v$v.zip); rm $PH/som_candidatos_v$v.zip; done
python3 - $C <<'P'
import json, sys, os
C = sys.argv[1]; D = {}
for v in '12': D.update(json.load(open(f'{C}/{v}/fichas.json'))); [os.rename(f'{C}/{v}/{a}', f'{C}/{a}') for a in os.listdir(f'{C}/{v}') if a.endswith('.flac')]
json.dump(D, open(C + '/fichas.json', 'w'))
P
python3 ../limpa.py $C fontes_teste.json $PH/bib; cp $PH/bib/provas/*.jpg $PH/bib/indice.json $SAIDA; python3 ../teste/anima_teste.py $PH/anima.npz
python3 audicao.py $PH/bib $PH/anima.npz ../teste/planos_cenaA.json $SAIDA; for f in $SAIDA/t?.wav; do ffmpeg -v error -y -i $f ${f%.wav}.flac && rm $f; done
