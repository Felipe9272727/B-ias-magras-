# fusao.sh <nome> chave=valor...: a passagem do P4 para a D2. O bicho parado some devagar em 0,8 s com a câmera imóvel: lê como tempo passando, não como sumiço.
# São 24 quadros de cada lado: P4 563 a 586 (16 além do fim do plano) e D2 593 a 616 (8 antes do começo). A duração do filme não muda.
L=$(cd "$(dirname "$0")" && pwd); N=$1; shift; bash "$L/traz.sh" || exit 3; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt"); D=$PH/_$N; mkdir -p "$D" "$SAIDA"
r() { "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- saida=$D formato=jpg cena=luz/cena_a.py mov=cenaA.npz "$@" 2>&1 | grep "QUADRO\|Error\|line "; return ${PIPESTATUS[0]}; }
r nome=p4 prefixo=p4_ plano=P4 corpo=$C quadros=551-586 "$@" && r nome=d2 prefixo=d2_ plano=D2 cameras=luz/cameras_demo.py corpo=nenhum quadros=593-625 "$@" || exit 7
ffmpeg -v error -y -framerate 30 -start_number 551 -i $D/p4_%05d.jpg -framerate 30 -start_number 593 -i $D/d2_%05d.jpg -filter_complex "[0][1]xfade=transition=fade:duration=0.8:offset=0.4,format=yuv420p" -crf 16 "$SAIDA/$N.mp4" || exit 8
ffmpeg -v error -y -i "$SAIDA/$N.mp4" -vf "select='not(mod(n-10,4))',scale=640:-2,tile=3x3" -frames:v 1 -q:v 3 "$SAIDA/$N.jpg"; python3 - "$D" <<'F'
import sys; from PIL import Image, ImageChops; d = sys.argv[1]; a, b = (Image.open(f'{d}/{n}.jpg').convert('L') for n in ('p4_00586', 'd2_00593')); w, h = a.size; c = (0, 0, w, h // 10); x = ImageChops.difference(a.crop(c), b.crop(c)); v = list(x.getdata()); print('EMENDA faixa de cima, sem bicho: diferença média %.2f de 255' % (sum(v) / len(v)))
F
