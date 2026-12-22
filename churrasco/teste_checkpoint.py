"""Prova do checkpoint, sem gastar nada: IAs falsas que falham no meio (crédito acabou, linha cortada, uma das votações)."""
import json, random, tempfile, pathlib, io, contextlib
import motor_churrasco as M
M.AQUI = pathlib.Path(tempfile.mkdtemp()); M.time.sleep = lambda s: None
cont = {'n': 0, 'limite': 10**9, 'cada': {}}
def falso(ia, system, prompt, **k):
    if cont['n'] >= cont['limite'] and ia['provider'].startswith('or:'):
        return dict(ok=False, dados=None, cost_usd=0, error='openrouter HTTP 402: Insufficient credits')
    cont['n'] += 1; r = random.Random(prompt + ia['id']); L = ia['nome'][0]
    ops = prompt.split('Opções: ')[-1].split('.')[0].split(', ') if 'Opções: ' in prompt else ['x']
    return dict(ok=True, cost_usd=0.001, dados=dict(pensamento='p', nome=L + ''.join(r.choice('aeiourl') for _ in range(6)), idade=33, profissao='x', lugar='y', historia='z',
        fala=f'fala {r.random():.6f}', voto=r.choice(ops), para=r.choice(ops), motivo='m', quantas=1, escolha=r.choice(['ACUSAR', 'CONFESSAR'])))
M.chamar = falso
def roda(seed, teto=9):
    c = M.Churrasco(1, seed, teto=teto)
    with contextlib.redirect_stdout(io.StringIO()):
        try: c.jogar(); return c, None
        except M.Pausa as e: c.salvar(); return c, str(e)
def limpo(c): return json.dumps({k: v for k, v in c.L.items() if k not in ('falhas', 'seed')}, sort_keys=True)
ref, e = roda(1); assert e is None; total = cont['n']; print('sem pausa:', total, 'chamadas')
arq = ref.P.arq; ref_txt = limpo(ref)
for corte in (0, 3, 17, 24, 25, 40, 77, total - 2):
    arq.unlink(); cont.update(n=0, limite=corte); c, e = roda(1); assert e and '402' in e, (corte, e); salvas = len(c.P.d)
    c, e2 = roda(1); assert e2; assert len(c.P.d) == salvas                     # rodar sem crédito de novo não estraga nada
    b = arq.read_bytes(); 
    if corte == 40: arq.write_bytes(b[:-30]); salvas -= 1                       # celular desligou no meio da gravação
    antes = cont['n']; cont['limite'] = 10**9; c, e3 = roda(1); assert e3 is None, e3
    assert limpo(c) == ref_txt, 'resultado mudou'; assert cont['n'] - antes == total - salvas, 'pagou de novo'
    print(f'cortou em {corte:3d}: {salvas:3d} salvas, faltavam {total - salvas:3d}, terminou igual, nenhuma paga duas vezes')
arq.unlink(); c, e = roda(1, teto=0.02); assert 'teto' in e; print('teto ok:', e)
