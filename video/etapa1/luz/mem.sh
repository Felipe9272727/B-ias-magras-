# mem.sh <nome> <quadro> chave=valor...: quanta memória um quadro de 1080 linhas pede, meio segundo a meio segundo, e em que etapa está o pico.   VESTIDO=1 usa o bicho com pele e rosto
L=$(cd "$(dirname "$0")" && pwd); N=$1; Q=$2; shift 2; bash "$L/traz.sh" || exit 3; D=$PH/_$N; mkdir -p $D; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")
case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" "$(printf '%s\n' "$@" | sed -n 's/^corpo=//p' | tail -1)" || exit 3; C=;; esac
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$D cena=luz/cena_a.py mov=cenaA.npz ${C:+corpo=$C} quadros=$Q formato=png amostras=1 "$@" > $D/log.txt 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do R=$(awk '/VmRSS/{print $2}' /proc/$P/status 2>/dev/null); [ -n "$R" ] && echo "$R $(tail -n 1 $D/log.txt | cut -c1-150)"; sleep .5; done > $D/mem.txt; wait $P; S=$?
python3 - $D/mem.txt <<'F'
import re, sys; fases, ordem = {}, []
for l in open(sys.argv[1], errors='ignore'):
    r, _, t = l.partition(' '); t = re.sub(r'^Fra:\d+ .*?\| ', '', t.strip()); t = re.sub(r'Time:[\d:.]+ \|', '', t); k = re.sub(r'[\d.]+', '#', t)[:80]; g = int(r) / 2 ** 20
    if k not in fases: ordem.append(k); fases[k] = [g, g, t[:110]]
    fases[k][1] = max(fases[k][1], g); fases[k][2] = t[:110]
for k in ordem: print('MEM %.1f -> %.1f GB  %s' % (*fases[k][:2], fases[k][2]))
print('PICO %.2f GB' % max(v[1] for v in fases.values()))
F
grep "MEMORIA\|FOTOS\|PELE\|JUNTOS\|ENXUGA\|MAIORES\|QUADRO\|Error\|ERRO" $D/log.txt | cut -c1-900; cp $D/q*.png "$SAIDA/"; exit $S
