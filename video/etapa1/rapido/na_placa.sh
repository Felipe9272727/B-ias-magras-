# na_placa.sh [P2|P3|P1|P4]: mede os ajustes do Cycles NA PLACA. Roda dentro do Colab, depois que o placa.py preparou a máquina (ele deixa /content/ph, /content/r1 e /content/blender):
#   C=<commit de 40 letras>; curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/$C/video/etapa1/luz/placa.py | COMMIT=$C CORPO=taru_pronto_v1.blend python3 - nada && bash /content/r1/video/etapa1/rapido/na_placa.sh P2
# sai em /content/saida/ciclos_<plano>: tempos.json e uma foto de cada prova. Não liga nem compra nada
P=${1:-P2}; A=$(cd "$(dirname "$0")" && pwd); export PH=${PH:-/content/ph} SAIDA=${SAIDA:-/content/saida} BLENDER=${BLENDER:-/content/blender/blender}; case $P in P1) Q=60;; P2) Q=160;; P3) Q=271;; P4) Q=421;; esac
bash "$A/provas.sh" ciclos_$P ${LISTA:-lista_placa.txt} corpo=${CORPO:-taru_pronto_v1.blend} quadros=$Q ate=${ATE:-25}
