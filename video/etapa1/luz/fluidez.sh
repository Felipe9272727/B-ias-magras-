# fluidez.sh: teste de fluidez inteiro, numa máquina só (GitHub no processador ou Colab na placa)
# uso: fluidez.sh <segundo inicial> <segundos> chave=valor do render.py...     ex.: fluidez.sh 2 2 mov=andar_ciclo_v1.npz res=1920x1080 amostras=64
# faz: a30 (30, obturador 180), b60 (60, 180), v60 (só os quadros do meio, com a exposição do 30: é o gabarito), i60 (RIFE 4.26) e a conta das pontas
L=$(cd "$(dirname "$0")" && pwd); A=$1; S=$2; shift 2; D=$SAIDA/fluidez; mkdir -p $D; case " $* " in *cena_a.py*) bash "$L/traz.sh" || exit 3;; esac
T=$(python3 -c "print(','.join(str(i+1) for i in range(round($A*60),round(($A+$S)*60)) if i%2))"); Z=$(python3 -c "a=round($A*30)+1;print(f'{a}-{a+round($S*30)}')"); Y=$(python3 -c "a=round($A*60)+1;print(f'{a}-{a+round($S*60)-1}')")
r() { p=$1; shift; "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$p saida=$D/$p conferir=leve "$@" 2>&1 | grep "MEDIDA\|AVISO\|Error\|error\|PRONTO\|CAMERA\|APOIO\|Traceback\|line "; }
r a30 "$@" qps=30 desfoque=180 quadros=$Z contas=1; r b60 "$@" qps=60 desfoque=180 quadros=$Y; r v60 "$@" qps=60 desfoque=360 quadros=$T
pip -q install --break-system-packages torch torchvision --index-url https://download.pytorch.org/whl/cpu > /dev/null 2>&1 || python3 -c "import torch" || exit 4
W=$PH/rife; if [ ! -f $W/train_log/flownet.pkl ]; then rm -rf $W; git clone -q --depth 1 https://github.com/hzwer/Practical-RIFE.git $W; curl -fsSL --retry 4 -o $W/p.zip https://huggingface.co/hzwer/RIFE/resolve/main/RIFEv4.26_0921.zip; sha256sum $W/p.zip | tee $D/rife_soma.txt; (cd $W && python3 -c "
import zipfile,os
z=zipfile.ZipFile('p.zip'); os.makedirs('train_log',exist_ok=True)
for n in z.namelist():
    if n.endswith(('.py','.pkl')) and '__MACOSX' not in n: open('train_log/'+os.path.basename(n),'wb').write(z.read(n)); print(n)"); fi
env -u GH_TOKEN -u GITHUB_TOKEN -u ACTIONS_RUNTIME_TOKEN RIFE=$W python3 $L/fluidez.py $D interpola && python3 $L/fluidez.py $D mede && python3 $L/fluidez.py $D video
mv $D/fluidez.mp4 $D/fluidez.json $D/fluidez_piores.jpg $SAIDA/; [ "$GUARDA" = 1 ] || rm -rf $D
