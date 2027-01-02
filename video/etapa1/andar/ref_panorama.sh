# folhas de busca dos videos reais
C=https://upload.wikimedia.org/wikipedia/commons; D=$(dirname $0)
case $1 in
 bodu) python3 $D/ref_panorama.py $SAIDA bodu $C/d/d1/Crab-on-Bodufinolhu.webm 2 154 4 200;;
 outros) python3 $D/ref_panorama.py $SAIDA carcinus $C/f/f4/Carcinus_maenas_walking_on_land.ogv 0 19 7.5 200
   python3 $D/ref_panorama.py $SAIDA gecar $C/e/e9/Blackback_land_crab_%28Gecarcinus_lateralis%29_in_San_Salvador.webm 18 37 5 250
   python3 $D/ref_panorama.py $SAIDA vcr https://archive.org/download/ghost-crab-200910/GhostCrab200910.mp4 36 62 5 200;;
esac
