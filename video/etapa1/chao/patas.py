"""Roda o motor do bloco ANDAR sobre o nosso chão e guarda as oito patas da cena A, para a areia simulada sentir cada uma.
Os gestos de puxar e assentar ficam de fora: quem puxa são as pinças da tabela chao.PUXADAS. Uso: patas.py <pasta do andar> <esqueleto> <saída>"""
import os, sys, time
sys.path[:0] = [sys.argv[1], os.path.dirname(os.path.abspath(__file__))]
import chao, passos, planos

t = time.time(); p = planos.plano('cenaA'); p['qps'] = 60; chao.usa('A'); p['gestos'] = [g for g in p.get('gestos', []) if g['o'] not in ('puxa_areia', 'assenta')]
m = passos.anda(p, passos.Esqueleto(sys.argv[2]), chao.altura, chao.afunda(p.get('peso_pata', 22.))); passos.grava(sys.argv[3], m); print('PATAS', m['mundo'].shape, round(time.time() - t), 's', flush=True)
