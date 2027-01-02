# mede trechos dos videos reais. uso: ref_mede.sh <grupo>
pip install --quiet --break-system-packages opencv-python-headless matplotlib numpy 2>&1 | tail -1
C=https://upload.wikimedia.org/wikipedia/commons; D=$(dirname $0); BO=$C/d/d1/Crab-on-Bodufinolhu.webm; GE=$C/e/e9/Blackback_land_crab_%28Gecarcinus_lateralis%29_in_San_Salvador.webm; FC=https://archive.org/download/GhostCrab/CloseCrab-1.mpg
m() { timeout 600 python3 $D/ref_mede.py $SAIDA "$@" || echo "FALHOU $1"; }
case $1 in
 come) m come $FC 4.6 7.4 720 .27,.31,.68,.54 .43 .78,.82,.86,.90 - 0;;
 medio) m medio $BO 14.6 17.4 960 .49,.05,.66,.27 - .55,.65,.75,.85;;
 rapido) m rapido $BO 148.6 151.6 960 .45,.25,.68,.50 .236 .55,.62,.70,.78,.86;;
 corre) m corre $BO 89.2 91.0 960 .45,.14,.60,.36 .20 .55,.65,.75;;
 gecar) m gecar $GE 25.8 32.2 960;;
 carc) m carc $C/f/f4/Carcinus_maenas_walking_on_land.ogv 0 4.5 640 - - .5,.6,.7;;
esac
ls -la $SAIDA
