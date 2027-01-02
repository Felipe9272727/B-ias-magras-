

# ---- teste D (quadro-chave projetado): o Taru sozinho, parado e respirando
QUADROS['k0_taru_perto'] = 150; _bichos_d = bichos
def bichos(nome): return [de_pe('taru', 0., 0., vira(24.), 41, False, 'k0', 5.6)] if nome == 'k0_taru_perto' else _bichos_d(nome)
