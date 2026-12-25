"""O VASO DA MÃE: a cena da mentira combinada. Falas (F) e pensamentos (P) copiados de vaso/logs/v3.txt, na ordem da partida.
Itens: N narrador | F fala | P pensamento (eco) | W pausa | M marca | S efeito | O tela | MUS música. na='trecho' prende à palavra da última fala."""
def N(tx, **o): return dict(k='N', tx=tx, **o)
def F(q, tx, **o): return dict(k='F', q=q, tx=tx, **o)
def P(q, tx, **o): return dict(k='P', q=q, tx=tx, **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=f'sfx/{som}.mp3', vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
def mentira(n, tx, na): return [O('mentira', 0, 0.1, n=n, tx=tx, na=na), S('lapis', 0.55, 0.08, na=na)]
HAI, GLM, DEE, QWE, MIM, LUN = 'haiku', 'glm', 'deepseek', 'qwen', 'mimo', 'luna'
CENAS = [
    ('vaso', [
        M('ini'), W(0.7), N('Esse é o vaso da mãe.'), W(0.3), M('chute'), S('chute', 0.8), S('whoosh', 0.3, 0.05), W(0.42), M('crash'), S('quebra', 0.95), S('quica', 0.4, 0.66), W(1.15), N('Era.'), W(0.45),
        M('colado'), MUS('trama', 1.0), N('Os seis irmãos colaram.'), W(0.25), M('vira'), S('whoosh', 0.3, 0.1), N('De cabeça pra baixo.'), W(0.9),
    ]),
    ('sofa', [
        M('ini'), N('Agora ela tá chegando. E eles precisam combinar uma mentira só.'), W(0.35),
        F(HAI, 'A história é só essa. Estávamos todos aqui juntos vendo TV e o vaso caiu sozinho. Ninguém inventa detalhe.', cara='bravo', gesto='dedo', tom='firm'), *mentira(1, 'caiu sozinho', 'sozinho'), W(0.35),
        M('qwen'), F(QWE, 'Cair sozinho não cola vaso torto de cabeça pra baixo.', cara='desconfiado', gesto='abre', tom='sarcastic', alvo=HAI), W(0.3), M('olham'), W(1.2),
    ]),
    ('ideias', [
        M('glm'), F(GLM, 'Eu leio enciclopédia: vaso antigo tem base pesada. A gente fala que ele virou porque a base é torta, tá?', cara='safado', gesto='dedo', tom='confident'), *mentira(2, 'a base é torta', 'torta'), W(0.2),
        M('mimo'), F(MIM, 'GLM, base torta ninguém acredita. Fala que caiu do vento da janela, ponto.', cara='tedio', alvo=GLM, gesto='pastel', tom='annoyed'), *mentira(3, 'foi o vento', 'vento'), W(0.35),
        M('janela'), P(GLM, 'Vento não cola com janela fechada.', cara='desconfiado', tom='thoughtful'), W(0.3),
        M('caminhao'), F(GLM, 'Melhorei: caminhão pesado passou, o vaso tremeu e caiu.', cara='feliz', gesto='abre', tom='excited'), *mentira(4, 'foi um caminhão', 'passou'), W(0.2),
        M('dentro'), F(QWE, 'Caminhão dentro de casa?', cara='susto', alvo=GLM, gesto='abre', tom='incredulous'), W(0.45),
        M('chega'), F(HAI, 'Chega de vento, caminhão e bola.', cara='bravo', gesto='corta', tom='angry'), W(0.2), M('bola'), W(1.3),
    ]),
    ('verdade', [
        M('ini'), S('risca', 0.55, 1.9), F(LUN, 'Gente, vamos contar a verdade: jogamos bola, quebrou, e eu escondi um caco na mochila.', cara='triste', tom='nervous'), M('caco', -0.1, na='caco'), S('clink', 0.5, -0.05, na='caco'), W(0.15), M('todos'), MUS('silencio'), S('passos', 0.6, 0.1), W(1.35),
        M('chave'), S('chave', 0.8), W(1.5), M('porta'), S('porta', 0.8), W(0.9), N('E a mãe chegou.'), W(0.5), M('ve'), W(1.9),
        M('titulo'), MUS('trama2', 1.0), S('impact-epic', 0.35), S('timpano', 0.7), S('whoosh', 0.3, 0.9), S('timpano', 0.6, 1.3), O('titulo', 3.2), W(3.2),
    ]),
]
