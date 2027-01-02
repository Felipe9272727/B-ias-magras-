# previa/faz.sh [nome do release]: biblioteca + movimento + voz + musica -> trilha_som.wav, trilha_eventos.json, creditos e provas
cd "$(dirname "$0")/.."; set -e; W=$PH/w; mkdir -p $W/voz $W/luz $W/cena_a $W/musica $PH/cand $PH/v2 $PH/nova $PH/bib; G="gh release download"
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow scipy requests
. previa/versoes.txt
$G previa1-insumos -p voz_abertura.zip -D $PH; unzip -q -j $PH/voz_abertura.zip -d $W/voz
$G etapa1-insumos -p som_biblioteca_v2.zip -p andar_praia_v5.npz -p $ANDAR -D $PH; (cd $PH/v2; unzip -q $PH/som_biblioteca_v2.zip); cp $PH/andar_praia_v5.npz $W; cp $PH/$ANDAR $W/andar_cenaA.npz
for z in $CANDS; do $G previa1-insumos -p $z.zip -D $PH; mkdir -p $PH/c_$z; (cd $PH/c_$z; unzip -q $PH/$z.zip); done
python3 - $PH/cand $(for z in $CANDS; do echo $PH/c_$z; done) <<'P'
import sys, json, os
s = sys.argv[1]; D = {}
for p in sys.argv[2:]: D.update(json.load(open(p + '/fichas.json'))); [os.rename(f'{p}/{a}', f'{s}/{a}') for a in os.listdir(p) if a.endswith('.flac')]
json.dump(D, open(s + '/fichas.json', 'w'), ensure_ascii=False)
P
git fetch -q --depth 1 origin $LUZ; git show FETCH_HEAD:video/etapa1/luz/cameras_a.py > $W/luz/cameras_a.py; git show FETCH_HEAD:video/etapa1/cena_a/tempo.json > $W/cena_a/tempo.json
python3 limpa.py $PH/cand previa/fontes.json $PH/nova; mkdir -p $SAIDA/bib; cp $PH/nova/provas/*.jpg $SAIDA/bib; python3 junta_bib.py $PH/nova $(dirname $(ls $PH/v2/*/indice.json $PH/v2/indice.json 2>/dev/null | head -1)) $PH/bib
python3 - $W <<'P'
import json, sys, requests
for m in json.load(open('previa/musica_fontes.json')): r = requests.get(m['url'], headers={'User-Agent': 'Mozilla/5.0 (compatible; music-license-check)'}, timeout=300); r.raise_for_status(); open(f"{sys.argv[1]}/musica/{m['arq']}", 'wb').write(r.content); print(m['arq'], len(r.content))
P
python3 previa/trilha.py $PH/bib $W $SAIDA; python3 previa/creditos.py $PH/bib $PH/cand/fichas.json $SAIDA
pip install -q transformers; pip install -q torch --index-url https://download.pytorch.org/whl/cpu; python3 previa/prova.py $W $SAIDA ouvido | tee $SAIDA/prova_numeros.txt
GM=$(ffmpeg -hide_banner -nostats -i $W/mistura.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print -13.8-$2}'); ffmpeg -v error -y -i $W/mistura.wav -af "volume=${GM}dB,aresample=192000,alimiter=limit=.82:attack=3:release=60:level=false,aresample=48000" -c:a libmp3lame -b:a 224k $SAIDA/ouvir_com_voz.mp3; ffmpeg -hide_banner -nostats -i $SAIDA/ouvir_com_voz.mp3 -af ebur128=peak=true -f null - 2>&1 | grep "I:\|Peak:" | tee -a $SAIDA/prova_numeros.txt; ffmpeg -v error -y -i $SAIDA/trilha_som.wav -af volume=8dB,alimiter=limit=.8 -b:a 160k $SAIDA/ouvir_so_trilha_mais8dB.mp3; cp $SAIDA/trilha_som.wav $PH/trilha_som.wav
if [ -n "$1" ]; then cd $PH; mkdir -p up; cp $SAIDA/trilha_som.wav up/$1.wav; cp $SAIDA/trilha_eventos.json up/$1_eventos.json; cp $SAIDA/creditos_som_previa.md up/$1_creditos.md; cp $SAIDA/ouvir_com_voz.mp3 up/$1_ouvir_com_voz.mp3; gh release upload previa1-insumos up/*; if [ "$2" = vale ]; then mkdir -p vale; for a in up/*; do cp $a vale/trilha_som${a#up/$1}; done; gh release upload previa1-insumos vale/* --clobber; fi; fi   # "vale": vira a trilha_som.wav que o montador procura (so arquivos meus)
