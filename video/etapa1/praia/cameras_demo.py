"""Luz e cameras dos planos da praia na demo, no formato do render.py do bloco LUZ. Os numeros moram em roteiro.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roteiro as R
LUZ = R.LUZ; TOM = R.TOM; PLANOS = R.PLANOS
def camera(nome, t, corpo): return R.camera(nome, t)
