"""a costa do teste D: o mesmo voo do m_costa, 7 vezes mais devagar (1 m/s), porque quadro-chave projetado so serve para camera calma"""
import os, sys
sys.path.insert(0, os.environ['PRAIA_AB']); import cameras as _c
LUZ, PLANOS, SENSOR = _c.LUZ, [('m_costa', 0., 150 / 30.)], _c.SENSOR
def camera(nome, t, corpo=None): return _c.m_costa(2.2 + t / 7.2)
