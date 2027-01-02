# roda.sh: um trabalho de render no GitHub ou no Colab, com folha no fim. uso: roda.sh <nome> <colunas da folha> chave=valor...   (guarda=1 mantém os quadros; senão só a folha)
N=$1; C=$2; shift 2; L=$(cd "$(dirname "$0")" && pwd); D=$SAIDA/$N; mkdir -p "$D"
case " $* " in *cena_a.py*) bash "$L/traz.sh" || exit 3;; esac                                 # a cena integrada precisa das peças dos outros blocos
case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" "$(printf '%s\n' "$@" | sed -n 's/^corpo=//p' | tail -1)" || exit 3;; esac
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$D "$@" 2>&1 | grep -v "^Fra:\|^Saved\|^ Time\|^$\|^Info"; S=${PIPESTATUS[0]}
[ "$S" = 0 ] || { echo "ERRO no render: codigo $S"; exit "$S"; }
python3 "$L/folha.py" "$SAIDA/$N.jpg" "$C" 2000 $(ls "$D"/q*.* | head -40) || exit 5
case " $* " in *" guarda=1 "*) ;; *) rm -f "$D"/q*.png "$D"/q*.jpg;; esac
