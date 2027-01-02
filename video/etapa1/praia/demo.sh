# demo.sh <pedaco, ex 1/6> <quadros, ex a:6 ou 30-120> [chave=valor do render.py ...]     traz os outros blocos na versao de blocos.txt, gera o andar e rende
P=$(cd "$(dirname "$0")" && pwd); B=$PH/blocos; U=https://github.com/Felipe9272727/B-ias-magras-.git; mkdir -p "$B/video/etapa1"; K=$1; Q=$2; shift 2
while read -r b v _; do
  case "$b" in ""|"#"*) continue;; mov) MOV=$v; continue;; esac; [ -f "$B/.$b-$v" ] && continue; D=$PH/_$b
  [ -d "$D/.git" ] || git clone -q --depth 40 --filter=blob:none --no-checkout -b "etapa1-$b" "$U" "$D" || exit 3
  (cd "$D" && git sparse-checkout set --no-cone "/video/etapa1/$b/" && { git cat-file -e "$v^{commit}" 2>/dev/null || git fetch -q --depth 300 --filter=blob:none origin "etapa1-$b"; } && git checkout -q -f "$v") || { echo "ERRO ao trazer $b $v"; exit 3; }
  cp -r "$D/video/etapa1/$b" "$B/video/etapa1/"; touch "$B/.$b-$v"; echo "BLOCO $b $v"
done < "$P/blocos.txt"
E=${ESQ:-corpo_esqueleto_v1.json}; [ -f "$PH/$E" ] || curl -fsSL --retry 4 -o "$PH/$E" "https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/$E" || exit 3; cp "$PH/$E" "$PH/krav_esqueleto.json"
A=$(printf '%s\n' "$@" | sed -n 's/^andar=//p'); A=${A:-$MOV}; case "$A" in ?*) curl -fsSL --retry 4 -o "$PH/praia_andar.npz" "https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/$A" || exit 3;; esac      # andar=<arquivo do release>: troca o andar feito aqui por um pronto
[ -f "$PH/praia_andar.npz" ] || PYTHONDONTWRITEBYTECODE=1 python3 - "$B/video/etapa1" "$P" "$PH/krav_esqueleto.json" "$PH/praia_andar.npz" <<'F' || exit 4
import sys, time; d, praia, esq, saida = sys.argv[1:]; sys.path[:0] = [praia, d + '/andar', d + '/chao']; t = time.time()
import passos, costa, roteiro
costa.usa('agua'); roteiro.ondas(); m = passos.anda(roteiro.andar(), passos.Esqueleto(esq), costa.altura, roteiro.AFUNDA); passos.grava(saida, m); print('ANDAR', m['mundo'].shape, 'qps', m['qps'], 'pisadas', len(m.get('pisadas', [])), round(time.time() - t), 's', str(m.get('info', ''))[:600])
F
M=$PH/praia_andar.npz; case " $* " in *" onde=toca "*) M=;; esac
"$BLENDER" -b --python-exit-code 7 -P "$B/video/etapa1/luz/render.py" -- cena="$P/demo.py" cameras="$P/cameras_demo.py" mov="$M" quadros="$Q" pedaco="$K" saida="$SAIDA" formato=jpg "$@"
