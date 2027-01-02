"""Troca as pegadas de uma areia já aprovada sem mexer na cova. Cada grão é o mesmo nas duas simulações (mesma caixa, mesmo sorteio): os que começam na cova, nos montes
e por onde as mãos passam ficam com o caminho da areia aprovada; os outros levam o da simulação nova, feita com as patas novas.
Uso: costura.py <aprovada.npz> <nova.npz> <saida.npz> ["TROCA" do ensaio] [patas_novas.npz]      a nova tem de sair de buraco.py com COMO=<aprovada.npz>"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, puxa
from chao import suave
FOLGA = .010


def zona(x, y):
    """1 onde manda a areia aprovada: cova, montes e a faixa que as mãos varrem"""
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.minimum(np.minimum(np.hypot(x, y) - .034, puxa.rastro(x, y, tudo=True) - .026), np.where(chao.monte(x, y) > .0006, 0., 9.)); return d < FOLGA


def lances(a):
    """por quadro: (ids, posições)"""
    c = np.concatenate([[0], np.cumsum(a['conta'])]); q, o = a['quem'], a['onde']; return [(q[i:j], o[i:j]) for i, j in zip(c[:-1], c[1:])]


def junta(v, n):
    assert np.array_equal(v['caixa'], n['caixa']) and float(v['t0']) == float(n['t0']) and len(v['conta']) == len(n['conta']), 'as duas areias precisam da mesma caixa e da mesma hora de começo'
    iv, in_ = v['quais'], n['quais']; todos = np.union1d(iv, in_); pos = np.zeros((len(todos), 3), np.float32); raio = np.zeros(len(todos), np.float32); um = np.zeros(len(todos), np.float32); kv, kn = np.searchsorted(todos, iv), np.searchsorted(todos, in_)
    for k, a in ((kn, n), (kv, v)): pos[k], raio[k], um[k] = a['inicio'], a['raio'], a['umido']          # a aprovada por último: é dela o começo de quem está nas duas
    fica = zona(pos[:, 0], pos[:, 1]); usa_v = fica | ~np.isin(todos, in_); usa_v[~np.isin(todos, iv)] = False; pos[kn[~usa_v[kn]]] = n['inicio'][~usa_v[kn]]; C, Q, O = [], [], []
    for (a, p), (b, r) in zip(lances(v), lances(n)): a, b = kv[a], kn[b]; i, j = fica[a], ~usa_v[b]; C.append(int(i.sum() + j.sum())); e = np.concatenate([a[i], b[j]]); o = np.argsort(e, kind='stable'); Q.append(e[o]); O.append(np.concatenate([p[i], r[j]])[o])
    ny, nx = v['muda'].shape[1:]; cel = float(v['mapa_cel']); c = v['caixa']; X, Y = np.meshgrid(c[0] + (np.arange(nx) + .5) * cel, c[1] + (np.arange(ny) + .5) * cel); z = zona(X, Y)
    return dict({k: v[k] for k in v.files}, quais=todos, raio=raio, umido=um, inicio=pos, conta=np.array(C, np.int32), quem=np.concatenate(Q).astype(np.int32), onde=np.concatenate(O), muda=np.where(z[None], v['muda'], n['muda']), marca=str(v['marca']) + '+' + str(n['marca'])), z, X, Y


if __name__ == '__main__':
    chao.usa('A'); exec(sys.argv[4] if len(sys.argv) > 4 else ''); v, n = (np.load(f, allow_pickle=False) for f in sys.argv[1:3]); s, z, X, Y = junta(v, n); o = np.argsort(v['quais'], kind='stable'); k = np.minimum(np.searchsorted(v['quais'][o], s['quais']), len(o) - 1); ja = v['quais'][o][k] == s['quais']
    dv = v['sorte'] if 'sorte' in v.files else np.arange(len(o)); s['sorte'] = np.where(ja, dv[o[k]], dv.max() + np.cumsum(~ja)).astype(np.int32); np.savez_compressed(sys.argv[3], **s)          # cada grão leva o mesmo sorteio de tamanho e cor que tinha na aprovada
    hv, hn = (np.cumsum(a['muda'], 0, dtype=np.int32)[-1] * .02 for a in (v, n)); b = z & ~(np.roll(z, 1, 0) & np.roll(z, -1, 0) & np.roll(z, 1, 1) & np.roll(z, -1, 1)); print('COSTURA', len(s['raio']), 'grãos;', int(z.sum()), 'casas da aprovada; degrau na emenda, mm: p95', round(float(np.percentile(abs(hv - hn)[b], 95)), 2), 'pior', round(float(abs(hv - hn)[b].max()), 2))
    # prova: a aprovada costurada nela mesma tem de sair idêntica; e na costura de verdade, todo grão da zona tem de andar igual
    
    def ordem(a): L = [(i[o], p[o]) for i, p in lances(a) for o in [np.argsort(i, kind='stable')]]; return dict({k: a[k] for k in v.files if k not in ('marca', 'quem', 'onde')}, quem=np.concatenate([i for i, _ in L]), onde=np.concatenate([p for _, p in L]))          # dentro de um quadro a ordem dos grãos não muda nada
    def iguais(a, b): a, b = ordem(a), ordem(b); return [k for k in a if not np.array_equal(a[k], b[k])]
    print('APROVADA COM ELA MESMA, campos diferentes:', iguais(junta(v, v)[0], v)); print('APROVADA COM A SIMULAÇÃO NOVA, campos diferentes:', iguais(s, v))
    def caminho(a, ids):
        r = np.full((len(a['conta']) // 30 + 1, len(ids), 3), -1, np.int64); k0 = np.searchsorted(ids, a['quais']); ok = (k0 < len(ids)) & (ids[np.minimum(k0, len(ids) - 1)] == a['quais']); P = np.full((len(ids), 3), -1, np.int64); q = 0
        for f, (i, p) in enumerate(lances(a)):
            m = ok[i]; P[k0[i[m]]] = p[m]
            if f % 30 == 0: r[q] = P; q += 1
        return r
    dentro = v['quais'][zona(v['inicio'][:, 0], v['inicio'][:, 1])]; print('GRÃOS DA ZONA', len(dentro), 'com caminho idêntico ao da aprovada:', np.array_equal(caminho(v, dentro), caminho(s, dentro)))
    d = np.abs(np.cumsum(s['muda'], 0, dtype=np.int32) - np.cumsum(v['muda'], 0, dtype=np.int32)).max(0) * .02; print('MAPA: diferença máxima na zona', round(float(d[z].max()), 2), 'mm; fora: mediana', round(float(np.median(d[~z])), 2), 'p99', round(float(np.percentile(d[~z], 99)), 2), 'pior', round(float(d[~z].max()), 2), 'mm', flush=True)
    if len(sys.argv) > 5:
        for p in chao.pisadas_do_andar(np.load(sys.argv[5], allow_pickle=False)):
            if zona(p[0], p[1]): print('PEGADA NOVA DENTRO DA ZONA APROVADA, não entra:', np.round(p[:3], 3).tolist())
