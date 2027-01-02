# direto.sh: os sons que o garimpo achou e que nao estao no espelho; baixa a previa publica (MP3 128 kbps, sem login) de cada um, uma vez, devagar
cd "$(dirname "$0")"; C=$PH/cand; mkdir -p $C v
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow transformers scipy; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
while IFS=$'\t' read -r i fam lic aut tit dur u pag; do curl -fsSL --retry 2 -o v/$i.mp3 "$u" && ffmpeg -v error -i v/$i.mp3 -vn -ar 48000 $C/$i.flac < /dev/null || echo "FALTOU $i"; sleep 4; done < direto.txt
python3 - $C <<'P'
import sys, json, os
C = sys.argv[1]; D = {}
for l in open('direto.txt'):
    i, fam, lic, aut, tit, dur, u, pag = l.rstrip('\n').split('\t')
    if os.path.exists(f'{C}/{i}.flac'): D[i] = dict(id=i, familia=fam, licenca=lic, autor=aut, titulo=tit, pagina=pag, arquivo=u, descricao='', etiquetas='previa MP3 128 kbps')
json.dump(D, open(C + '/fichas.json', 'w'), ensure_ascii=False)
P
ATE=600 MINUTOS=1 python3 mede.py $C $SAIDA; cd $C; zip -q -0 $PH/som_candidatos_v3.zip *; gh release upload etapa1-insumos $PH/som_candidatos_v3.zip --clobber; ls -la $PH/som_candidatos_v3.zip
