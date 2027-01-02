# na_placa.sh [P2|P3|P1|P4|D2]: mede os ajustes do Cycles NA PLACA. Roda dentro do Colab, numa pasta só dele (/content/rc), sem mexer na sessão que já estiver lá:
#   C=<commit de 40 letras>; mkdir -p /content/rc; [ -d /content/blender ] && ln -sfn /content/blender /content/rc/blender
#   curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/$C/video/etapa1/luz/placa.py | CASA=/content/rc COMMIT=$C CORPO=taru_pronto_v1.blend python3 - nada && bash /content/rc/r1/video/etapa1/rapido/na_placa.sh P2
# sai em /content/rc/saida/ciclos_<plano>: tempos.json e uma foto de cada prova; na tela, uma linha TEMPO por prova ("raios" = o que a placa gastou, já com a limpeza). Não liga nem compra nada
P=${1:-P2}; A=$(cd "$(dirname "$0")" && pwd); CASA=$(cd "$A/../../../.." && pwd); export PH=${PH:-$CASA/ph} SAIDA=${SAIDA:-$CASA/saida} BLENDER=${BLENDER:-$CASA/blender/blender}; C=${CORPO:-taru_pronto_v1.blend}; X=()
case $P in P1) Q=60;; P2) Q=160;; P3) Q=271;; P4) Q=457;; D2) Q=896; C=nenhum; X=(cameras=luz/cameras_demo.py);; *) echo "plano $P?"; exit 2;; esac
bash "$A/provas.sh" ciclos_$P ${LISTA:-lista_placa.txt} corpo=$C quadros=$Q ate=${ATE:-25} "${X[@]}"
