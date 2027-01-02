# motor.sh <N> [hora…]: o motor e todas as medidas da cena A, na nuvem. Sai cena_a.npz e medidas.txt; o npz vai ao release como andar_cenaA_v<N>.npz, para as partes da prova
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}
. $A/insumos.sh
rm -f $C/reacao_altura.npz      # a areia simulada ainda é a do relógio 2
export PYTHONPATH=$PWD/$A:$C
N=${1%de*}; N=${N%passa*}
case $1 in *passa*) gh release download etapa1-insumos -p andar_cenaA_v${1#*passa}.npz -D $PH --clobber; python3 $A/pinca_passa_monte.py $PH/andar_cenaA_v${1#*passa}.npz $A/formas.npz $E $C $SAIDA/cena_a.npz;;       # 25cpassa25b = só a pinça D por cima do monte na freada
*de*) gh release download etapa1-insumos -p andar_cenaA_v${1#*de}.npz -D $PH --clobber; python3 $A/corpo_reage.py $PH/andar_cenaA_v${1#*de}.npz $C $E $SAIDA/cena_a.npz | tail -24;;       # 25de24f = o corpo que reage por cima da v24f pronta, sem motor
*) python3 $A/passos.py cenaA $E $C $SAIDA/cena_a.npz | tail -3;; esac
cp $SAIDA/cena_a.npz $PH/andar_cenaA_v$N.npz; gh release upload etapa1-insumos $PH/andar_cenaA_v$N.npz
cd $SAIDA; R=$OLDPWD; M=$SAIDA/medidas.txt
( python3 $R/$A/saidas.py cena_a.npz; python3 $R/$A/serie.py cena_a.npz; python3 $R/$A/solavanco.py cena_a.npz; python3 $R/$A/faixa.py cena_a.npz; python3 $R/$A/mede.py cena_a.npz $R/$E $C $PH/med | head -19
  python3 $R/$A/criterios.py cena_a.npz $R/$A/formas.npz $R/$E $C
  python3 $R/$A/fundo_mao.py cena_a.npz $R/$E $C
  python3 $R/$A/borda.py cena_a.npz $R/$A/formas.npz $R/$E $C
  PYTHONPATH=$R/$A python3 $R/$A/enterra.py cena_a.npz $R/$A/formas.npz $R/$E $C $PH/video/etapa1/luz/cameras_a.py
  python3 $R/$A/vivo.py cena_a.npz $R/$A/formas.npz $R/$E $C
  python3 $R/$A/atravessa.py cena_a.npz $R/$A/formas.npz $R/$E 1 $PH/video/etapa1/luz/cameras_a.py ) > $M 2>&1 || true
tail -5 $M
[ $# -gt 1 ] && { shift; cd $R; bash $A/espia.sh $N 640 "$@"; }
true
