# faz.sh [publica]: monta a biblioteca, as trilhas de teste da cena A e as folhas de prova; com "publica", sobe os arquivos no release
cd "$(dirname "$0")"; set -e; N=som_biblioteca_v2; B=$PH/$N; C=$PH/cand; . busca/pega.sh $C
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow scipy
python3 limpa.py $C fontes.json $B; mkdir -p $SAIDA/bib; cp $B/provas/*.jpg $B/indice.json $SAIDA/bib; python3 teste/prova_bib.py $B | tee $SAIDA/prova_bib.txt
if [ -f escolha.json ]; then python3 credita.py $B/indice.json $C/fichas.json escolha.json $B/creditos.md; cp $B/creditos.md $SAIDA; fi
. teste/movimento.sh $PH/mov; cp $PH/mov/versoes.txt $SAIDA; M=$PH/mov; CAM=$M/video/etapa1/luz/cameras_a.py; cp $M/andar.txt $SAIDA/andar_log.txt
faz() { n=$1; shift; python3 monta_som.py --bib $B --sai $PH/$n.wav --pistas $PH/p_$n "$@"; ffmpeg -v error -y -i $PH/$n.wav $SAIDA/$n.flac; mkdir -p $SAIDA/p_$n; cp $PH/p_$n/relatorio.json $PH/p_$n/toques.tsv $SAIDA/p_$n; }
faz som_cenaA_teste --anima $M/teste.npz --tempo $M/tempo.json --planos $CAM
python3 prova_pista.py $PH/som_cenaA_teste.wav $PH/p_som_cenaA_teste $CAM $SAIDA/prova_cenaA_teste.jpg "Cena A, 20 s, pista de teste: andar inventado, gestos no relogio da cena (tempo.json)"
faz som_cenaA_ponta --anima $M/teste.npz --tempo $M/tempo.json --planos $CAM --ajuste toque.pata_areia=-7 toque.pata_unha=3      # variantes para o ouvido comparar: mais unha, menos areia
faz som_cenaA_leve --anima $M/teste.npz --tempo $M/tempo.json --planos $CAM --ajuste toque=-5 solta=-4 puxa_entra=-3      # tudo do bicho mais baixo
if [ -f $M/cenaA.npz ]; then python3 -c "import numpy as np,json,sys; A=np.load(sys.argv[1]); print(A.files, A['apoio'].shape, float(A['qps'])); [print(e) for e in json.loads(str(A['info'])).get('eventos', [])]" $M/cenaA.npz > $SAIDA/andar_eventos.txt; faz som_cenaA_andar --anima $M/cenaA.npz --tempo $M/tempo.json --planos $CAM
  python3 prova_pista.py $PH/som_cenaA_andar.wav $PH/p_som_cenaA_andar $CAM $SAIDA/prova_cenaA_andar.jpg "Cena A com o movimento que o bloco ANDAR publicou"; fi
if [ -d $B/pata_agua ]; then faz som_demo_rascunho --eventos teste/eventos_demo.txt --planos teste/planos_demo.json --dur 15
python3 prova_pista.py $PH/som_demo_rascunho.wav $PH/p_som_demo_rascunho teste/planos_demo.json $SAIDA/prova_demo.jpg "Demo, 0 a 15 s, rascunho: mar perto, pata saindo da agua, pinca (tempos inventados)"; fi
# a maquina ouve as versoes (a antiga serve de regua: um ouvinte as cegas achou que era gente em cascalho)
pip install -q transformers; pip install -q torch --index-url https://download.pytorch.org/whl/cpu; gh run download 53247288416 -n faz -D $PH/antiga && cp $PH/antiga/som_cenaA_teste.flac $PH/antiga.flac; python3 compara.py $SAIDA/compara.txt $PH/antiga.flac $SAIDA/som_cenaA_*.flac
if [ "$1" = publica ]; then (cd $PH; rm -f $N.zip; zip -q -r $N.zip $N; ls -la $N.zip; L=$N.zip; for n in som_cenaA_teste som_cenaA_ponta som_cenaA_leve som_demo_rascunho; do cp $n.wav ${n}_v2.wav; L="$L ${n}_v2.wav"; done; gh release upload etapa1-insumos $L); fi
if [ "$1" = andar ]; then (cd $PH; cp som_cenaA_andar.wav som_cenaA_andar_v1.wav; gh release upload etapa1-insumos som_cenaA_andar_v1.wav); fi
