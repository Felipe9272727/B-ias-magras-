"""Joga a partida 2 inteira num terminal de mentira com IAs falsas: confere se nada secreto aparece na tela."""
import os, pty, re, subprocess, sys, tempfile
prog = '''
import random, pathlib, sys
import motor_churrasco as M
M.AQUI = pathlib.Path(sys.argv[1])
def falso(ia, system, prompt, **k):
    r = random.Random(prompt + ia['id']); ops = prompt.split('Opções: ')[-1].split('.')[0].split(', ') if 'Opções: ' in prompt else ['x']; ops = [o for o in ops if o != 'Fabio'] or ops
    return dict(ok=True, cost_usd=0, dados=dict(pensamento='SEGREDO', nome=ia['nome'][0] + ''.join(r.choice('aeiou') + r.choice('rln') for _ in range(3)), idade=33, profissao='x', lugar='y', historia='z', fala='oi gente', voto=r.choice(ops), motivo='m', quantas=1, escolha='ACUSAR'))
M.chamar = falso; c = M.Churrasco(2, 7, fora='deepseek'); c.jogar(); print('ACABOU', c.L['humano_caiu'], [r['votos']['felipe']['voto'] for r in c.L['rodadas']])
'''
d = tempfile.mkdtemp(); m, s = pty.openpty(); p = subprocess.Popen([sys.executable, '-c', prog, d], stdin=s, stdout=s, stderr=s, close_fds=True); os.close(s); tela = ''
import select, time; t0 = time.time(); lido = 0
while time.time() - t0 < 50:
    if select.select([m], [], [], 0.3)[0]:
        try: tela += os.read(m, 65536).decode('utf-8', 'replace')
        except OSError: break
    novo = tela[lido:]
    if re.search(r'SUA VEZ, FELIPE[^\n]*\r?\n> $', novo):
        q = novo.rsplit('SUA VEZ, FELIPE.', 1)[1]; o = re.search(r'\(([^)]*)\)\s*> $', q); lido = len(tela)
        os.write(m, ((o.group(1).split(', ')[0] if 'vota' in q else 'fabio silva' if 'nome' in q else 'acusar' if 'ACUSAR' in q else 'respondi') + '\n').encode())
p.wait(5); fim = tela.split('escolheu')[0]
vaza = [n for n in ('SEGREDO', 'Haiku', 'Sonnet', 'Qwen', 'Luna', 'MiMo', 'GLM', 'MiniMax', '[1 IA]') if n in re.split(r'\(era ', tela)[0]]
print(tela[-900:]); print('vazou na tela:', vaza or 'nada', '| código', p.returncode)
