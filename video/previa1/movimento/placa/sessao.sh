# movimento das imagens numa placa do Colab. Desliga a placa no fim, na queda e no tempo maximo.
# uso: sessao.sh COMMIT LISTA MINUTOS "opcoes do anima.py" PLACA [PLACA ...]
#   ex.: sessao.sh 0123abc lista_teste.json 45 "--modelos ltx,wan" G4 A100
cd "$(dirname "$0")" || exit 1
K="${COLAB:-bash $HOME/colab/colab.sh}"; N=movimento1; G=$PREFIX/bin/grep; I=$(date +%s); OK=
COMMIT=$1; LISTA=$2; MAX=$3; OPC=$4; shift 4
para(){ trap - EXIT; for k in 1 2 3; do timeout 60 $K stop -s $N && break; sleep ${PAUSA:-5}; done; [ -n "$VIGIA" ] && kill -- -$VIGIA 2>/dev/null; timeout 60 $K usage | tail -3; }
trap para EXIT; trap 'exit 143' TERM INT HUP
timeout 60 $K usage
for P in "$@"; do echo "TENTANDO $P"; if timeout 300 $K new -s $N --gpu $P; then OK=$P; break; fi; timeout 60 $K stop -s $N >/dev/null 2>&1; done
[ -n "$OK" ] || { echo SEM PLACA; exit 1; }
L=$(date +%s); echo "PLACA $OK em $(( L - I )) s"
# segunda trava, fora deste processo: se o resto travar, desliga no tempo maximo + 3 min
setsid nohup bash -c "sleep $(( MAX * 60 + 180 )); timeout 60 $K stop -s $N" >/dev/null 2>&1 & VIGIA=$!
timeout 90 $K exec -s $N --timeout 60 -f info.py
touch feitos.txt; mkdir -p resultado lotes
cat > liga.py <<PY
import urllib.request, tarfile, io, os, glob, shutil, subprocess
b = urllib.request.urlopen("https://codeload.github.com/Felipe9272727/B-ias-magras-/tar.gz/$COMMIT", timeout=120).read()
os.makedirs("/content/cod", exist_ok=True); tarfile.open(fileobj=io.BytesIO(b)).extractall("/content/cod", filter="data")
d = glob.glob("/content/cod/*/video/previa1/movimento")[0]; shutil.copytree(d, "/content/mov", dirs_exist_ok=True)
open("/content/mov/feitos.txt", "w").write("""$(cat feitos.txt)""")
subprocess.Popen("cd /content/mov; (python3 -u anima.py $LISTA $OPC --saida /content/saida --minutos $(( MAX - 6 )) --pular feitos.txt; echo SAIU \$?) > /content/placa.log 2>&1", shell=True, start_new_session=True)
print("LIGADO")
PY
timeout 240 $K exec -s $N --timeout 200 -f liga.py | tee liga.txt; $G -q LIGADO liga.txt || { echo "ERRO ao ligar"; exit 1; }
busca(){ for z in $($G -o '^LOTE lote_[0-9]*.zip' log_$OK.txt | cut -d' ' -f2 | sort -u); do [ -e lotes/${L}_$z ] && continue
  timeout 600 $K download -s $N /content/saida/lotes/$z lotes/parte.zip | tail -1
  if python3 -I -c "import zipfile,sys; z=zipfile.ZipFile('lotes/parte.zip'); assert z.testzip() is None; z.extractall('resultado')" 2>/dev/null; then mv lotes/parte.zip lotes/${L}_$z; cat resultado/registro.jsonl >> registro_total.jsonl
    python3 -I -c "import json; print('\n'.join(sorted({json.loads(l)['chave'] for l in open('registro_total.jsonl')})))" > feitos.txt; echo "GUARDADO $z, $(wc -l < feitos.txt) clipes ao todo"; fi; done; }
while [ $(( $(date +%s) - L )) -lt $(( MAX * 60 )) ]; do sleep ${PAUSA:-30}
  timeout 60 $K exec -s $N --timeout 45 -f olha.py > log.tmp 2>&1 && cp log.tmp log_$OK.txt; busca
  $G -q '^SAIU' log_$OK.txt 2>/dev/null && break; done
busca; timeout 60 $K usage; echo "durou $(( $(date +%s) - L )) s na $OK"
$G -E 'PLACA|MEDIDA|MEMORIA|PREVIS|RESUMO|ERRO|PAROU|SAIU' log_$OK.txt
