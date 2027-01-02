

# proposta do ANDAR para o k3_ensina_baixo: pelo lado direito, para o companheiro ficar de perfil contra o céu e o olhar dele, do alto para o doente, ler na silhueta
_camera = camera
def camera(nome, t, corpo=None):
    if nome == 'k3_ensina_baixo': x, y = L.CIMA; u = t / DUR; return poe(entre((x + .300, y - .560, .066), (x + .275, y - .520, .061), u), (x + .070, y + .005, .034), 44, (x + .070, y + .005, .030), 13, t, 14., .0008)
    return _camera(nome, t, corpo)
