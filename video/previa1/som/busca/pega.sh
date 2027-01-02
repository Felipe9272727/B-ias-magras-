# pega.sh <pasta>: junta as gravacoes candidatas do release (v1, v2 e v4 sem perda, v3 previa em MP3); o pacote que ainda nao existe fica de fora; usar com "."
C=$1; mkdir -p $C
for v in 3 4 2 1; do mkdir -p $C/$v; if gh release download etapa1-insumos -p som_candidatos_v$v.zip -D $PH; then (cd $C/$v; unzip -q $PH/som_candidatos_v$v.zip); rm $PH/som_candidatos_v$v.zip; else echo "sem o pacote $v"; fi; done
python3 - $C <<'P'
import json, sys, os
C = sys.argv[1]; D = {}
for v in '3421':
    if os.path.exists(f'{C}/{v}/fichas.json'): D.update(json.load(open(f'{C}/{v}/fichas.json'))); [os.rename(f'{C}/{v}/{a}', f'{C}/{a}') for a in os.listdir(f'{C}/{v}') if a.endswith('.flac')]
json.dump(D, open(C + '/fichas.json', 'w'), ensure_ascii=False); print(len(D), 'gravacoes')
P
