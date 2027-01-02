"""tempos.py <log.txt> <pasta>: para cada PROVA do ciclos.py, quantos segundos foram de raios (amostras), de limpeza e do resto. Escreve em tempos.json"""
import json, os, re, sys
def le(arq):
    P, a = {}, None
    for l in open(arq, errors='ignore'):
        m = re.match(r'PROVA (\S+) (\d+)', l)
        if m: a = P.setdefault((m[1], int(m[2])), []); continue
        m = re.match(r'Fra:-?\d+ .*?Time:(?:(\d+):)?(\d+):(\d+\.\d+) \|(.*)', l)
        if m and a is not None: a.append((int(m[1] or 0) * 3600 + int(m[2]) * 60 + float(m[3]), m[4]))
    R = {}
    for k, L in P.items():
        am = [t for t, s in L if re.search(r'Sample \d+/\d+', s)]; lim = [t for t, s in L if 'Denois' in s]; fim = L[-1][0] if L else 0
        if am: ini = am[0]; u = lim[0] if lim else am[-1]; R[k] = dict(antes=round(ini, 2), raios=round(u - ini, 2), limpeza=round(fim - u, 2))
    return R
if __name__ == '__main__':
    R = le(sys.argv[1]); p = sys.argv[2] + '/tempos.json'; J = json.load(open(p)) if os.path.exists(p) else []
    for d in J: d.update(R.get((d['nome'], d['quadro']), {}))
    json.dump(J, open(p, 'w'), indent=0)
    for d in J: print('TEMPO %-10s quadro %d: raios %.1f s, limpeza %.1f s, resto %.1f s; amostras %s   %s' % (d['nome'], d['quadro'], d.get('raios', 0), d.get('limpeza', 0), d['total'] - d.get('raios', 0) - d.get('limpeza', 0), d['contagem'] and round(d['contagem'][0], 2), d['muda']))
