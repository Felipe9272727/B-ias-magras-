# maos.sh "<aponta inclina cai>" "<passadas: n x0 y0 x1 y1 curva; ...>" [começo fim voltas lados]: só as mãos nas puxadas, na nuvem, e o medidor do CHÃO no fim
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}; . $A/insumos.sh
rm -f $C/reacao_altura.npz; export JEITO_MAIS="$1" PASSADAS="$2"; shift 2
( PYTHONPATH=$PWD/$A:$C python3 $A/maos.py $E $C $SAIDA/maos.npz "$@"
  python3 - <<'P'
import os, runpy, sys
c = os.path.expanduser(os.environ.get('PH', '~/ph')) + '/video/etapa1/chao'; sys.path.insert(0, c); import puxa
for p in os.environ['PASSADAS'].split(';'):
    if p.strip(): n, *v = map(float, p.split()); puxa.PUXA[int(n) - 1].update(de=(v[0] / 1000, v[1] / 1000), ate=(v[2] / 1000, v[3] / 1000), curva=v[4])
sys.argv = ['mede_mao.py', os.environ['SAIDA'] + '/maos.npz']; runpy.run_path(c + '/mede_mao.py', run_name='__main__')
P
) 2>&1 | tee $SAIDA/maos.txt
