

TOM['k0_taru_perto'] = .25; _camera_d = camera
def camera(nome, t, corpo=None):
    if nome == 'k0_taru_perto': u = t / DUR; return poe(entre((.075, -.50, .118), (.030, -.475, .110), u), (.0, .015, .030), 50, (.0, -.035, .035), 11, t, 15., .0008, 'k0')
    return _camera_d(nome, t, corpo)
