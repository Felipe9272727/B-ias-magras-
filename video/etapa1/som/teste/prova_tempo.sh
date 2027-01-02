# prova_tempo.sh: conferencia do monta_som com respostas conhecidas
cd "$(dirname "$0")"; mkdir -p $PH/t; python3 anima_teste.py $PH/t/anima.npz && python3 prova_tempo.py $PH/t; c=$?; cp $PH/t/anima.npz $SAIDA; exit $c
