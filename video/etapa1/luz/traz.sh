# traz.sh: traz os outros blocos na versão de blocos.txt e gera o movimento da cena A com o motor do ANDAR sobre o chão do CHÃO. Igual no GitHub e no Colab.
# uso: bash luz/traz.sh [plano do andar] [quadros por segundo]      deixa: $PH/blocos/video/etapa1/<bloco>   e   $PH/<plano>.npz
L=$(cd "$(dirname "$0")" && pwd); B=$PH/blocos; P=${1:-cenaA}; Q=${2:-120}; U=https://github.com/Felipe9272727/B-ias-magras-.git; mkdir -p "$B/video/etapa1"
while read -r b v _; do
  case "$b" in ""|"#"*|mov|boneco|esqueleto|taru|andar_praia) continue;; esac; [ -f "$B/.$b-$v" ] && continue; D=$PH/_$b
  [ -d "$D/.git" ] || git clone -q --depth 30 --filter=blob:none --no-checkout -b "etapa1-$b" "$U" "$D" || exit 3
  (cd "$D" && git sparse-checkout set --no-cone "/video/etapa1/$b/" && { git cat-file -e "$v^{commit}" 2>/dev/null || git fetch -q --depth 200 --filter=blob:none origin "etapa1-$b"; } && git checkout -q -f "$v") || { echo "ERRO ao trazer $b $v"; exit 3; }
  rm -rf "$B/video/etapa1/$b"; cp -r "$D/video/etapa1/$b" "$B/video/etapa1/"; touch "$B/.$b-$v"; echo "BLOCO $b $v"
done < "$L/blocos.txt"
ESQ=${ESQ:-$(awk '$1=="esqueleto"{print $2}' "$L/blocos.txt")}; E=$B/video/etapa1/corpo/krav_esqueleto.json; [ -n "$ESQ" ] && { [ -f "$PH/$ESQ" ] || curl -fsSL --retry 4 -o "$PH/$ESQ" https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/$ESQ; E=$PH/$ESQ; }; [ -f "$E" ] || E=$B/video/etapa1/andar/esqueleto_prov.json; K=$(cat "$L/blocos.txt" "$L/../cena_a/tempo.json" "$E" | md5sum); [ "$K" = "$(cat "$PH/.$P.chave" 2>/dev/null)" ] || rm -f "$PH/$P.npz"; echo "$K" > "$PH/.$P.chave"      # peça ou relógio novo: o movimento é refeito
cp "$E" "$PH/krav_esqueleto.json"
F=$(awk '$1=="mov"{print $2}' "$L/blocos.txt"); [ "$P" = cenaA ] && [ -n "$F" ] && { [ -f "$PH/$F" ] || curl -fsSL --retry 4 -o "$PH/$F" "https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/$F" || exit 5; cp "$PH/$F" "$PH/cenaA.npz"; echo "MOVIMENTO $F (o arquivo que o ANDAR publicou, sem refazer)"; }
[ -f "$PH/$P.npz" ] || PYTHONDONTWRITEBYTECODE=1 python3 - "$B/video/etapa1" "$PH/krav_esqueleto.json" "$P" "$Q" "$PH/$P.npz" "$L" <<'F' || exit 4
import sys, time; d, esq, nome, qps, saida, luz = sys.argv[1:]; sys.path[:0] = [d + '/andar', d + '/chao']; t = time.time()
import passos, planos, chao
velho = 'tempo.json' not in open(planos.__file__).read()
if nome == 'cenaA' and velho: sys.path.append(luz); import plano_prov; plano_prov.aplica(planos, chao); print('AVISO movimento PROVISORIO (luz/plano_prov.py): o ANDAR ainda nao publicou no relogio novo')
p = planos.plano(nome); p['qps'] = int(qps); chao.usa(p.get('chao', 'plano'))
m = passos.anda(p, passos.Esqueleto(esq), chao.altura, chao.afunda(p.get('peso_pata', 30.))); passos.grava(saida, m); print('MOVIMENTO', nome, m['mundo'].shape, 'qps', m['qps'], round(time.time() - t), 's')
F
case "$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")" in taru_*) bash "$L/traz_taru.sh" "$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")" || exit 3;; esac
ls -la "$PH/$P.npz"
