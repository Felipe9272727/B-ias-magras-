"""As câmeras (a) e (b) da PRAIA na forma que as medidas daqui esperam (PLANOS e camera(plano, t, corpo)). Precisa das pastas da praia e do chao no PYTHONPATH."""
import costa, roteiro
costa.usa('agua'); roteiro.ondas()
PLANOS = [p for p in roteiro.PLANOS if p[0] in 'ab']
def camera(n, t, corpo=None): return roteiro.camera(n, t)
