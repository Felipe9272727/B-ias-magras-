# ouvinte.sh: prova do ouvinte com gravacoes de resposta conhecida
cd "$(dirname "$0")"; C=$PH/cand; . ./pega.sh $C; A=""
for i in 627356@0-12 77470@20-32 443890@0-10 516923@12-24 187022@0-12 452184@0-12 436504@0-10 543714@0-14 547897@0-20 17511@5-20 770031@0-11 651294@0-12 867878@0-12 654443@52-66 376874@305-325 144326@0-12 164445@0-12 586185@8-22; do [ -f $C/${i%@*}.flac ] && A="$A $C/${i%@*}.flac@${i#*@}"; done
bash ../ouvinte7.sh $SAIDA/ouvinte7.txt $A
