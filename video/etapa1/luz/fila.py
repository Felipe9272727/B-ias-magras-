# fila.py (dentro da placa): executa os pedidos de /content/fila.txt, um por linha: <commit de 40 letras> <SO do placa.py> [| VAR=valor ...]. LANES pedidos ao mesmo tempo, porque a montagem só usa processador: enquanto um plano monta, o outro rende. Pode-se acrescentar linha a qualquer hora; a linha FIM encerra
import os, re, subprocess as sp, sys, threading, time
C = '/content'; LANES = int(os.environ.get('LANES', 2)); T0 = time.time(); feitas = 0; vivas = {}
def diz(*a): print('[%5.0f s]' % (time.time() - T0), *a, flush=True)
def faz(n, linha):
    pedido, _, var = linha.partition('|'); commit, _, so = pedido.strip().partition(' '); casa = f'{C}/f{n}'; os.makedirs(f'{casa}/ph', exist_ok=True); os.makedirs(f'{C}/partes', exist_ok=True)
    sp.run(f'ln -sfn {C}/blender {casa}/blender; ln -sfn {C}/partes {casa}/partes; cp -ln {C}/ph/*.blend {C}/ph/*.hdr {C}/ph/*.npy {casa}/ph/ 2>/dev/null; curl -fsSL --retry 4 -o {casa}/placa.py https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/{commit}/video/etapa1/luz/placa.py', shell=True)
    diz('COMEÇA', n, so, var); r = sp.run(f"cd {casa} && export CASA={casa} COMMIT={commit} GUARDA_PNG=1 TAMANHO='res=1280x720 amostras=32' SO='{so}' {var} && exec python3 -u placa.py demo > {C}/f{n}.log 2>&1", shell=True, executable='/bin/bash'); diz('ACABOU', n, so, 'saída', r.returncode); sp.run(f'rm -rf {casa}/saida', shell=True)
while True:
    linhas = [l.strip() for l in open(f'{C}/fila.txt') if re.match('[0-9a-f]{40} |FIM', l)]; vivas = {k: t for k, t in vivas.items() if t.is_alive()}
    if feitas < len(linhas) and linhas[feitas] == 'FIM':
        if not vivas: break
    elif feitas < len(linhas) and len(vivas) < LANES: feitas += 1; vivas[feitas] = threading.Thread(target=faz, args=(feitas, linhas[feitas - 1])); vivas[feitas].start(); time.sleep(2); continue
    elif not vivas: diz('FILA VAZIA'); time.sleep(45)
    time.sleep(5)
diz('FIM DA FILA')
