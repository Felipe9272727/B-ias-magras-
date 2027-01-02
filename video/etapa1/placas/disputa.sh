# disputa.sh <nome> <plano:primeiro quadro:quadros por processo:processos> ...: quanto custa no PROCESSADOR cada quadro de 1080 linhas, e quanto isso estica quando vários processos dividem a máquina.
# É o que diz quantos processos valem a pena na mesma placa. A parte da placa sai da conta: só uma janelinha da imagem é rendida, com 1 amostra e sem limpeza.   ex.: disputa.sh d1 P3:300:10:1 P3:300:10:2
P=$(cd "$(dirname "$0")" && pwd); L=$P/../luz; N=$1; shift; bash "$L/traz.sh" || exit 3; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt"); lscpu | grep -E "Model name|^CPU\(s\)|Thread|Core|MHz|L3"; free -m | sed -n 2p; D=$PH/_$N; mkdir -p "$D"
sed 's/r\.resolution_percentage = 100;/r.resolution_percentage = 100; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .48, .52, .48, .52;/' "$L/render.py" > "$L/render_janela.py"; grep -c "use_border = True" "$L/render_janela.py"
for t in "$@"; do IFS=: read -r p a k n b <<< "$t"; corpo=$C; extra=; case $p in D*) extra="cameras=luz/cameras_demo.py corpo=nenhum"; corpo=;; esac; [ "$b" = vestido ] && { bash "$L/traz_taru.sh" taru_pronto_v1.blend | tail -2; corpo=taru_pronto_v1.blend; }
  [ -n "$pico" ] && [ "$antes" = "$p$b" ] && [ $(( um * n )) -gt 14300 ] && { echo "PULEI $p com $n processos: pediria $(( um * n )) MB"; continue; }
  s=$D/${p}_${n}$b; mkdir -p "$s"; ps=(); q=$a-$(( a + k * n - 1 ))
  for i in $(seq 1 $n); do "$BLENDER" -b --python-exit-code 7 -P "$L/render_janela.py" -- nome=${p}_$n saida=$s prefixo=q cena=luz/cena_a.py mov=cenaA.npz ${corpo:+corpo=$corpo} $extra plano=$p quadros=$q passo=$i/$n gpu=0 amostras=1 limpeza=nao formato=jpg refaz=1 > "$s/log$i.txt" 2>&1 & ps+=($!); done
  pico=0; while :; do g=0; v=0; for x in "${ps[@]}"; do r=$(awk '/VmRSS/{print int($2/1024)}' /proc/$x/status 2>/dev/null); [ -n "$r" ] && { g=$(( g + r )); v=1; }; done; [ $v = 0 ] && break; [ $g -gt $pico ] && pico=$g; sleep .5; done; wait
  [ "$n" = 1 ] && { um=$pico; antes=$p$b; }; echo "DISPUTA $p $b processos $n memoria somada $pico MB"; python3 "$P/disputa.py" "$s"/log*.txt
done
mkdir -p "$SAIDA/$N"; cp -r "$D"/* "$SAIDA/$N/" 2>/dev/null; rm -f "$SAIDA/$N"/*/q*.jpg; exit 0
