# abertura_tudo.sh [plano ...]     faz um plano inteiro depois do outro e deixa em $SAIDA so <plano>.mp4 e <plano>.png; pode rodar de novo: pula o que ja tem video
P=$(cd "$(dirname "$0")" && pwd); F=$SAIDA; mkdir -p "$F"; [ $# -gt 0 ] || set -- m_costa x1_mundo_cima m_recife m_junco m_floresta m_sol_nasce n0_olho o0_olho
case "$F" in /*) ;; *) F=$PWD/$F;; esac
for p in "$@"; do
  [ -f "$F/$p.mp4" ] && continue; t=$(date +%s); d=$PH/abertura/$p; mkdir -p "$d"; e=; [ "$p" = m_costa ] && e=desfoque=70
  SAIDA=$d bash "$P/abertura.sh" "$p" 1/1 "$p" $e > "$F/$p.txt" 2>&1 && mv "$d/$p.mp4" "$d/$p.png" "$F/" && echo "PRONTO $p em $(($(date +%s) - t)) s" || { echo "FALHOU $p"; tail -5 "$F/$p.txt"; }
done
