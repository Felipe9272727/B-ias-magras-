# movimento_prova.sh: ve se o movimento dos outros blocos roda aqui e mostra os eventos que ele traz
cd "$(dirname "$0")"; set -e; . ./movimento.sh $PH/mov; cat $PH/mov/versoes.txt; cp $PH/mov/cenaA.npz $SAIDA; python3 - $PH/mov/cenaA.npz <<'P'
import sys, json, numpy as np
sys.path.insert(0, '..'); import monta_som as M
A = np.load(sys.argv[1]); A = {k: A[k] for k in A.files}; print({k: getattr(v, 'shape', v) for k, v in A.items()}); [print(e) for e in json.loads(str(A['info']))['eventos']]
t, s = M.pousos(A); print(len(t), 'toques,', len(s), 'saidas'); print(' '.join(f'{r[0]:.2f}{M.PATAS[r[1]]}({r[3]:.2f},{r[4]:+.0f})' for r in t)); print([(round(e[1], 2), e[0], round(e[3], 1)) for e in M.automaticos(A)]); [print(e) for e in M.eventos_npz(A)]
P
