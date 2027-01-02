# motor.sh: o motor e todas as medidas da cena A, na nuvem. Sai cena_a.npz e medidas.txt
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}
. $A/insumos.sh
python3 $A/passos.py cenaA $E $C $SAIDA/cena_a.npz | tail -3
cd $SAIDA; R=$OLDPWD; M=$SAIDA/medidas.txt
( python3 $R/$A/serie.py cena_a.npz; python3 $R/$A/solavanco.py cena_a.npz; python3 $R/$A/faixa.py cena_a.npz; python3 $R/$A/mede.py cena_a.npz $R/$E $C $PH/med | head -19
  python3 $R/$A/atravessa.py cena_a.npz $R/$A/formas.npz $R/$E 4 $PH/video/etapa1/luz/cameras_a.py ) > $M 2>&1 || true
tail -5 $M
