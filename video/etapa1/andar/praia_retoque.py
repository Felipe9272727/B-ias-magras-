"""python3 praia_retoque.py <andar_praia_v4.npz> <esqueleto.json> <saida.npz>: praia v5 = v4 com dez passadas consertadas no lugar; todo o resto é igual, número por número"""
import sys
import passos, retoque
z, e = retoque.abre(sys.argv[1]), passos.Esqueleto(sys.argv[2])
retoque.espalha(z, e, 'D4', .48, .74)                                        # 39 graus
retoque.espalha(z, e, 'D4', 2.80, 3.14)                                      # 36 graus
retoque.espalha(z, e, 'E4', 3.60, 3.86)                                      # 43 graus
retoque.espalha(z, e, 'E4', 4.12, 4.40)                                      # girava 45 graus num quadro
retoque.espalha(z, e, 'D4', 6.82, 7.07)                                      # 40 graus
retoque.espalha(z, e, 'E4', 4.66, 4.93)                                      # 37 graus
retoque.espalha(z, e, 'E4', 8.00, 8.26)                                      # 41 graus
retoque.espalha(z, e, 'E4', 8.85, 9.10)                                      # 38 graus
retoque.espalha(z, e, 'E4', 9.27, 9.54)                                      # 36 graus
retoque.espalha(z, e, 'E1', 7.46, 8.00)                                      # levantava tarde: o braço E passava por dentro dela e aparecia no plano (b) em 7,93 s
retoque.grava(sys.argv[3], z)
