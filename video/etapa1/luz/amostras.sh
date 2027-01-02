# amostras.sh <quadro> [lado x,y,x,y em fração para o recorte]...: a mesma foto em 1080 linhas com grãos em instância ou numa malha só, com 48 e 64 amostras e com outro sorteio de ruído: diz se a diferença passa do ruído natural
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" || exit 3; Q=$1; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")
f() { n=$1; shift; "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$n saida=$SAIDA/$n cena=luz/cena_a.py mov=cenaA.npz corpo=$C quadros=$Q res=1920x1080 "$@" > $PH/_$n.log 2>&1 || { tail -30 $PH/_$n.log; exit 4; }; grep "QUADRO\|JUNTOS\|CENA PRONTA" $PH/_$n.log | cut -c1-200 | sed "s/^/$n /"; }
f junto64 graos=junto amostras=64; f junto48 graos=junto amostras=48; f sorteio graos=junto amostras=64 semente=7; f inst64 graos=inst amostras=64
python3 - "$SAIDA" "$Q" <<'P'
import sys, numpy as np; from PIL import Image, ImageDraw
S, q = sys.argv[1], int(sys.argv[2]); I = {n: Image.open(f'{S}/{n}/q{q:05d}.png').convert('RGB') for n in ('junto64', 'junto48', 'sorteio', 'inst64')}; A = {n: np.asarray(i).astype(float) for n, i in I.items()}; W, H = I['junto64'].size
for n in ('sorteio', 'junto48', 'inst64'):
    d = np.abs(A[n] - A['junto64']).max(2); faixa = [round(float(d[int(H * a):int(H * b)].mean()), 3) for a, b in ((0, .2), (.2, .45), (.45, .7), (.7, 1))]; print('CONTRA junto64:', n, 'média %.3f, 99%% abaixo de %.0f, pior %.0f (de 255); do alto para baixo' % (d.mean(), np.percentile(d, 99), d.max()), faixa)
for k, (x, y) in enumerate(((.30, .40), (.05, .02), (.55, .66), (.02, .62))):
    b = [int(x * W), int(y * H)]; b += [b[0] + 480, b[1] + 270]; o = Image.new('RGB', (1930, 1110)); d = ImageDraw.Draw(o)
    for j, n in enumerate(I): o.paste(I[n].crop(b).resize((960, 540), 0), ((j % 2) * 970, (j // 2) * 555 + 14)); d.text(((j % 2) * 970 + 4, (j // 2) * 555 + 1), n, fill=(255, 230, 90))
    o.save(f'{S}/corte{k}.jpg', quality=93)
P
