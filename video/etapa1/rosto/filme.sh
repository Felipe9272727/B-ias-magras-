# filme.sh [VAR=valor...] <quadros> [chave=valor do render.py...]: o bicho montado com ESTE commit do rosto, dentro da Cena A da LUZ, nas câmeras travadas. quadro = 1 + tempo x 30 (118 = P1 em 3,9 s; 271 = P3 em 9,0 s)
set -e; while [[ $1 =~ ^[A-Z_]+= ]]; do export "$1"; shift; done; Q=$1; shift; C=${LUZ:-4b5fc5683bd1e47f40888746fb5d56437b8b3bb4}; export ROSTO=${ROSTO:-v1} TCORPO=${TCORPO:-v8}; W=$PH/luz; L=$W/video/etapa1/luz
git fetch -q --depth 1 origin $C; git worktree add -f $W $C > /dev/null
printf 'rosto %s\npele %s\ncorpo %s\n' $(git rev-parse HEAD) ${PELE:-dbae838d5f25157c8ce0deb4fc1d5a0ab98e40e5} 4042c3ca6ee9cf2925c1cff7c1a7ae23a090710b > $L/taru.txt
bash $L/traz.sh; bash $L/traz_taru.sh; P=${PELE_V:-pele_krav_v9.blend}; for f in corpo_krav_$TCORPO.blend rosto_$ROSTO.blend $P; do [ -f $PH/$f ] || gh release download etapa1-insumos -p $f -D $PH; done; export PELE_PRONTA=$PH/$P
grep -q "'mira'" $L/render.py || sed -i "s/'apoio', 'recolhe')/'apoio', 'recolhe', 'mira')/" $L/render.py      # o render da LUZ ainda jogava fora a série do olhar baixo
[ -z "$NIVEL" ] || sed -i "s/^PECA = dict(/PECA = dict(nivel='$NIVEL', /" $L/taru.py
mkdir -p $PH/fq      # um processo por quadro: trocar de plano no mesmo processo quebra no alivia.py da LUZ (grãos de tamanhos diferentes)
for q in ${Q//,/ }; do $BLENDER -b --python-exit-code 7 -P $L/render.py -- nome=f saida=$PH/fq cena=luz/cena_a.py mov=cenaA.npz corpo=monta quadros=$q res=1920x1080 amostras=48 "$@" 2>&1 | grep -v '^Fra:\|^$\|^Info' | cut -c1-260; [ ${PIPESTATUS[0]} = 0 ] || echo "ERRO no quadro $q"; done
python3 - $PH/fq $SAIDA <<'P' || (python3 -m pip install -q pillow; for f in $PH/fq/*.png; do cp $f $SAIDA/; done)
import sys, glob, os; from PIL import Image
for a in glob.glob(sys.argv[1] + '/*.png'): Image.open(a).convert('RGB').save(f'{sys.argv[2]}/{os.path.basename(a)[:-4]}.jpg', quality=95)
P
