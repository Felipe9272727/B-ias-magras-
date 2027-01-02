"""cameras_giro.py: P3 girada em volta da cova (mesma distância e altura) para achar o lado em que a areia ao sol casa com a dos outros planos. Plano G308 = câmera no azimute 308 (o P3 de hoje)"""
import math
import cameras_a as A
LUZ, TOM, SEM_COSTA = A.LUZ, {}, ('G308', 'G296', 'G284', 'G272', 'G210', 'G196'); J = next(p[1:] for p in A.PLANOS if p[0] == 'P3'); PLANOS = [(n, *J) for n in SEM_COSTA]
def camera(nome, t, corpo):
    c = A.camera('P3', t, corpo); a = c['alvo']; p = c['pos']; r = math.hypot(p[0] - a[0], p[1] - a[1]); g = math.atan2(p[1] - a[1], p[0] - a[0]) + math.radians(int(nome[1:]) - 308); return dict(c, pos=(a[0] + r * math.cos(g), a[1] + r * math.sin(g), p[2]))
