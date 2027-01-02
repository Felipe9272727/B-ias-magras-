# pega.sh <pasta>: junta as gravacoes candidatas do release (v1 e v2 sem perda, v3 previa em MP3); usar com "."
C=$1; mkdir -p $C/1 $C/2 $C/3
for v in 1 2 3; do gh release download etapa1-insumos -p som_candidatos_v$v.zip -D $PH; (cd $C/$v; unzip -q $PH/som_candidatos_v$v.zip); rm $PH/som_candidatos_v$v.zip; done
python3 - $C <<'P'
import json, sys, os
C = sys.argv[1]; D = {}
for v in '321': D.update(json.load(open(f'{C}/{v}/fichas.json'))); [os.rename(f'{C}/{v}/{a}', f'{C}/{a}') for a in os.listdir(f'{C}/{v}') if a.endswith('.flac')]
json.dump(D, open(C + '/fichas.json', 'w'), ensure_ascii=False)
P
