#!/usr/bin/env python3
"""Falas de recepção e livro de hóspedes: cada IA de verdade, no seu personagem, depois das três noites. Mesmo esquema do motor: checkpoint, teto e nada inventado."""
import json, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / 'churrasco')]
from motor_pousada import IA, IDS, NOME, PAPEL, SYSTEM, Ponto, chamar
SEG = {'sonnet': 'você, atriz famosa e durona, só dorme depois de dar boa-noite pro seu patinho de pelúcia', 'glm': 'você, professor sério de física, escreve novelinha romântica escondido e chora no final', 'mimo': 'você, cozinheiro, nunca provou nada do que cozinha, porque tem medo de não gostar', 'haiku': 'você, aviadora corajosa, morre de medo de pato', 'luna': 'você, o dorminhoco de pijama, não dorme: passa a noite treinando assobio de passarinho', 'deepseek': 'você, mágico misterioso, não dorme sem o seu coelho de pelúcia', 'gemma': 'você, vovó tranquila e santinha, come pimenta malagueta pura, escondida, toda noite', 'qwen': 'você, mochileiro raiz, nunca fez uma trilha na vida: viaja com travesseiro de pescoço, ainda no plástico'}
FATO = {'sonnet': 'Na noite 3 você foi presa sendo inocente, por andar de salto.', 'glm': 'Na noite 3 você acusou a Sonnet, que era inocente, porque ouviu um salto alto; e estava fuçando o caderno do dono na hora do crime.', 'mimo': 'Na noite 2 você era o assassino e foi pego porque contou sozinho que estava no depósito; tentou fugir e bateu com a cara numa porta. Na noite 3 você era inocente, viu a vovó esconder a arma no vestido, contou pra todos, ninguém ligou, e você acabou preso no lugar dela.', 'haiku': 'Você votou certo nas quatro votações, sempre no assassino de verdade. Ninguém te deu ouvidos na noite 3. Na noite 2 você achou um pato de pelúcia no escuro.', 'luna': 'Na noite 1 você era o assassino, de pijama e pantufa; tentou fugir com um saco de batatas e foi preso.', 'deepseek': 'Você prendeu o Luna no depósito na noite 1 e fechou a porta na cara do MiMo na noite 2.', 'gemma': 'Na noite 3 você era a assassina, andou a noite toda com o castiçal escondido no vestido, ninguém desconfiou, e você foi embora livre pela porta da frente.', 'qwen': 'Você viu os assassinos com a arma em duas noites e demorou pra contar. Na noite 3, quando enfim abriu a boca, acusou o MiMo, que era inocente, e salvou a vovó.'}
P = '''As três noites acabaram e viraram um filme de comédia. Agora escreva falas suas pra abertura e pro fim do filme.
O SEU SEGREDO VERGONHOSO: {s}.
O QUE ACONTECEU: em três noites seguidas a luz caiu e um hóspede deu uma castiçalada no Seu Honório, o dono. Ele acordou todo dia vivo, com mais um galo na testa. {f}
Escreva, sempre em primeira pessoa, no seu personagem, português falado do Brasil, engraçado por detalhe concreto, sem trocadilho forçado e sem explicar a piada:
- "chegada": 4 opções do que você diz pro Seu Honório ao chegar na recepção, ANTES de tudo, se gabando de ser exatamente o contrário do seu segredo (sem citar o segredo). De 5 a 11 palavras cada.
- "livro": 4 opções do que você escreve no livro de hóspedes na hora de ir embora, como uma avaliação sincera e absurda da pousada. De 8 a 18 palavras cada.
- "estrelas": quantas estrelas você dá, de 0 a 5.
- "escuro": 3 opções do que você grita ou resmunga quando, na quarta noite, a luz cai DE NOVO. De 2 a 7 palavras cada.
JSON: {{"pensamento": "...", "chegada": ["", "", "", ""], "livro": ["", "", "", ""], "estrelas": 0, "escuro": ["", "", ""]}}'''
K = Ponto(AQUI / 'logs/hospedes.ck.jsonl', False)
def um(i):
    r = K.le('livro.' + i, 'v1')
    if r is None:
        x = chamar(IA[i], SYSTEM.format(nome=NOME[i], papel=PAPEL[i]), P.format(s=SEG[i], f=FATO[i]))
        if not x['ok'] or not isinstance(x['dados'], dict) or 'livro' not in x['dados']: return i, 'FALHOU ' + str(x.get('error'))[:200]
        r = x['dados']; K.grava('livro.' + i, 'v1', i, r, float(x.get('cost_usd') or 0), 0)
    return i, r
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex: R = dict(ex.map(um, sys.argv[1:] or IDS))
    (AQUI / 'logs/hospedes.json').write_text(json.dumps({**(json.loads((AQUI / 'logs/hospedes.json').read_text()) if (AQUI / 'logs/hospedes.json').exists() else {}), **{k: v for k, v in R.items() if isinstance(v, dict)}}, ensure_ascii=False, indent=1))
    for i, r in R.items(): print('\n##', i, json.dumps(r, ensure_ascii=False, indent=0) if isinstance(r, dict) else r)
    print('custo US$', K.custo())
